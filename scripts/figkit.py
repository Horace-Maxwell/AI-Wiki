"""figkit: a small, dependency-free SVG figure kit for AI-Wiki teaching figures.

One figure = a title, an optional one-line subtitle, and panels. Each panel is drawn in
its own 300 x 230 logical box. The desktop layout (640 wide) puts panels in two columns;
the mobile layout (360 wide) puts them in one column with the same font sizes, so text
stays readable on phones. Every visible string is bilingual: pass bi('English', '中文').

Panel types:
  LinePlot(title, series=[Series(label, xs, ys)], xlabel, ylabel, xlim=None, ylim=None, logy=False, marks=[], xticks=None)
      xticks: explicit tick values; use it when the data sit at a few uneven x values (e.g. [3, 4, 8])
  Bars(title, labels=[bi(...)], values=[...], ylabel, ylim=None, highlight=None, value_fmt='{:.2f}')
  Heatmap(title, matrix, row_labels=None, col_labels=None, vmin=None, vmax=None, value_fmt=None)
  Diagram(title, nodes=[Node(id, x, y, label, kind)], edges=[Edge(a, b, label=None, both=False)])
      node coordinates are in the panel's 300 x 190 drawing area (0..300, 0..190);
      kind is 'box' (default), 'circle', 'value' (plain text) or 'accent' (highlighted box).
  Note(title, lines=[bi(...)])  # short text panel, e.g. a key formula in words

Usage:
  fig = Figure(bi('Title', '标题'), bi('Subtitle', '副标题'), [panel, panel, ...], wide=[])
  fig.write(out_dir, topic)   # writes en.svg, en-mobile.svg, zh.svg, zh-mobile.svg
A panel index listed in `wide` spans both desktop columns (600 wide drawing area).
All numbers drawn must come from computation in the calling script; figkit never invents data.
"""
from pathlib import Path
from html import escape
import math

PALETTE = ['#0755ff', '#0f9d8a', '#e8710a', '#8e44ad', '#c0392b', '#5d687b']
INK, MUTED, LINE, PAPER, SOFT, ACCENT_BG = '#141c2b', '#5d687b', '#d5dce8', '#ffffff', '#f5f8fd', '#edf3ff'
PW, PH = 300, 230          # panel box
TOP_PAD = 34               # panel title band
FONT = 'Inter,-apple-system,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",Arial,sans-serif'


def bi(en, zh):
    return (en, zh)


def T(s, lang):
    if isinstance(s, tuple):
        return s[0] if lang == 'en' else s[1]
    return '' if s is None else str(s)


def _w(text, size):
    """Rough rendered width: CJK glyphs ~1 em, Latin ~0.55 em."""
    return sum(size if ord(c) > 0x2e80 else size * 0.55 for c in text)


def _tokens(text):
    """CJK characters are single tokens; runs of other characters stay whole words."""
    import re as _re
    return _re.findall(r'[\u2e80-\u9fff\uff00-\uffef]|[^\s\u2e80-\u9fff\uff00-\uffef]+|\s+', text)


def _wrap(text, size, width):
    lines, cur = [], ''
    for tok in _tokens(text):
        if tok.isspace():
            if cur:
                cur += ' '
            continue
        nxt = cur + tok
        if _w(nxt, size) > width and cur.strip():
            lines.append(cur.rstrip()); cur = tok
        else:
            cur = nxt
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def _t(x, y, s, size=13, color=INK, anchor='start', weight=None, italic=False, halo=False):
    st = f' font-weight="{weight}"' if weight else ''
    st += f' paint-order="stroke" stroke="{SOFT}" stroke-width="4" stroke-linejoin="round"' if halo else ''
    st += ' font-style="italic"' if italic else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{st}>{escape(s)}</text>'


def _fmt(v):
    if v == 0:
        return '0'
    a = abs(v)
    if a >= 1000 or a < 0.01:
        return f'{v:.0e}'.replace('e+0', 'e').replace('e-0', 'e-')
    if a >= 10:
        return f'{v:.0f}'
    if a >= 1:
        return f'{v:.1f}'.rstrip('0').rstrip('.')
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def _ticks(lo, hi, n=4):
    if hi <= lo:
        hi = lo + 1
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=raw)
    start = math.ceil(lo / step - 1e-9) * step
    out, v = [], start
    while v <= hi + 1e-9:
        out.append(round(v, 10)); v += step
    return out


class Series:
    def __init__(self, label, xs, ys, dashed=False):
        assert len(xs) == len(ys) and len(xs) > 0
        self.label, self.xs, self.ys, self.dashed = label, list(xs), list(ys), dashed


class Node:
    def __init__(self, id, x, y, label, kind='box'):
        self.id, self.x, self.y, self.label, self.kind = id, x, y, label, kind


class Edge:
    def __init__(self, a, b, label=None, both=False):
        self.a, self.b, self.label, self.both = a, b, label, both


class Panel:
    title = None

    def height(self, lang, w):
        return PH

    def head(self, lang, w):
        out = []
        for i, line in enumerate(_wrap(T(self.title, lang), 14, w)[:2]):
            out.append(_t(0, 16 + i * 17, line, 14, INK, weight=600))
        return out


class LinePlot(Panel):
    def __init__(self, title, series, xlabel, ylabel, xlim=None, ylim=None, logy=False, marks=(), xticks=None):
        self.title, self.series, self.xlabel, self.ylabel = title, series, xlabel, ylabel
        xs = [x for s in series for x in s.xs]; ys = [y for s in series for y in s.ys]
        self.xlim = xlim or (min(xs), max(xs))
        if logy:
            assert all(y > 0 for y in ys), 'log axis needs positive values'
        self.ylim = ylim or (min(0, min(ys)) if not logy else min(ys), max(ys) * (1.08 if not logy else 1.5))
        self.logy, self.marks = logy, list(marks)
        self.xticks = list(xticks) if xticks else None

    def draw(self, lang, w):
        out = self.head(lang, w)
        rows = self._legend_rows(lang, w)
        x0, y0, x1, y1 = 40, TOP_PAD + 8, w - 8, PH - 46 - 16 * len(rows)
        (a, b), (c, d) = self.xlim, self.ylim
        f = (lambda v: math.log10(v)) if self.logy else (lambda v: v)
        X = lambda v: x0 + (v - a) / (b - a) * (x1 - x0)
        Y = lambda v: y1 - (f(v) - f(c)) / (f(d) - f(c)) * (y1 - y0)
        out.append(f'<path d="M{x0} {y0} L{x0} {y1} L{x1} {y1}" stroke="{LINE}" fill="none"/>')
        yt = [10 ** k for k in range(math.floor(f(c)), math.ceil(f(d)) + 1) if c <= 10 ** k <= d] if self.logy else _ticks(c, d)
        for v in yt:
            out.append(f'<path d="M{x0} {Y(v):.1f} L{x1} {Y(v):.1f}" stroke="{LINE}" stroke-dasharray="2 3" fill="none"/>')
            out.append(_t(x0 - 4, Y(v) + 4, _fmt(v), 10, MUTED, 'end'))
        for v in (self.xticks or _ticks(a, b)):
            out.append(_t(X(v), y1 + 14, _fmt(v), 10, MUTED, 'middle'))
        out.append(_t((x0 + x1) / 2, y1 + 28, T(self.xlabel, lang), 11, MUTED, 'middle'))
        out.append(f'<text x="10" y="{(y0 + y1) / 2:.1f}" font-size="11" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 10 {(y0 + y1) / 2:.1f})">{escape(T(self.ylabel, lang))}</text>')
        for i, s in enumerate(self.series):
            col = PALETTE[i % len(PALETTE)]
            pts = ' '.join(f'{X(x):.1f},{Y(min(max(y, c), d)):.1f}' for x, y in zip(s.xs, s.ys))
            dash = ' stroke-dasharray="5 4"' if s.dashed else ''
            out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.2"{dash}/>')
            if len(s.xs) <= 12:
                out += [f'<circle cx="{X(x):.1f}" cy="{Y(min(max(y, c), d)):.1f}" r="2.8" fill="{col}"/>' for x, y in zip(s.xs, s.ys)]
        for (mx, label) in self.marks:
            out.append(f'<path d="M{X(mx):.1f} {y0} L{X(mx):.1f} {y1}" stroke="{MUTED}" stroke-dasharray="4 3"/>')
            out.append(_t(X(mx) + 3, y0 + 10, T(label, lang), 10, MUTED))
        for r, row in enumerate(rows):
            lx, ly = x0 + 6, PH - 2 - 16 * (len(rows) - 1 - r)
            for i in row:
                col = PALETTE[i % len(PALETTE)]
                lab = T(self.series[i].label, lang)
                out.append(f'<rect x="{lx}" y="{ly - 8}" width="12" height="3" fill="{col}"/>')
                out.append(_t(lx + 16, ly - 4, lab, 10, INK))
                lx += 26 + _w(lab, 10)
        return out


def _legend_rows_impl(self, lang, w):
    rows, cur, lx = [], [], 46
    for i, s_ in enumerate(self.series):
        need = 26 + _w(T(s_.label, lang), 10)
        if cur and lx + need > w:
            rows.append(cur); cur, lx = [], 46
        cur.append(i); lx += need
    if cur:
        rows.append(cur)
    return rows


LinePlot._legend_rows = _legend_rows_impl


class Bars(Panel):
    def __init__(self, title, labels, values, ylabel, ylim=None, highlight=None, value_fmt='{:.2f}'):
        assert len(labels) == len(values) and values
        self.title, self.labels, self.values, self.ylabel = title, labels, list(values), ylabel
        self.ylim = ylim or (min(0, min(values)), max(values) * 1.15 if max(values) > 0 else 1)
        self.highlight, self.value_fmt = highlight, value_fmt

    def draw(self, lang, w):
        out = self.head(lang, w)
        x0, y0, x1, y1 = 40, TOP_PAD + 12, w - 6, PH - 40
        c, d = self.ylim
        Y = lambda v: y1 - (v - c) / (d - c) * (y1 - y0)
        out.append(f'<path d="M{x0} {y1} L{x1} {y1}" stroke="{LINE}"/>')
        for v in _ticks(c, d):
            out.append(f'<path d="M{x0} {Y(v):.1f} L{x1} {Y(v):.1f}" stroke="{LINE}" stroke-dasharray="2 3"/>')
            out.append(_t(x0 - 4, Y(v) + 4, _fmt(v), 10, MUTED, 'end'))
        n = len(self.values); slot = (x1 - x0) / n; bw = min(44, slot * 0.62)
        for i, (lab, v) in enumerate(zip(self.labels, self.values)):
            cx = x0 + slot * (i + 0.5)
            col = PALETTE[2] if self.highlight is not None and i in (self.highlight if isinstance(self.highlight, (list, tuple, set)) else [self.highlight]) else PALETTE[0]
            top, bot = Y(max(v, 0)), Y(min(v, 0))
            out.append(f'<rect x="{cx - bw / 2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot - top, 0.5):.1f}" rx="2" fill="{col}"/>')
            out.append(_t(cx, top - 4, self.value_fmt.format(v), 10, INK, 'middle'))
            for k, line in enumerate(_wrap(T(lab, lang), 10, slot - 2)[:2]):
                out.append(_t(cx, y1 + 13 + k * 12, line, 10, MUTED, 'middle'))
        out.append(f'<text x="10" y="{(y0 + y1) / 2:.1f}" font-size="11" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 10 {(y0 + y1) / 2:.1f})">{escape(T(self.ylabel, lang))}</text>')
        return out


class Heatmap(Panel):
    def __init__(self, title, matrix, row_labels=None, col_labels=None, vmin=None, vmax=None, value_fmt=None):
        self.title, self.m = title, [list(r) for r in matrix]
        flat = [v for r in self.m for v in r]
        self.vmin = min(flat) if vmin is None else vmin
        self.vmax = max(flat) if vmax is None else vmax
        self.rl, self.cl, self.value_fmt = row_labels, col_labels, value_fmt

    def draw(self, lang, w):
        out = self.head(lang, w)
        rows, cols = len(self.m), len(self.m[0])
        left = 34 if self.rl else 4
        top = TOP_PAD + (16 if self.cl else 6)
        size = min((w - left - 4) / cols, (PH - top - 6) / rows)
        span = (self.vmax - self.vmin) or 1
        for i, r in enumerate(self.m):
            for j, v in enumerate(r):
                t = (v - self.vmin) / span
                col = f'rgb({int(255 - t * (255 - 7))},{int(255 - t * (255 - 85))},{int(255 - t * (255 - 255) * 0)})'
                out.append(f'<rect x="{left + j * size:.1f}" y="{top + i * size:.1f}" width="{size - 1:.1f}" height="{size - 1:.1f}" fill="{col}" stroke="{LINE}" stroke-width="0.5"/>')
                if self.value_fmt and size >= 22:
                    out.append(_t(left + (j + .5) * size, top + (i + .5) * size + 4, self.value_fmt.format(v), 10, '#fff' if t > .55 else INK, 'middle'))
        if self.rl:
            for i, lab in enumerate(self.rl):
                out.append(_t(left - 4, top + (i + .5) * size + 4, T(lab, lang), 10, MUTED, 'end'))
        if self.cl:
            for j, lab in enumerate(self.cl):
                out.append(_t(left + (j + .5) * size, top - 4, T(lab, lang), 10, MUTED, 'middle'))
        return out


class Diagram(Panel):
    def __init__(self, title, nodes, edges):
        self.title, self.nodes, self.edges = title, nodes, edges
        ids = [n.id for n in nodes]
        assert len(set(ids)) == len(ids)
        assert all(e.a in ids and e.b in ids for e in edges)

    def draw(self, lang, w):
        out = self.head(lang, w)
        sx = w / 300
        by = TOP_PAD + 4
        pos = {n.id: (n.x * sx, by + n.y) for n in self.nodes}
        sizes = {}
        for n in self.nodes:
            lab = T(n.label, lang)
            lines = _wrap(lab, 11, 96) if n.kind != 'circle' else [lab]
            bw = max(_w(l, 11) for l in lines) + 16 if n.kind != 'circle' else max(26, _w(lab, 11) + 12)
            bh = 14 * len(lines) + 10 if n.kind != 'circle' else bw
            sizes[n.id] = (bw, bh, lines)
        for e in self.edges:
            (ax, ay), (bx, byy) = pos[e.a], pos[e.b]
            wa, ha, _ = sizes[e.a]; wb, hb, _ = sizes[e.b]
            dx, dy = bx - ax, byy - ay
            L = math.hypot(dx, dy) or 1
            def clip(w_, h_):
                if abs(dx) * h_ > abs(dy) * w_:
                    return (w_ / 2) / (abs(dx) / L)
                return (h_ / 2) / (abs(dy) / L) if dy else w_ / 2
            sa, sb = clip(wa, ha) + 2, clip(wb, hb) + 4
            p1 = (ax + dx / L * sa, ay + dy / L * sa); p2 = (bx - dx / L * sb, byy - dy / L * sb)
            ms = ' marker-start="url(#arw-s)"' if e.both else ''
            out.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}" stroke="{MUTED}" stroke-width="1.4" marker-end="url(#arw)"{ms}/>')
            if e.label:
                mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
                lab = T(e.label, lang)
                if abs(dx) >= abs(dy):   # mostly horizontal: label above the line
                    out.append(_t(mx, my - 6, lab, 10, MUTED, 'middle', halo=True))
                else:                    # mostly vertical: label beside the line
                    out.append(_t(mx + 6, my + 4, lab, 10, MUTED, 'start', halo=True))
        for n in self.nodes:
            x, y = pos[n.id]; bw, bh, lines = sizes[n.id]
            if n.kind == 'circle':
                out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{bw / 2:.1f}" fill="{ACCENT_BG}" stroke="{PALETTE[0]}" stroke-width="1.4"/>')
            elif n.kind in ('box', 'accent'):
                fill, stroke = (ACCENT_BG, PALETTE[0]) if n.kind == 'accent' else (PAPER, LINE)
                out.append(f'<rect x="{x - bw / 2:.1f}" y="{y - bh / 2:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
            for k, l in enumerate(lines):
                out.append(_t(x, y - (len(lines) - 1) * 7 + k * 14 + 4, l, 11, INK, 'middle'))
        return out


class Note(Panel):
    def __init__(self, title, lines):
        self.title, self.lines = title, lines

    def height(self, lang, w):
        n = sum(len(_wrap(T(p, lang), 12, w - 20)) for p in self.lines)
        return TOP_PAD + 14 + n * 18 + 6 * len(self.lines) + 8

    def draw(self, lang, w):
        out = self.head(lang, w)
        y = TOP_PAD + 14
        out.append(f'<rect x="0" y="{TOP_PAD}" width="{w}" height="{self.height(lang, w) - TOP_PAD - 4}" rx="8" fill="{ACCENT_BG}"/>')
        for para in self.lines:
            for line in _wrap(T(para, lang), 12, w - 20):
                out.append(_t(10, y + 6, line, 12, INK)); y += 18
            y += 6
        return out


class Figure:
    def __init__(self, title, subtitle, panels, wide=()):
        assert panels
        self.title, self.subtitle, self.panels, self.wide = title, subtitle, panels, set(wide)

    def svg(self, lang, mobile=False):
        W = 360 if mobile else 640
        pad = 20
        parts = []
        y = 30
        head = [_t(pad, y, l, 18, INK, weight=700) for l in _wrap(T(self.title, lang), 18, W - 2 * pad)]
        for k, h in enumerate(head):
            parts.append(h.replace(f'y="{y:.1f}"', f'y="{y + k * 23:.1f}"'))
        y += 23 * (len(head) - 1)
        if self.subtitle:
            for l in _wrap(T(self.subtitle, lang), 12, W - 2 * pad):
                y += 19; parts.append(_t(pad, y, l, 12, MUTED))
        y += 18
        # group panels into rows: a wide panel (or any panel on mobile) is its own row
        rows, cur = [], []
        for i, p in enumerate(self.panels):
            if mobile or i in self.wide:
                if cur: rows.append(cur); cur = []
                rows.append([i])
            else:
                cur.append(i)
                if len(cur) == 2: rows.append(cur); cur = []
        if cur: rows.append(cur)
        row_y = y
        for r in rows:
            single = len(r) == 1 and (mobile or r[0] in self.wide)
            pw = (W - 2 * pad) if single else (W - 2 * pad - 20) / 2
            hmax = 0
            for k, i in enumerate(r):
                p = self.panels[i]
                x = pad + k * (pw + 20)
                parts.append(f'<g transform="translate({x:.1f},{row_y})">' + ''.join(p.draw(lang, pw)) + '</g>')
                hmax = max(hmax, p.height(lang, pw))
            row_y += hmax + 14
        H = row_y + 6
        title = escape(T(self.title, lang))
        defs = (f'<defs><marker id="arw" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="{MUTED}"/></marker>'
                f'<marker id="arw-s" markerWidth="7" markerHeight="7" refX="1" refY="3.5" orient="auto"><path d="M7 0 L0 3.5 L7 7 Z" fill="{MUTED}"/></marker></defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}" font-family=\'{FONT}\'>'
                f'<title>{title}</title>{defs}<rect width="{W}" height="{H}" rx="14" fill="{SOFT}"/>' + ''.join(parts) + '</svg>\n')

    def write(self, out_dir, name='figure'):
        out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
        dims = {}
        for lang in ('en', 'zh'):
            for mobile in (False, True):
                s = self.svg(lang, mobile)
                f = out / f'{name}-{lang}{"-mobile" if mobile else ""}.svg'
                f.write_text(s)
                vb = s.split('viewBox="0 0 ')[1].split('"')[0].split()
                dims[f.name] = (int(float(vb[0])), int(float(vb[1])))
        return dims


def embed(topic, name, lang, alt, caption, dims, base='/figures'):
    """Return the MDX <figure> block for one figure (desktop + mobile sources)."""
    w, h = dims[f'{name}-{lang}.svg']
    src = f'{base}/{topic}/{name}-{lang}'
    return (f'<figure data-figure="{topic}/{name}">\n  <picture>\n'
            f'    <source media="(max-width: 600px)" srcSet="{src}-mobile.svg" />\n'
            f'    <img src="{src}.svg" alt="{escape(alt, quote=True)}" width="{w}" height="{h}" loading="lazy" />\n'
            f'  </picture>\n  <figcaption>{escape(caption, quote=False)}</figcaption>\n</figure>')
