import json, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('integration')

integrate = ns['integrate']
square = ns['square']

exact_sq = Fraction(1, 3)
t2 = integrate(square, 0, 1, 2, 'trapezoid')
t4 = integrate(square, 0, 1, 4, 'trapezoid')
t8 = integrate(square, 0, 1, 8, 'trapezoid')
s2 = integrate(square, 0, 1, 2, 'simpson')

e2 = t2 - exact_sq
e4 = t4 - exact_sq
e8 = t8 - exact_sq
e8_den = e8.denominator

exp_exact = integrate(lambda x: 2 * x * x * x, 0, 1, 4, 'simpson')

OUT = R / 'public' / 'anim' / 'integration'
dims = {}


def _trap_polys(ax, n):
    polys = []
    for k in range(n):
        x0, x1 = k / n, (k + 1) / n
        y0, y1 = x0 * x0, x1 * x1
        polys.append([
            (ax.X(x0), ax.Y(0)),
            (ax.X(x0), ax.Y(y0)),
            (ax.X(x1), ax.Y(y1)),
            (ax.X(x1), ax.Y(0)),
        ])
    return polys


def _poly(sc, id, pts, fill, stroke, sw, o=0):
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
    sc.path(id, d, stroke=stroke, sw=sw, fill=fill, o=o)


def scene_trapezoid_vs_simpson():
    sc = Scene(bi('Trapezoid refinement vs. Simpson', '梯形细分与辛普森法对比'), h=312)

    ax = Axes(sc, 'ax', x=44, y=48, w=152, h=152,
              xlim=(0, 1.05), ylim=(0, 1.08),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x', ylabel='x²', equal=True, shown=False)

    xs = [i / 60 for i in range(61)]
    pts_sq = [(ax.X(x), ax.Y(x * x)) for x in xs]
    area_sq = [(ax.X(0), ax.Y(0))] + pts_sq + [(ax.X(1), ax.Y(0))]

    # Exact shaded area (for Simpson step)
    _poly(sc, 'a-exact', area_sq, fill=TEAL, stroke=TEAL, sw=1.2, o=0)

    # Trapezoid groups for n = 2, 4, 8
    g2, g4, g8 = [], [], []
    for k, pts in enumerate(_trap_polys(ax, 2)):
        pid = f't2-{k}'
        _poly(sc, pid, pts, fill=YELLOW, stroke=YELLOW, sw=1.6, o=0)
        g2.append(pid)
    for k, pts in enumerate(_trap_polys(ax, 4)):
        pid = f't4-{k}'
        _poly(sc, pid, pts, fill=YELLOW, stroke=YELLOW, sw=1.4, o=0)
        g4.append(pid)
    for k, pts in enumerate(_trap_polys(ax, 8)):
        pid = f't8-{k}'
        _poly(sc, pid, pts, fill=YELLOW, stroke=YELLOW, sw=1.2, o=0)
        g8.append(pid)

    sc.polyline('c-sq', pts_sq, color=BLUE, sw=2.4, o=0)
    sc.text('l-sq', ax.X(0.76), ax.Y(0.76), 'f(x) = x²', size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Right-side readout cards
    rx, rw = 228, 156
    sc.rect('r-ex', rx, 52, rw, 28, fill='#172136', stroke=BLUE, sw=1.2, rx=6, o=0)
    sc.text('t-ex', rx + rw / 2, 71, bi(f'Exact: {exact_sq}', f'精确值：{exact_sq}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('r-2', rx, 86, rw, 30, fill='#172136', stroke=YELLOW, sw=1.3, rx=6, o=0)
    sc.text('t-2', rx + rw / 2, 106, f'n=2: {t2} (+{e2})', size=13, color=YELLOW, weight=700, o=0)

    sc.rect('r-4', rx, 122, rw, 30, fill='#172136', stroke=YELLOW, sw=1.3, rx=6, o=0)
    sc.text('t-4', rx + rw / 2, 142, f'n=4: {t4} (+{e4})', size=13, color=YELLOW, weight=700, o=0)

    sc.rect('r-8', rx, 158, rw, 30, fill='#172136', stroke=YELLOW, sw=1.3, rx=6, o=0)
    sc.text('t-8', rx + rw / 2, 178, f'n=8: {t8} (+{e8})', size=13, color=YELLOW, weight=700, o=0)

    sc.rect('r-s', rx, 194, rw, 32, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('t-s', rx + rw / 2, 215, bi(f'Simpson n=2: {s2}', f'辛普森 n=2：{s2}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 364, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 20 + 5,
            bi('Trapezoid error = 1/(6n²): 2× n → ¼ error',
               '梯形误差 = 1/(6n²)：n 翻倍，误差缩为四分之一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 2 trapezoids
    s1 = ax.show(1)
    s1.update({
        'c-sq': {'o': 1}, 'l-sq': {'o': 1},
        'r-ex': {'o': 1}, 't-ex': {'o': 1},
        'r-2': {'o': 1}, 't-2': {'o': 1},
    })
    for pid in g2:
        s1[pid] = {'o': 0.25}
    sc.change(bi(f'Approximate ∫₀¹ x² dx = {exact_sq} with n = 2 trapezoids: area is {t2}, overshooting by +{e2}.',
                 f'用 n = 2 个梯形近似 ∫₀¹ x² dx = {exact_sq}：面积为 {t2}，高出 +{e2}。'), s1)

    # Step 2: n = 4 trapezoids
    s2_d = {'r-2': {'stroke': GREY}, 't-2': {'fill': GREY}, 'r-4': {'o': 1}, 't-4': {'o': 1}}
    for pid in g2:
        s2_d[pid] = {'o': 0}
    for pid in g4:
        s2_d[pid] = {'o': 0.25}
    sc.change(bi(f'Double to n = 4: area drops to {t4} and the error shrinks by 4× to +{e4}.',
                 f'把区间数翻倍到 n = 4：面积降为 {t4}，误差缩小为四分之一（+{e4}）。'), s2_d)

    # Step 3: n = 8 trapezoids
    s3_d = {
        'r-4': {'stroke': GREY}, 't-4': {'fill': GREY},
        'r-8': {'o': 1}, 't-8': {'o': 1},
    }
    for pid in g4:
        s3_d[pid] = {'o': 0}
    for pid in g8:
        s3_d[pid] = {'o': 0.25}
    sc.change(bi(f'Double again to n = 8: area is {t8} with error +{e8}—confirming error = 1/(6n²).',
                 f'再翻倍到 n = 8：面积为 {t8}，误差 +{e8}，印证误差严格等于 1/(6n²)。'), s3_d)

    # Step 4: Simpson's rule hits 1/3 exactly at n = 2
    s4_d = {
        'r-8': {'stroke': GREY}, 't-8': {'fill': GREY},
        'a-exact': {'o': 0.26},
        'r-s': {'o': 1, 'stroke': YELLOW}, 't-s': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for pid in g8:
        s4_d[pid] = {'o': 0}
    sc.change(bi(f"Simpson's rule is exact for x², so it gives {s2} at n = 2—while trapezoid error quarters with each doubling.",
                 f'辛普森法对 x² 精确，因此在 n = 2 时就给出 {s2}；梯形误差则随区间翻倍缩为四分之一。'), s4_d)

    return sc


def scene_density_weighted_expectation():
    sc = Scene(bi('Weighting by density p(x) = 2x', '按概率密度 p(x) = 2x 加权求期望'), h=310)

    ax = Axes(sc, 'ax', x=44, y=48, w=186, h=150,
              xlim=(0, 1.05), ylim=(0, 2.15),
              xticks=[0, 0.5, 1], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False)

    xs = [i / 60 for i in range(61)]
    pts_sq = [(ax.X(x), ax.Y(x * x)) for x in xs]
    pts_p = [(ax.X(x), ax.Y(2 * x)) for x in xs]
    pts_w = [(ax.X(x), ax.Y(2 * x * x * x)) for x in xs]

    area_sq = [(ax.X(0), ax.Y(0))] + pts_sq + [(ax.X(1), ax.Y(0))]
    area_w = [(ax.X(0), ax.Y(0))] + pts_w + [(ax.X(1), ax.Y(0))]

    _poly(sc, 'a-sq', area_sq, fill=BLUE, stroke=BLUE, sw=1.0, o=0)
    _poly(sc, 'a-w', area_w, fill=TEAL, stroke=TEAL, sw=1.0, o=0)

    sc.polyline('c-sq', pts_sq, color=BLUE, sw=2.3, o=0)
    sc.text('l-sq', ax.X(0.76), ax.Y(0.42), 'x²', size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.polyline('c-p', pts_p, color=PURPLE, sw=2.0, dash='5,3', o=0)
    sc.text('l-p', ax.X(0.42), ax.Y(1.26), 'p(x)=2x', size=13, color=PURPLE, weight=700, anchor='end', o=0)

    sc.polyline('c-w', pts_w, color=TEAL, sw=2.5, o=0)
    sc.text('l-w', 205, 105, 'x²·2x', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right-side comparison cards
    rx, rw = 248, 138
    sc.rect('c1', rx, 56, rw, 72, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('c1-h', rx + rw / 2, 76, bi('Unweighted ∫x²', '未加权 ∫x²'), size=13, color=GREY, weight=600, o=0)
    sc.text('c1-v', rx + rw / 2, 102, f'{exact_sq}', size=20, color=BLUE, weight=700, o=0)
    sc.text('c1-s', rx + rw / 2, 120, bi('uniform density', '均匀密度'), size=13, color=GREY, o=0)

    sc.rect('c2', rx, 142, rw, 72, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c2-h', rx + rw / 2, 162, bi('Weighted E[X²]', '加权 E[X²]'), size=13, color=GREY, weight=600, o=0)
    sc.text('c2-v', rx + rw / 2, 188, f'{exp_exact}', size=20, color=YELLOW, weight=700, o=0)
    sc.text('c2-s', rx + rw / 2, 206, '∫ 2x³ dx', size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 20 + 5,
            bi('Wrong weight answers the wrong probability question',
               '权重选错，算得再准也是在答另一个概率问题'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unweighted x^2 -> area 1/3
    s1 = ax.show(1)
    s1.update({
        'a-sq': {'o': 0.22}, 'c-sq': {'o': 1}, 'l-sq': {'o': 1},
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1},
        'c1-v': {'o': 1, 'fill': YELLOW}, 'c1-s': {'o': 1},
    })
    sc.change(bi(f'Integrating x² alone on [0, 1] gives {exact_sq}, which assumes a uniform density across the interval.',
                 f'在 [0, 1] 上只积分 x² 会得到 {exact_sq}，这隐含着区间上均匀分布的假设。'), s1)

    # Step 2: Introduce density p(x) = 2x
    sc.change(bi('Now introduce the density p(x) = 2x: probability mass is concentrated toward larger x.',
                 '现在引入概率密度 p(x) = 2x：概率质量更多集中在较大的 x 一侧。'), {
        'c1': {'stroke': BLUE}, 'c1-v': {'fill': BLUE},
        'c-p': {'o': 1, 'stroke': YELLOW}, 'l-p': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Weighted integrand x^2 * 2x = 2x^3 -> area 1/2
    sc.change(bi(f'Multiply x² by density 2x to get 2x³: its integral is E[X²] = {exp_exact}, larger than {exact_sq}.',
                 f'把 x² 乘以密度 2x 得到 2x³：其积分为 E[X²] = {exp_exact}，大于 {exact_sq}。'), {
        'a-sq': {'o': 0.08}, 'c-p': {'stroke': PURPLE}, 'l-p': {'fill': PURPLE},
        'a-w': {'o': 0.25}, 'c-w': {'o': 1, 'stroke': YELLOW}, 'l-w': {'o': 1, 'fill': YELLOW},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1}, 'c2-v': {'o': 1}, 'c2-s': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Choosing the wrong weight can yield a numerically accurate answer to the wrong probability question.',
                 '权重选错，数值算得再准，也是在回答另一个概率问题。'), {
        'c-w': {'stroke': TEAL}, 'l-w': {'fill': TEAL},
        'c2': {'stroke': TEAL}, 'c2-v': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [
    ('trapezoid-vs-simpson', scene_trapezoid_vs_simpson),
    ('density-weighted-expectation', scene_density_weighted_expectation),
]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
