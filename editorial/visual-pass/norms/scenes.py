import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('norms')

vector_norms = ns['vector_norms']
normalize = ns['normalize']

na = vector_norms([5, 0])   # (5.0, 5.0, 5)
nb = vector_norms([3, 3])   # (6.0, 4.2426..., 3)
nx = vector_norms([3, -4])  # (7.0, 5.0, 4)
ux = normalize([3, -4])     # [0.6, -0.8]

OUT = R / 'public' / 'anim' / 'norms'
dims = {}


def scene_three_norms_compare():
    sc = Scene(bi('Which error is smaller? The norm decides', '哪个误差更小？取决于选哪种范数'), h=305)

    # Left: 2D plot of a=(5,0) and b=(3,3) with equal=True
    ax = Axes(sc, 'ax', x=42, y=60, w=150, h=140,
              xlim=(0, 5.6), ylim=(0, 4.2),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 3],
              xlabel='e₁', ylabel='e₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    pa = (ax.X(5), ax.Y(0))
    pb = (ax.X(3), ax.Y(3))

    sc.arrow('va', ox, oy, pa[0], pa[1], color=YELLOW, sw=2.8, o=0)
    sc.text('la', ax.X(4.1), oy - 14, 'a=(5,0)', size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('vb', ox, oy, pb[0], pb[1], color=YELLOW, sw=2.8, o=0)
    sc.text('lb', pb[0] - 4, pb[1] - 14, 'b=(3,3)', size=13, color=YELLOW, weight=700, o=0)

    # Right: bar panel comparing a (BLUE) vs b (TEAL) for L1, L2, Linf
    bx0, bw_max = 240, 114
    def bar_w(val):
        return (val / 6.5) * bw_max

    sc.text('r-hdr', 298, 56, bi('Measured size', '度量结果'), size=13, color=GREY, weight=700, o=0)

    # L1 row
    sc.text('m1-t', 222, 92, 'L1', size=13, color=YELLOW, weight=700, anchor='end', o=0)
    sc.text('l1a', 236, 88, 'a', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.rect('b1a', bx0, 78, bar_w(na[0]), 12, fill=YELLOW, stroke='none', rx=3, o=0)
    sc.text('v1a', bx0 + bar_w(na[0]) + 6, 88, f'{na[0]:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l1b', 236, 104, 'b', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.rect('b1b', bx0, 94, bar_w(nb[0]), 12, fill=TEAL, stroke='none', rx=3, o=0)
    sc.text('v1b', bx0 + bar_w(nb[0]) + 6, 104, f'{nb[0]:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # L2 row
    sc.text('m2-t', 222, 144, 'L2', size=13, color=YELLOW, weight=700, anchor='end', o=0)
    sc.text('l2a', 236, 140, 'a', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.rect('b2a', bx0, 130, bar_w(na[1]), 12, fill=BLUE, stroke='none', rx=3, o=0)
    sc.text('v2a', bx0 + bar_w(na[1]) + 6, 140, f'{na[1]:g}', size=13, color=GREY, anchor='start', o=0)
    sc.text('l2b', 236, 156, 'b', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.rect('b2b', bx0, 146, bar_w(nb[1]), 12, fill=YELLOW, stroke='none', rx=3, o=0)
    sc.text('v2b', bx0 + bar_w(nb[1]) + 6, 156, f'{nb[1]:.2f}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Linf row
    sc.text('mi-t', 222, 196, 'L∞', size=13, color=YELLOW, weight=700, anchor='end', o=0)
    sc.text('lia', 236, 192, 'a', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.rect('bia', bx0, 182, bar_w(na[2]), 12, fill=BLUE, stroke='none', rx=3, o=0)
    sc.text('via', bx0 + bar_w(na[2]) + 6, 192, f'{na[2]:g}', size=13, color=GREY, anchor='start', o=0)
    sc.text('lib', 236, 208, 'b', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.rect('bib', bx0, 198, bar_w(nb[2]), 12, fill=YELLOW, stroke='none', rx=3, o=0)
    sc.text('vib', bx0 + bar_w(nb[2]) + 6, 208, f'{nb[2]:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway strip (clear of e1 axis label)
    sc.rect('bot', 24, 248, 352, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bot-t', 200, 248 + 17 + 5,
            bi(f'L1 favors a ({na[0]:g} < {nb[0]:g});  L2 & L∞ favor b',
               f'L1 偏爱 a ({na[0]:g} < {nb[0]:g})；L2 与 L∞ 偏爱 b'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: plot a=(5,0) and b=(3,3) highlighted in YELLOW
    s1 = ax.show(1)
    s1.update({'va': {'o': 1}, 'la': {'o': 1}, 'vb': {'o': 1}, 'lb': {'o': 1}, 'r-hdr': {'o': 1}})
    sc.change(bi('Compare two residuals in the same units: a = (5, 0) vs. b = (3, 3).',
                 '比较同一单位下的两个残差：a = (5, 0) 与 b = (3, 3)。'), s1)

    # Step 2: L1 norm favors a
    sc.change(bi(f'Under L1 (sum of absolute errors), a scores {na[0]:g} and b scores {nb[0]:g}—so a looks smaller.',
                 f'按 L1（绝对误差之和），a 为 {na[0]:g}、b 为 {nb[0]:g}，所以 a 更小。'), {
        'va': {'stroke': BLUE, 'o': 0.85}, 'la': {'fill': BLUE, 'o': 0.85},
        'vb': {'stroke': TEAL, 'o': 0.85}, 'lb': {'fill': TEAL, 'o': 0.85},
        'm1-t': {'o': 1}, 'l1a': {'o': 1}, 'b1a': {'o': 1}, 'v1a': {'o': 1},
        'l1b': {'o': 1}, 'b1b': {'o': 1}, 'v1b': {'o': 1},
    })

    # Step 3: L2 norm flips to b
    sc.change(bi(f'Under L2 (straight-line length), b ≈ {nb[1]:.2f} beats a = {na[1]:g}—the winner flips.',
                 f'换用 L2（直线长度），b ≈ {nb[1]:.2f} 小于 a = {na[1]:g}，胜负反转。'), {
        'm1-t': {'fill': GREY, 'o': 0.65}, 'b1a': {'fill': BLUE, 'o': 0.55}, 'v1a': {'fill': GREY, 'o': 0.65},
        'b1b': {'fill': TEAL, 'o': 0.55}, 'v1b': {'fill': GREY, 'o': 0.65},
        'm2-t': {'o': 1}, 'l2a': {'o': 1}, 'b2a': {'o': 1}, 'v2a': {'o': 1},
        'l2b': {'o': 1}, 'b2b': {'o': 1}, 'v2b': {'o': 1},
    })

    # Step 4: Linf norm favors b
    sc.change(bi(f'Under L∞ (largest single error), b scores {nb[2]:g} versus a = {na[2]:g}.',
                 f'换用 L∞（最大单项误差），b 只有 {nb[2]:g}，小于 a 的 {na[2]:g}。'), {
        'm2-t': {'fill': GREY, 'o': 0.65}, 'b2a': {'o': 0.55}, 'v2a': {'o': 0.55},
        'b2b': {'fill': TEAL, 'o': 0.55}, 'v2b': {'fill': GREY, 'o': 0.65},
        'mi-t': {'o': 1}, 'lia': {'o': 1}, 'bia': {'o': 1}, 'via': {'o': 1},
        'lib': {'o': 1}, 'bib': {'o': 1}, 'vib': {'o': 1},
    })

    # Step 5: Takeaway (a = BLUE, b = TEAL throughout)
    sc.change(bi('None of the three is wrong—choosing a norm chooses how errors are weighed.',
                 '三种算法都没错，选范数本质上是在规定如何衡量误差。'), {
        'm1-t': {'fill': GREY, 'o': 1}, 'b1a': {'fill': BLUE, 'o': 1}, 'v1a': {'fill': BLUE, 'o': 1},
        'b1b': {'fill': TEAL, 'o': 1}, 'v1b': {'fill': TEAL, 'o': 1},
        'm2-t': {'fill': GREY, 'o': 1}, 'b2a': {'fill': BLUE, 'o': 1}, 'v2a': {'fill': BLUE, 'o': 1},
        'b2b': {'fill': TEAL, 'o': 1}, 'v2b': {'fill': TEAL, 'o': 1},
        'mi-t': {'fill': GREY, 'o': 1}, 'bia': {'fill': BLUE, 'o': 1}, 'via': {'fill': BLUE, 'o': 1},
        'bib': {'fill': TEAL, 'o': 1}, 'vib': {'fill': TEAL, 'o': 1},
        'bot': {'o': 1}, 'bot-t': {'o': 1},
    })

    return sc


def scene_norms_and_normalize():
    sc = Scene(bi('Three norms of (3, -4) and unit scaling', '(3, -4) 的三种范数与单位归一化'), h=305)
    ax = Axes(sc, 'ax', x=48, y=54, w=206, h=190,
              xlim=(-1.2, 4.0), ylim=(-4.6, 1.2),
              xticks=[-1, 0, 1, 2, 3, 4], yticks=[-4, -3, -2, -1, 0, 1],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(3), ax.Y(-4)
    pux, puy = ax.X(ux[0]), ax.Y(ux[1])

    # Axis lines through 0
    sc.line('ax-x0', ax.X(-1.2), oy, ax.X(4.0), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-4.6), ox, ax.Y(1.2), color=DIM, sw=1.1, o=0)

    # Unit circle
    circ_pts = [(ax.X(math.cos(a)), ax.Y(math.sin(a))) for a in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', circ_pts, color=DIM, sw=1.5, dash='4 3', o=0)

    # L1 Manhattan legs: (0,0)->(3,0)->(3,-4)
    sc.line('l1-h', ox, oy, px, oy, color=YELLOW, sw=2.6, dash='5 3', o=0)
    sc.line('l1-v', px, oy, px, py, color=YELLOW, sw=2.6, dash='5 3', o=0)
    # Linf highlight on vertical leg |-4|=4
    sc.line('li-v', px, oy, px, py, color=YELLOW, sw=3.4, o=0)

    # Vector x = (3, -4) and normalized vector (0.6, -0.8)
    sc.arrow('vx', ox, oy, px, py, color=YELLOW, sw=2.8, o=0)
    sc.circle('dot-x', px, py, 4.5, fill=YELLOW, o=0)
    sc.text('lbl-x', px - 8, py + 4, 'x=(3,-4)', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    sc.arrow('vu', ox, oy, pux, puy, color=YELLOW, sw=3.0, o=0)
    sc.circle('dot-u', pux, puy, 4.5, fill=YELLOW, o=0)
    sc.text('lbl-u', pux + 12, puy - 12, f'({ux[0]:g},{ux[1]:g})', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right readout column
    rx = 264
    sc.text('r1', rx, 86, f'‖x‖₁ = {nx[0]:g}', size=14, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('r2', rx, 120, f'‖x‖₂ = {nx[1]:g}', size=14, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('ri', rx, 154, f'‖x‖∞ = {nx[2]:g}', size=14, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('ro', rx, 192, '‖x‖∞ ≤ ‖x‖₂ ≤ ‖x‖₁', size=13, color=GREY, weight=600, anchor='start', o=0)
    sc.text('rn', rx, 228, f'‖x / {nx[1]:g}‖₂ = 1', size=14, color=YELLOW, weight=700, anchor='start', o=0)

    # Step 1: vector x = (3, -4) highlighted in YELLOW
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'vx': {'o': 1}, 'dot-x': {'o': 1}, 'lbl-x': {'o': 1}})
    sc.change(bi('Plot x = (3, -4) from the article.',
                 '先画出本文的向量 x = (3, -4)。'), s1)

    # Step 2: L1 = 7
    sc.change(bi(f'L1 walks along the axes: |3| + |-4| = {nx[0]:g}.',
                 f'L1 沿坐标轴走折线：|3| + |-4| = {nx[0]:g}。'), {
        'vx': {'stroke': BLUE, 'o': 0.55}, 'dot-x': {'fill': BLUE, 'o': 0.55}, 'lbl-x': {'fill': BLUE, 'o': 0.75},
        'l1-h': {'o': 1}, 'l1-v': {'o': 1}, 'r1': {'o': 1},
    })

    # Step 3: L2 = 5
    sc.change(bi(f'L2 measures the straight-line diagonal: √(3² + (-4)²) = {nx[1]:g}.',
                 f'L2 量直线长度：√(3² + (-4)²) = {nx[1]:g}。'), {
        'l1-h': {'o': 0.25}, 'l1-v': {'o': 0.25}, 'r1': {'fill': GREY, 'o': 0.7},
        'vx': {'stroke': YELLOW, 'o': 1}, 'dot-x': {'fill': YELLOW, 'o': 1}, 'lbl-x': {'fill': YELLOW, 'o': 1},
        'r2': {'o': 1},
    })

    # Step 4: Linf = 4
    sc.change(bi(f'L∞ keeps only the largest coordinate magnitude: max(3, 4) = {nx[2]:g}, so {nx[2]:g} ≤ {nx[1]:g} ≤ {nx[0]:g}.',
                 f'L∞ 只看最大绝对坐标：max(3, 4) = {nx[2]:g}，满足 {nx[2]:g} ≤ {nx[1]:g} ≤ {nx[0]:g}。'), {
        'vx': {'stroke': BLUE, 'o': 0.5}, 'dot-x': {'fill': BLUE, 'o': 0.5}, 'lbl-x': {'fill': BLUE, 'o': 0.7},
        'r2': {'fill': GREY, 'o': 0.7},
        'li-v': {'o': 1}, 'ri': {'o': 1}, 'ro': {'o': 1},
    })

    # Step 5: Normalize x / 5 = (0.6, -0.8)
    sc.change(bi(f'Dividing by ‖x‖₂ = {nx[1]:g} shrinks x along the same ray to ({ux[0]:g}, {ux[1]:g}) on the unit circle.',
                 f'除以 ‖x‖₂ = {nx[1]:g}，把 x 沿原方向缩到单位圆上的 ({ux[0]:g}, {ux[1]:g})。'), {
        'l1-h': {'o': 0}, 'l1-v': {'o': 0}, 'li-v': {'o': 0},
        'r1': {'fill': GREY, 'o': 0.85}, 'r2': {'fill': TEAL, 'o': 0.85}, 'ri': {'fill': GREY, 'o': 0.85},
        'vx': {'o': 0.4, 'stroke': BLUE}, 'dot-x': {'o': 0.4, 'fill': BLUE}, 'lbl-x': {'o': 0.85, 'fill': BLUE},
        'ucirc': {'o': 1}, 'vu': {'o': 1}, 'dot-u': {'o': 1}, 'lbl-u': {'o': 1}, 'rn': {'o': 1},
    })

    return sc


for name, fn in [('three-norms-compare', scene_three_norms_compare), ('norms-and-normalize', scene_norms_and_normalize)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
