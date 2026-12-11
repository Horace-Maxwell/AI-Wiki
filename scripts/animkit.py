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
ALIAS = {'anchor': 'text-anchor', 'size': 'font-size', 'weight': 'font-weight'}
_NEG = re.compile(r'(?<![\w.])-(?=\d)')


def _minus(v):
    """Typeset negative numbers in label text with a true minus sign (U+2212)."""
    if isinstance(v, str):
        return _NEG.sub('\u2212', v)
    if isinstance(v, dict) and set(v) == {'en', 'zh'}:
        return {k: _minus(x) for k, x in v.items()}
    return v


class Scene:
    def __init__(self, title, h=300):
        assert isinstance(title, dict) and title.get('en') and title.get('zh'), 'title must be bi()'
        self.title, self.h = title, h
        self.els, self.steps, self.ids = [], [], set()

    # ---- elements -------------------------------------------------------------------------
    def el(self, id, tag, **a):
        assert id not in self.ids, f'duplicate id {id}'
        self.ids.add(id)
        a = {ALIAS.get(k, k.replace('_', '-')): (_minus(v) if k == 'text' else _num(v) if isinstance(v, (int, float)) else v) for k, v in a.items()}
        a.setdefault('o', 1)
        self.els.append({'id': id, 't': tag, 'a': a})
        return id

    def rect(self, id, x, y, w, h, fill=BLUE, rx=4, **a):
        return self.el(id, 'rect', x=x, y=y, width=w, height=h, fill=fill, rx=rx, **a)

    def circle(self, id, cx, cy, r, fill=BLUE, **a):
        return self.el(id, 'circle', cx=cx, cy=cy, r=r, fill=fill, **a)

    def line(self, id, x1, y1, x2, y2, stroke=GREY, width=2, **a):
        return self.el(id, 'line', x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=width, **a)

    def arrow(self, id, x1, y1, x2, y2, stroke=GREY, width=2, **a):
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
            sets[id] = {ALIAS.get(k, k.replace('_', '-')): (_minus(v) if k == 'text' else _num(v) if isinstance(v, (int, float)) else v)
                        for k, v in ch.items()}
        self.steps.append({'cap': _minus(cap), 'set': sets})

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
                    body = escape(str(v)); continue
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

    def write(self, out_dir, name):
        self.check()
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


class Axes:
    """Data-to-stage mapping plus axis elements (all start hidden unless shown=True)."""

    def __init__(self, sc, prefix, x, y, w, h, xlim, ylim, xlabel=None, ylabel=None, xticks=None, yticks=None, shown=False):
        self.sc, self.p, self.x, self.y, self.w, self.h = sc, prefix, x, y, w, h
        self.xlim, self.ylim = xlim, ylim
        o = 1 if shown else 0
        self.ids = []
        self.ids.append(sc.line(f'{prefix}-x', x, y + h, x + w, y + h, stroke=GREY, width=1.5, o=o))
        self.ids.append(sc.line(f'{prefix}-y', x, y, x, y + h, stroke=GREY, width=1.5, o=o))
        for i, v in enumerate(xticks if xticks is not None else nice_ticks(*xlim)):
            self.ids.append(sc.text(f'{prefix}-xt{i}', self.X(v), y + h + 17, fmt(v), size=13, fill=GREY, o=o))
        for i, v in enumerate(yticks if yticks is not None else nice_ticks(*ylim)):
            self.ids.append(sc.text(f'{prefix}-yt{i}', x - 6, self.Y(v) + 4, fmt(v), size=13, fill=GREY, anchor='end', o=o))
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
