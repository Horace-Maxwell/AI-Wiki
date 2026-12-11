"""animkit: build AI-Wiki stepped animations (see editorial/visual-pass/ANIMATION-STANDARD.md).

A Scene is a dark stage (logical width 400) holding SVG elements, plus a list of steps.
Each step has a bilingual caption and the attribute changes it makes. The browser player
(src/lib/anim-player.ts) tweens between steps; animkit also writes the final frame as a
static SVG per language (the no-JS / reduced-motion fallback).

    from animkit import *
    sc = Scene(bi('Rounding to a grid', '把数值取整到网格'), h=260)
    ax = Axes(sc, 'ax', x=40, y=30, w=400, h=180, xlim=(-1, 1), ylim=(0, 1))
    sc.circle('p', ax.X(0.37), ax.Y(0.5), 6, fill=BLUE, o=0)
    sc.text('lbl', ax.X(0.37), ax.Y(0.5) - 14, '0.37', fill=WHITE, o=0)
    sc.step(bi('Start with one weight, 0.37.', '先看一个权重：0.37。'), p={'o': 1}, lbl={'o': 1})
    sc.step(bi('It moves to the nearest grid mark.', '它移到最近的刻度。'), p={'cx': ax.X(0.4)}, ...)
    sc.write(out_dir, 'rounding')   # rounding.json, rounding-en.svg, rounding-zh.svg

Every attribute value is a number, a colour '#rrggbb', a string (e.g. a path 'd' or 'points'),
or a bilingual pair bi(en, zh) for text. 'o' is opacity; 'text' is a text element's content.
Paths/polylines tween smoothly when the before/after strings have the same shape (same commands,
same number count). Numbers drawn must be computed by the calling script.
"""
from pathlib import Path
from html import escape
import json
import re, math

BG = '#0f1626'
BLUE, YELLOW, TEAL, RED, PURPLE, GREY, WHITE = '#6cb6ff', '#ffd866', '#5ad1b3', '#ff7a70', '#c39bff', '#8b97ad', '#eef2f8'
DIM = '#3a4866'
FONT = 'Inter,-apple-system,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",Arial,sans-serif'
W = 400


def bi(en, zh):
    return {'en': en, 'zh': zh}


def _num(v):
    return round(float(v), 2)


def arrow_marker(color):
    return f'url(#ah{color.lstrip("#")})'


# step-change shorthands, so set dicts can use the same names as the helpers
ALIAS = {'anchor': 'text-anchor', 'size': 'font-size', 'weight': 'font-weight',
         'sw': 'stroke-width', 'dash': 'stroke-dasharray', 'opacity': 'o'}
# every attribute the player understands; anything else is an error, never silently dropped
KNOWN = {'x', 'y', 'width', 'height', 'rx', 'cx', 'cy', 'r', 'x1', 'y1', 'x2', 'y2', 'd', 'points',
         'fill', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin',
         'marker-end', 'font-size', 'font-weight', 'text-anchor', 'text', 'o', 'fill-opacity'}
STROKED = {'line', 'path', 'polyline'}   # for these, color= means stroke; for text/rect/circle it means fill


def _attrs(tag, a, has_marker=False):
    out = {}
    for k, v in a.items():
        if k == 'color':
            k = 'stroke' if tag in STROKED else 'fill'
        k = ALIAS.get(k, k.replace('_', '-'))
        if k not in KNOWN:
            raise ValueError(f'unknown attribute {k!r} on <{tag}>; use one of {sorted(KNOWN)} '
                             f'(or color=, sw=, dash=, size=, weight=, anchor=)')
        out[k] = _minus(v) if k == 'text' else _num(v) if isinstance(v, (int, float)) else v
    if has_marker and 'stroke' in out and 'marker-end' not in out:
        out['marker-end'] = arrow_marker(out['stroke'])   # arrowheads follow the line colour
    return out
_NEG = re.compile(r'(?<![\w.])-(?=\d)')


_SUB = dict(zip('0123456789+−=()aehijklmnoprstuvxβγρφχ', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓᵦᵧᵨᵩᵪ'))
# A subscript: one-letter (or Greek) base, or the word vec, then _x or _{...}. Code names like sqrt_increment never match.
# Keep this pattern in step with SUB in src/lib/anim-player.ts.
_SUBPAT = re.compile(r'(?<![A-Za-z_])(vec|[A-Za-zα-ωΑ-Ω])_(\{([^{}]+)\}|([A-Za-z0-9]+)(?![A-Za-z0-9_]))')


def rich_parts(t):
    """Split label text into (text, is_subscript) runs, for subscripts Unicode cannot spell (J_f, vec_F, S_{tλ})."""
    out, i = [], 0
    for m in _SUBPAT.finditer(t):
        out.append((t[i:m.start()] + m.group(1), False)); out.append((m.group(3) or m.group(4), True)); i = m.end()
    out.append((t[i:], False))
    return [(x, sub) for x, sub in out if x]


def html_subscripts(t):
    """Already-escaped caption HTML: subscripts as Unicode where possible, else <sub>."""
    out = ''.join(f'<sub>{x}</sub>' if sub else x for x, sub in rich_parts(_subscripts(t)))
    return out.replace('{', '&#123;').replace('}', '&#125;')   # MDX would run {...} as code


def svg_text_body(t):
    """SVG <text> body: plain runs as text, subscripts as a smaller tspan shifted down, then back up."""
    body, down = '', False
    for x, sub in rich_parts(t):
        if sub:
            body += f'<tspan dy="0.25em" font-size="75%">{escape(x)}</tspan>'; down = True
        elif down:
            body += f'<tspan dy="-0.1875em">{escape(x)}</tspan>'; down = False
        else:
            body += escape(x)
    return body


def _subscripts(t):
    """x_k, σ_max, y_{t+1} → real subscript characters, when Unicode has every one of them;
    otherwise leave the text alone (the lint then asks for a rewrite)."""
    def one(m):
        body = m.group(3) or m.group(4)
        # Unicode only for letters and digits: ₊ ₋ ₌ ₍ ₎ fall back to other fonts and sit unevenly; the tspan path draws those
        return m.group(1) + ''.join(_SUB[c] for c in body) if all(c in _SUB and c.isalnum() for c in body) else m.group(0)
    return _SUBPAT.sub(one, t)


def _minus(v):
    """Typeset negative numbers in label text with a true minus sign (U+2212), and subscripts as real characters."""
    if isinstance(v, str):
        return _subscripts(_NEG.sub('\u2212', v))
    if isinstance(v, dict) and set(v) == {'en', 'zh'}:
        return {k: _minus(x) for k, x in v.items()}
    return v


_CW = json.loads((Path(__file__).resolve().parent / 'char-widths.json').read_text())


def text_width(t, size, bold=False):
    """Estimated rendered width: per-character widths measured in Chrome (the wider of the system font and Arial),
    CJK at 1 em, anything unknown at 0.6 em."""
    tab = _CW['700' if bold else '400']
    return sum(size * (1.0 if ord(c) > 0x2E80 and c not in tab else tab.get(c, 0.6)) for c in t)


def article_ns(topic, block=0):
    """Run the article's python block (the first by default) exactly as the article does, including its
    `if __name__ == '__main__':` part, with stdout hidden; return its variables. Use this, never a copy of
    the numbers: scenes must fail loudly rather than fall back to hand-typed values."""
    import contextlib, io
    root = Path(__file__).resolve().parents[1]
    mdx = (root / 'src' / 'content' / 'articles' / 'en' / f'{topic}.mdx').read_text()
    code = re.findall(r'```python\n(.*?)```', mdx, re.S)[block]
    ns = {'__name__': '__main__'}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, f'{topic}.mdx', 'exec'), ns)
    return ns


_NUM = re.compile(r'(?<![\w.^])[\u2212-]?\d+(?:\.\d+)?(?![\w])')
_ART = {}


def _article_numbers(topic):
    """Number strings in the article (both languages) and in its code's printed output."""
    if topic in _ART:
        return _ART[topic]
    import contextlib, io
    root = Path(__file__).resolve().parents[1]
    text = ''
    for lang in ('en', 'zh'):
        f = root / 'src' / 'content' / 'articles' / lang / f'{topic}.mdx'
        if f.exists():
            text += f.read_text()
    buf = io.StringIO()
    for code in re.findall(r'```python\n(.*?)```', text, re.S):
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(code, topic, 'exec'), {'__name__': '__main__'})
        except Exception:
            pass
    toks = {t.replace('\u2212', '-').lstrip('-') for t in _NUM.findall(text + buf.getvalue())}
    _ART[topic] = toks
    return toks


def _values(obj, out, depth=0):
    """Collect every number reachable from obj (scalars, lists, tuples, dicts, numpy arrays, Fractions)."""
    if depth > 4 or len(out) > 200000:
        return
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        out.add(abs(float(obj)))
        return
    try:
        from fractions import Fraction
        if isinstance(obj, Fraction):
            out.add(abs(float(obj)))
            return
    except Exception:
        pass
    if hasattr(obj, 'tolist') and hasattr(obj, 'shape'):
        try:
            _values(obj.tolist(), out, depth + 1)
        except Exception:
            pass
        return
    if hasattr(obj, 'dtype') and hasattr(obj, 'item'):
        try:
            out.add(abs(float(obj.item())))
        except Exception:
            pass
        return
    if isinstance(obj, dict):
        for v in obj.values():
            _values(v, out, depth + 1)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            _values(v, out, depth + 1)


def number_warnings(scene, topic, scopes):
    """Numbers shown in a scene that appear neither in the article (text or code output) nor among the values
    the scene computed (its variables). Small integers are always allowed. A warning is a prompt to check, not
    proof of an error: a correct number computed inline in an f-string can also be listed."""
    known = _article_numbers(topic)
    vals = set()
    for sc in scopes:
        for k, v in list(sc.items()):
            if not k.startswith('__') and not callable(v) and type(v).__name__ != 'module':
                _values(v, vals)
    strings = []
    for e in scene.els:
        strings.append(e.get('text'))
    for st in scene.steps:
        strings.append(st.get('cap'))
        for ch in st.get('set', {}).values():
            strings.append(ch.get('text'))
    seen, out = set(), []
    for x in strings:
        for t in (x.values() if isinstance(x, dict) else [x]):
            if not isinstance(t, str):
                continue
            for tok in _NUM.findall(t):
                n = tok.replace('\u2212', '-').lstrip('-')
                v = float(n)
                if n in seen or (v == int(v) and v <= 12) or n in known:
                    continue
                d = len(n.split('.')[1]) if '.' in n else 0
                ok = any(abs(round(k * x, d) - v) < 1e-9 for x in vals for k in (1, 2, 3, 4, 5, 6, 8, 10, 16, 100, 0.5, 0.25))
                if not ok:
                    seen.add(n)
                    out.append(f'{tok} is not in the article or the code\'s output, and no scene variable rounds to it')
    return out


class Scene:
    def __init__(self, title, h=300):
        self.warnings = []   # filled by helpers such as Axes; reported with the layout lint
        self._scopes = []    # caller variables seen while the scene was built (for the number lint)
        assert isinstance(title, dict) and title.get('en') and title.get('zh'), 'title must be bi()'
        self.title, self.h = title, h
        self.els, self.steps, self.ids, self.tags = [], [], set(), {}

    # ---- elements -------------------------------------------------------------------------
    def el(self, id, tag, **a):
        assert id not in self.ids, f'duplicate id {id}'
        self.ids.add(id)
        a = _attrs(tag, a)
        a.setdefault('o', 1)
        self.els.append({'id': id, 't': tag, 'a': a})
        self.tags[id] = tag
        return id

    def rect(self, id, x, y, w, h, fill=BLUE, rx=4, **a):
        return self.el(id, 'rect', x=x, y=y, width=w, height=h, fill=fill, rx=rx, **a)

    def circle(self, id, cx, cy, r, fill=BLUE, **a):
        return self.el(id, 'circle', cx=cx, cy=cy, r=r, fill=fill, **a)

    def line(self, id, x1, y1, x2, y2, stroke=GREY, width=2, **a):
        return self.el(id, 'line', x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=width, **a)

    def arrow(self, id, x1, y1, x2, y2, stroke=GREY, width=2, **a):
        stroke = a.pop('color', stroke)
        return self.el(id, 'line', x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=width,
                       marker_end=arrow_marker(stroke), **a)

    def path(self, id, d, stroke=BLUE, width=2.5, fill='none', **a):
        return self.el(id, 'path', d=d, stroke=stroke, stroke_width=width, fill=fill,
                       stroke_linecap='round', stroke_linejoin='round', **a)

    def polyline(self, id, pts, stroke=BLUE, width=2.5, **a):
        return self.el(id, 'polyline', points=pts_str(pts), stroke=stroke, stroke_width=width, fill='none',
                       stroke_linecap='round', stroke_linejoin='round', **a)

    def text(self, id, x, y, text, size=14, fill=WHITE, anchor='middle', weight=None, **a):
        if not isinstance(text, dict):
            text = bi(str(text), str(text))
        extra = {'font_weight': weight} if weight else {}
        return self.el(id, 'text', x=x, y=y, text=text, font_size=size, fill=fill, text_anchor=anchor, **extra, **a)

    # ---- steps ----------------------------------------------------------------------------
    def step(self, cap, **changes):
        assert isinstance(cap, dict) and cap.get('en') and cap.get('zh'), 'caption must be bi()'
        assert len(cap['en']) <= 170 and len(cap['zh']) <= 80, f'caption too long: {cap}'
        sets = {}
        for id, ch in changes.items():
            id = id.replace('__', '-')
            assert id in self.ids, f'step changes unknown element {id}'
            el = next(e for e in self.els if e['id'] == id)
            sets[id] = _attrs(self.tags[id], ch, has_marker='marker-end' in el['a'])
        self.steps.append({'cap': _minus(cap), 'set': sets})
        import sys   # remember the scene function's variables for the number lint
        f = sys._getframe(1)
        while f is not None and f.f_code.co_filename == __file__:
            f = f.f_back
        if f is not None:
            self._scopes.append(dict(f.f_locals))

    def change(self, cap, sets):
        """Like step(), but takes a dict {element_id: {attr: value}} (use for generated ids)."""
        self.step(cap, **{k.replace('-', '__'): v for k, v in sets.items()})

    # ---- output ---------------------------------------------------------------------------
    def states(self):
        cur = {e['id']: dict(e['a']) for e in self.els}
        out = []
        for s in self.steps:
            cur = {k: {**v, **s['set'].get(k, {})} for k, v in cur.items()}
            out.append(cur)
        return out

    def svg(self, lang, k=-1, with_title=True):
        st = self.states()[k]
        top = 44 if with_title else 0
        H = self.h + top
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
                 f'role="img" aria-label="{escape(self.title[lang])}" font-family=\'{FONT}\'>',
                 f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>', '<defs>']
        for c in (GREY, YELLOW, BLUE, TEAL, RED, PURPLE, WHITE):
            parts.append(f'<marker id="ah{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                         f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>')
        parts.append('</defs>')
        if with_title:
            parts.append(f'<text x="18" y="30" font-size="16" font-weight="650" fill="{WHITE}">{escape(self.title[lang])}</text>')
            parts.append(f'<g transform="translate(0,{top})">')
        for e in self.els:
            a = st[e['id']]
            if a.get('o', 1) == 0:
                continue
            attrs, body = [], ''
            for key, v in a.items():
                if isinstance(v, dict):
                    v = v[lang]
                if key == 'text':
                    body = svg_text_body(str(v)); continue
                if key == 'o':
                    if v != 1:
                        attrs.append(f'opacity="{v}"')
                    continue
                attrs.append(f'{key}="{escape(str(v), quote=True)}"')
            parts.append(f'<{e["t"]} {" ".join(attrs)}>{body}</{e["t"]}>')
        if with_title:
            parts.append('</g>')
        parts.append('</svg>\n')
        return ''.join(parts)

    def check(self):
        assert 3 <= len(self.steps) <= 9, f'{len(self.steps)} steps; the standard asks for 4-8'
        for s in self.states():
            for id, a in s.items():
                for k, v in a.items():
                    if isinstance(v, float):
                        assert math.isfinite(v), f'{id}.{k} is not finite'

    def layout_warnings(self):
        """Estimate text boxes in every step and both languages; report text that hits other text, lines,
        dots or the stage edge. Estimates only (no font metrics), so a warning means: look and move it."""
        def tbox(a, lang):
            t = a.get('text', '')
            t = t[lang] if isinstance(t, dict) else str(t)
            fs = float(a.get('font-size', 14)); bold = str(a.get('font-weight', '400')) >= '600'
            w = text_width(t, fs, bold)
            x, y = float(a['x']), float(a['y'])
            anc = a.get('text-anchor', 'middle')
            x0 = x - w / 2 if anc == 'middle' else x - w if anc == 'end' else x
            return (x0, y - 0.72 * fs, x0 + w, y + 0.2 * fs) if t.strip() else None

        def segs(e, a):
            t = e['t']
            if t == 'line':
                return [(float(a['x1']), float(a['y1']), float(a['x2']), float(a['y2']))]
            if t == 'polyline':
                pts = [tuple(map(float, q.split(','))) for q in str(a['points']).split()]
                return [(p[0], p[1], q[0], q[1]) for p, q in zip(pts, pts[1:])]
            return []

        def hit(seg, b):   # Liang-Barsky clip of a segment against box b (shrunk by 1)
            x1, y1, x2, y2 = seg; bx0, by0, bx1, by1 = b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1
            dx, dy = x2 - x1, y2 - y1; t0, t1 = 0.0, 1.0
            for pp, q in ((-dx, x1 - bx0), (dx, bx1 - x1), (-dy, y1 - by0), (dy, by1 - y1)):
                if pp == 0:
                    if q < 0: return False
                else:
                    r = q / pp
                    if pp < 0: t0 = max(t0, r)
                    else: t1 = min(t1, r)
            return t0 <= t1

        def over(a, b):
            return a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1

        seen, out = set(), list(self.warnings)
        def _raw(t):
            return bool(re.search(r'(?<![A-Za-z_])[A-Za-zα-ωΑ-Ω]_|\\[a-z]+|\^\{', _SUBPAT.sub('', t)))
        for e in self.els:
            if e['t'] != 'text': continue
            t = e['a'].get('text', '')
            for lang, v in ((t.items()) if isinstance(t, dict) else (('', t),)):
                if _raw(str(v)) and (e['id'], 'raw') not in seen:
                    seen.add((e['id'], 'raw')); out.append(f'text {e["id"]} {lang} shows raw TeX-style markup ({v!r}); use real characters (xₖ, S_tλ → S with subscript tλ, x²)')
        for k, st in enumerate(self.steps):
            cap = st.get('cap', {})
            for lang, v in (cap.items() if isinstance(cap, dict) else ()):
                if _raw(str(v)) and ('cap', k, lang) not in seen:
                    seen.add(('cap', k, lang)); out.append(f'step {k + 1} caption [{lang}] shows raw TeX-style markup; use real characters')
        for lang in ('en', 'zh'):   # titles are drawn as plain text: no subscript conversion
            if re.search(r'(?<![A-Za-z_])[A-Za-zα-ωΑ-Ω]_[A-Za-z0-9{]|\\[a-z]+|\^\{', self.title[lang]):
                out.append(f'title [{lang}] shows raw subscript markup ({self.title[lang]!r}); write the subscript character (α₀, xₖ) or reword')
        _texts = [(f'title [{l}]', self.title[l]) for l in ('en', 'zh')]
        _texts += [(f'text {e["id"]}', v) for e in self.els if e['t'] == 'text'
                   for v in ((e['a'].get('text', '').values()) if isinstance(e['a'].get('text', ''), dict) else (e['a'].get('text', ''),))]
        _texts += [(f'step {i + 1} caption', v) for i, st in enumerate(self.steps) for v in (st.get('cap', {}) or {}).values()]
        for i, st in enumerate(self.steps):   # text an element takes on in a later step
            for eid, ch in st.get('set', {}).items():
                t = ch.get('text')
                if t is not None:
                    _texts += [(f'text {eid} (step {i + 1})', v) for v in (t.values() if isinstance(t, dict) else (t,))]
        for where, v in _texts:
            if re.search(r'(?<![0-9A-Za-z_.])[−-]0(?:\.0+)?(?![0-9]|\.[0-9]|/)', str(v)):
                out.append(f'{where} shows a negative zero ({v!r}); format with abs() or + 0.0')
            if re.search('[\u0300-\u036f\u20d0-\u20ff]', str(v)):
                out.append(f'{where} uses a combining mark ({v!r}); it renders misplaced, write e.g. "sample mean" or M instead of X̄')
        if not 4 <= len(self.steps) <= 8:
            out.append(f'{len(self.steps)} steps; the standard asks for 4 to 8 (one change per step, a takeaway step last)')
        for lang in ('en', 'zh'):   # the static fallback draws the title on one line at size 16, bold
            tw = text_width(self.title[lang], 16, True)
            if tw > W - 36:
                out.append(f'title [{lang}] is too long for one line (~{tw:.0f} of {W - 36}); shorten it')
        for e in self.els:   # per-element checks over every state
            if e['t'] != 'text':
                continue
            for k, st in enumerate(self.states()):
                a = st[e['id']]
                if float(a.get('o', 1)) <= 0.2:
                    continue
                if float(a.get('font-size', 14)) < 13 and (e['id'], 'size') not in seen:
                    seen.add((e['id'], 'size')); out.append(f'step {k + 1}: text {e["id"]} is smaller than 13')
                t = a.get('text', '')
                if isinstance(t, dict) and t.get('en') == t.get('zh') and re.search(r'[A-Za-z]{3,}', str(t.get('zh'))) \
                        and '=' not in str(t.get('zh')) and not re.fullmatch(r'\S*[_(ᵀ]\S*', str(t.get('zh'))) \
                        and (e['id'], 'zh') not in seen:
                    seen.add((e['id'], 'zh')); out.append(f'step {k + 1}: text {e["id"]} has English words but no Chinese version (use bi())')
        for k, st in enumerate(self.states()):
            for lang in ('en', 'zh'):
                vis = [(e, st[e['id']]) for e in self.els if float(st[e['id']].get('o', 1)) > 0.2]
                texts = [(e['id'], tbox(a, lang)) for e, a in vis if e['t'] == 'text']
                texts = [(i, b) for i, b in texts if b]
                for n, (i, b) in enumerate(texts):
                    if b[0] < 4 or b[2] > W - 4:
                        key = (i, 'edge')
                        if key not in seen: seen.add(key); out.append(f'step {k + 1} [{lang}]: text {i} runs off the stage')
                    for j, c in texts[n + 1:]:
                        same = abs(b[0] - c[0]) < 3 and abs(b[1] - c[1]) < 3 and abs(b[2] - c[2]) < 3   # identical labels stacked
                        if over(b, c) and not same and (i, j) not in seen:
                            seen.add((i, j)); out.append(f'step {k + 1} [{lang}]: text {i} overlaps text {j}')
                    order = {e['id']: n for n, e in enumerate(self.els)}
                    for e, a in vis:
                        if e['t'] == 'rect' and order[e['id']] > order[i] and float(a.get('fill-opacity', 1)) > 0.3 \
                                and a.get('fill', 'none') != 'none':
                            r = (float(a['x']), float(a['y']), float(a['x']) + float(a['width']), float(a['y']) + float(a['height']))
                            if over(b, r) and (i, e['id'], 'under') not in seen:
                                seen.add((i, e['id'], 'under'))
                                out.append(f'step {k + 1} [{lang}]: text {i} is hidden under box {e["id"]} (drawn later)')
                        if e['t'] == 'rect' and order[e['id']] < order[i]:   # text drawn on a box must stay inside it
                            r = (float(a['x']), float(a['y']), float(a['x']) + float(a['width']), float(a['y']) + float(a['height']))
                            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                            inside = r[0] <= cx <= r[2] and r[1] <= cy <= r[3]
                            if inside and (b[0] < r[0] + 2 or b[2] > r[2] - 2) and (i, e['id'], 'spill') not in seen:
                                seen.add((i, e['id'], 'spill'))
                                out.append(f'step {k + 1} [{lang}]: text {i} spills out of box {e["id"]} (shorten it or widen the box)')
                        if e['t'] == 'circle':
                            r = float(a['r']); cx, cy = float(a['cx']), float(a['cy'])
                            if over(b, (cx - r, cy - r, cx + r, cy + r)) and (i, e['id']) not in seen:
                                seen.add((i, e['id'])); out.append(f'step {k + 1} [{lang}]: text {i} overlaps dot {e["id"]}')
                        elif any(hit(sg, b) for sg in segs(e, a)) and (i, e['id']) not in seen:
                            seen.add((i, e['id'])); out.append(f'step {k + 1} [{lang}]: text {i} is crossed by line {e["id"]}')
        return out

    def write(self, out_dir, name):
        self.check()
        import sys
        for wmsg in self.layout_warnings():
            print(f'LAYOUT {name}: {wmsg}', file=sys.stderr)
        f = sys._getframe(1)
        for wmsg in number_warnings(self, Path(out_dir).name, [f.f_locals, f.f_globals] + self._scopes):
            print(f'NUMBER {name}: {wmsg}', file=sys.stderr)
        out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
        data = {'v': 1, 'w': W, 'h': self.h, 'bg': BG, 'title': self.title, 'els': self.els, 'steps': self.steps}
        (out / f'{name}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))
        dims = {}
        for lang in ('en', 'zh'):
            s = self.svg(lang)
            (out / f'{name}-{lang}.svg').write_text(s)
            dims[lang] = (W, self.h + 44)
        return dims


def pts_str(pts):
    return ' '.join(f'{_num(x)},{_num(y)}' for x, y in pts)


def nice_ticks(lo, hi, n=4):
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    v = math.ceil(lo / step - 1e-9) * step
    out = []
    while v <= hi + 1e-9:
        out.append(round(v, 10)); v += step
    return out


def fmt(v):
    if abs(v) >= 100 or v == int(v):
        return f'{v:.0f}'
    return f'{v:.2f}'.rstrip('0').rstrip('.') if abs(v) < 10 else f'{v:.1f}'


def tick_labels(vals):
    """Labels for a tick list: the fewest decimals (up to 6) that keep every label exact and distinct."""
    for d in range(0, 7):
        labs = [f'{v:.{d}f}' for v in vals]
        if len(set(labs)) == len(labs) and all(abs(float(l) - v) < 1e-9 * max(1, abs(v)) for l, v in zip(labs, vals)):
            if d and len({fmt(v) for v in vals}) == len(vals) and all(abs(float(fmt(v)) - v) < 1e-9 * max(1, abs(v)) for v in vals):
                labs = [fmt(v) for v in vals]   # fmt is exact here: keep the familiar short form (0, 0.5, 1)
            return [l.replace('-', '\u2212') for l in labs]
    return [fmt(v).replace('-', '\u2212') for v in vals]


class Axes:
    """Data-to-stage mapping plus axis elements (all start hidden unless shown=True)."""

    def __init__(self, sc, prefix, x, y, w, h, xlim, ylim, xlabel=None, ylabel=None, xticks=None, yticks=None, shown=False,
                 equal=False):
        if equal:   # one unit is the same length on both axes (needed whenever lengths, angles or slopes matter)
            u = min(w / (xlim[1] - xlim[0]), h / (ylim[1] - ylim[0]))
            nw, nh = u * (xlim[1] - xlim[0]), u * (ylim[1] - ylim[0])
            x, y, w, h = x + (w - nw) / 2, y + (h - nh) / 2, nw, nh
        self.sc, self.p, self.x, self.y, self.w, self.h = sc, prefix, x, y, w, h
        self.equal = equal
        self.xlim, self.ylim = xlim, ylim
        o = 1 if shown else 0
        self.ids = []
        self.ids.append(sc.line(f'{prefix}-x', x, y + h, x + w, y + h, stroke=GREY, width=1.5, o=o))
        self.ids.append(sc.line(f'{prefix}-y', x, y, x, y + h, stroke=GREY, width=1.5, o=o))
        xt = list(xticks if xticks is not None else nice_ticks(*xlim))
        yt = list(yticks if yticks is not None else nice_ticks(*ylim))
        for nm, tv in (('x', xt), ('y', yt)):
            gaps = [round(b - a, 9) for a, b in zip(tv, tv[1:])]
            if len(set(gaps)) > 1:
                sc.warnings.append(f'axes {prefix}: uneven {nm} ticks {tv}; use evenly spaced ticks and label special values separately')
        xs, ys = tick_labels(xt), tick_labels(yt)   # exact and distinct (fmt alone rounded 0.995 to "0.99")
        for i, v in enumerate(xt):
            self.ids.append(sc.text(f'{prefix}-xt{i}', self.X(v), y + h + 17, xs[i], size=13, fill=GREY, o=o))
        for i, v in enumerate(yt):
            self.ids.append(sc.text(f'{prefix}-yt{i}', x - 6, self.Y(v) + 4, ys[i], size=13, fill=GREY, anchor='end', o=o))
        if xlabel:
            self.ids.append(sc.text(f'{prefix}-xl', x + w / 2, y + h + 34, xlabel, size=13, fill=GREY, o=o))
        if ylabel:
            self.ids.append(sc.text(f'{prefix}-yl', x, y - 10, ylabel, size=13, fill=GREY, anchor='start', o=o))

    def X(self, v):
        a, b = self.xlim
        return self.x + (v - a) / (b - a) * self.w

    def Y(self, v):
        c, d = self.ylim
        return self.y + self.h - (v - c) / (d - c) * self.h

    def pts(self, xs, ys):
        return [(self.X(a), self.Y(b)) for a, b in zip(xs, ys)]

    def show(self, o=1):
        """Changes dict that reveals (or hides) the axes; merge it into a step."""
        return {i: {'o': o} for i in self.ids}
