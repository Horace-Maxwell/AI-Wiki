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
    sc = Scene(bi('Finer straight slices vs. a curved fit',
                  '切得更细的梯形与贴合曲线的辛普森法'), h=312)

    ax = Axes(sc, 'ax', x=44, y=48, w=150, h=150,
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
        _poly(sc, pid, pts, fill=BLUE, stroke=BLUE, sw=1.6, o=0)
        g2.append(pid)
    for k, pts in enumerate(_trap_polys(ax, 4)):
        pid = f't4-{k}'
        _poly(sc, pid, pts, fill=BLUE, stroke=BLUE, sw=1.4, o=0)
        g4.append(pid)
    for k, pts in enumerate(_trap_polys(ax, 8)):
        pid = f't8-{k}'
        _poly(sc, pid, pts, fill=BLUE, stroke=BLUE, sw=1.2, o=0)
        g8.append(pid)

    sc.polyline('c-sq', pts_sq, color=BLUE, sw=2.4, o=0)
    sc.text('l-sq', ax.X(0.76), ax.Y(0.76), 'y = x²', size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Right-side readout cards
    rx, rw = 220, 166
    sc.rect('r-ex', rx, 52, rw, 28, fill='#172136', stroke=BLUE, sw=1.2, rx=6, o=0)
    sc.text('t-ex', rx + rw / 2, 71, bi(f'True area: {exact_sq}', f'真实面积: {exact_sq}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('r-2', rx, 86, rw, 30, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('t-2', rx + rw / 2, 106, bi(f'2 slices: {t2} (+{e2})', f'2 份: {t2} (+{e2})'), size=13, color=GREY, weight=700, o=0)

    sc.rect('r-4', rx, 122, rw, 30, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('t-4', rx + rw / 2, 142, bi(f'4 slices: {t4} (+{e4})', f'4 份: {t4} (+{e4})'), size=13, color=GREY, weight=700, o=0)

    sc.rect('r-8', rx, 158, rw, 30, fill='#172136', stroke=GREY, sw=1.3, rx=6, o=0)
    sc.text('t-8', rx + rw / 2, 178, bi(f'8 slices: {t8} (+{e8})', f'8 份: {t8} (+{e8})'), size=13, color=GREY, weight=700, o=0)

    sc.rect('r-s', rx, 194, rw, 32, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.text('t-s', rx + rw / 2, 215, bi(f'Curved 2-slice: {s2}', f'抛物线 2 份: {s2}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 20 + 5,
            bi('Doubling straight slices cuts x² error to a quarter',
               '在 x² 上梯形份数每翻一倍，误差就缩成四分之一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 2 trapezoids
    s1 = ax.show(1)
    s1.update({
        'c-sq': {'o': 1}, 'l-sq': {'o': 1},
        'r-ex': {'o': 1}, 't-ex': {'o': 1},
        'r-2': {'o': 1, 'stroke': YELLOW}, 't-2': {'o': 1, 'fill': YELLOW},
    })
    for pid in g2:
        s1[pid] = {'o': 0.28, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'In this worked example of y = x² from zero to one, 2 straight-topped slices give area {t2}, overshooting true {exact_sq} by +{e2}.',
                 f'在零到一上求 y = x² 面积的算例里，切 2 个平顶梯形得 {t2}，比真实面积 {exact_sq} 多出 +{e2}。'), s1)

    # Step 2: n = 4 trapezoids
    s2_d = {
        'r-2': {'stroke': GREY}, 't-2': {'fill': GREY},
        'r-4': {'o': 1, 'stroke': YELLOW}, 't-4': {'o': 1, 'fill': YELLOW},
    }
    for pid in g2:
        s2_d[pid] = {'o': 0}
    for pid in g4:
        s2_d[pid] = {'o': 0.28, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Doubling to 4 narrower slices brings the area down to {t4}, cutting the extra error to a quarter (+{e4}).',
                 f'把梯形翻倍到 4 份后，面积降到 {t4}，多出的误差恰好缩为原来的四分之一（+{e4}）。'), s2_d)

    # Step 3: n = 8 trapezoids
    s3_d = {
        'r-4': {'stroke': GREY}, 't-4': {'fill': GREY},
        'r-8': {'o': 1, 'stroke': YELLOW}, 't-8': {'o': 1, 'fill': YELLOW},
    }
    for pid in g4:
        s3_d[pid] = {'o': 0}
    for pid in g8:
        s3_d[pid] = {'o': 0.28, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Doubling again to 8 slices gives {t8}, shrinking the error by another quarter to +{e8}.',
                 f'再翻倍到 8 份得 {t8}，误差又缩成四分之一，只剩 +{e8}。'), s3_d)

    # Step 4: Simpson's rule hits 1/3 at n = 2
    s4_d = {
        'r-8': {'stroke': GREY}, 't-8': {'fill': GREY},
        'a-exact': {'o': 0.26, 'fill': YELLOW, 'stroke': YELLOW},
        'r-s': {'o': 1, 'stroke': YELLOW}, 't-s': {'o': 1, 'fill': YELLOW},
    }
    for pid in g8:
        s4_d[pid] = {'o': 0}
    sc.change(bi(f'Fitting a parabola across 2 slices (Simpson’s rule) matches x² with zero gap, hitting {s2} right away.',
                 f'改用抛物线贴合顶部的辛普森法，仅 2 份就能严丝合缝地贴住 x²，直接得出 {s2}。'), s4_d)

    # Step 5: Takeaway
    sc.change(bi('In this small example, doubling trapezoid slices quarters error on smooth x², while curved slices fit low-degree polynomials.',
                 '在这个小例子里，光滑曲线 x² 上的梯形份数每翻倍误差就缩成四分之一，而抛物线法能直接贴合低次多项式。'), {
        'a-exact': {'fill': TEAL, 'stroke': TEAL},
        'r-s': {'stroke': TEAL}, 't-s': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_density_weighted_expectation():
    sc = Scene(bi('Why an average must weight by density',
                  '求期望为什么要乘上概率密度'), h=310)

    ax = Axes(sc, 'ax', x=44, y=48, w=182, h=150,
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
    sc.text('l-w', 200, 105, 'x²·2x', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right-side comparison cards
    rx, rw = 242, 144
    sc.rect('c1', rx, 56, rw, 72, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('c1-h', rx + rw / 2, 76, bi('Plain area of x²', '不乘密度的面积'), size=13, color=GREY, weight=600, o=0)
    sc.text('c1-v', rx + rw / 2, 102, f'{exact_sq}', size=20, color=BLUE, weight=700, o=0)
    sc.text('c1-s', rx + rw / 2, 120, bi('treats x equally', '默认各处等可能'), size=13, color=GREY, o=0)

    sc.rect('c2', rx, 142, rw, 72, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c2-h', rx + rw / 2, 162, bi('Weighted average', '乘密度后的期望'), size=13, color=GREY, weight=600, o=0)
    sc.text('c2-v', rx + rw / 2, 188, f'{exp_exact}', size=20, color=TEAL, weight=700, o=0)
    sc.text('c2-s', rx + rw / 2, 206, bi('area of 2x³', '2x³ 下的面积'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Leaving out the density answers the wrong question',
               '漏掉概率密度权重，算得再准也答错了问题'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unweighted x^2 -> area 1/3
    s1 = ax.show(1)
    s1.update({
        'a-sq': {'o': 0.22}, 'c-sq': {'o': 1, 'stroke': YELLOW}, 'l-sq': {'o': 1, 'fill': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1},
        'c1-v': {'o': 1, 'fill': YELLOW}, 'c1-s': {'o': 1},
    })
    sc.change(bi(f'In this made-up example on [0, 1], the plain area under x² is {exact_sq}, which treats every x value as equally likely.',
                 f'在区间 [0, 1] 的这个虚构算例里，直接求 x² 下的面积得 {exact_sq}，相当于默认每个位置出现机会相等。'), s1)

    # Step 2: Introduce density p(x) = 2x
    sc.change(bi('Now suppose larger values happen more often, following the rising probability density line p(x) = 2x.',
                 '现在假设越靠近右端出现得越频繁，概率密度按斜线 p(x) = 2x 递增。'), {
        'c-sq': {'stroke': BLUE}, 'l-sq': {'fill': BLUE},
        'c1': {'stroke': BLUE}, 'c1-v': {'fill': BLUE},
        'c-p': {'o': 1, 'stroke': YELLOW}, 'l-p': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Weighted integrand x^2 * 2x = 2x^3 -> area 1/2
    sc.change(bi(f'Multiplying each x² value by its density 2x gives the curve 2x³, whose area—the weighted average—rises to {exp_exact}.',
                 f'把每个位置的 x² 乘上当地密度 2x 得到曲线 2x³，它下面的面积（即期望）升到 {exp_exact}。'), {
        'a-sq': {'o': 0.08}, 'c-p': {'stroke': PURPLE}, 'l-p': {'fill': PURPLE},
        'a-w': {'o': 0.25}, 'c-w': {'o': 1, 'stroke': YELLOW}, 'l-w': {'o': 1, 'fill': YELLOW},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1}, 'c2-v': {'o': 1, 'fill': YELLOW}, 'c2-s': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, leaving out the probability density computes an accurate area for the wrong probability question.',
                 '在这个小例子里，如果漏乘了概率密度，就算面积求得再准，回答的也是另一个概率问题。'), {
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
