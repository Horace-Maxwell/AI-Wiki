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
    sc = Scene(bi('Which error is smaller? Pick a norm',
                  '哪组误差更小？取决于选哪种长度尺子'), h=305)

    ax = Axes(sc, 'ax', x=42, y=60, w=150, h=140,
              xlim=(0, 5.6), ylim=(0, 4.2),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 3],
              xlabel='e₁', ylabel='e₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    pa = (ax.X(5), ax.Y(0))
    pb = (ax.X(3), ax.Y(3))

    sc.arrow('va', ox, oy, pa[0], pa[1], color=BLUE, sw=2.8, o=0)
    sc.text('la', ax.X(4.1), oy - 14, 'a = (5, 0)', size=13, color=BLUE, weight=700, o=0)
    sc.arrow('vb', ox, oy, pb[0], pb[1], color=TEAL, sw=2.8, o=0)
    sc.text('lb', pb[0], pb[1] - 12, 'b = (3, 3)', size=13, color=TEAL, weight=700, o=0)

    bx0, bw_max = 240, 114

    def bar_w(val):
        return (val / 6.5) * bw_max

    sc.text('r-hdr', 298, 56, bi('Measured size', '度量大小'), size=13, color=GREY, weight=700, o=0)

    # L1 row
    sc.text('m1-t', 222, 92, 'L₁', size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('l1a', 236, 88, 'a', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.rect('b1a', bx0, 78, bar_w(na[0]), 12, fill=BLUE, stroke='none', rx=3, o=0)
    sc.text('v1a', bx0 + bar_w(na[0]) + 6, 88, f'{na[0]:g}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l1b', 236, 104, 'b', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.rect('b1b', bx0, 94, bar_w(nb[0]), 12, fill=TEAL, stroke='none', rx=3, o=0)
    sc.text('v1b', bx0 + bar_w(nb[0]) + 6, 104, f'{nb[0]:g}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # L2 row
    sc.text('m2-t', 222, 144, 'L₂', size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('l2a', 236, 140, 'a', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.rect('b2a', bx0, 130, bar_w(na[1]), 12, fill=BLUE, stroke='none', rx=3, o=0)
    sc.text('v2a', bx0 + bar_w(na[1]) + 6, 140, f'{na[1]:g}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l2b', 236, 156, 'b', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.rect('b2b', bx0, 146, bar_w(nb[1]), 12, fill=TEAL, stroke='none', rx=3, o=0)
    sc.text('v2b', bx0 + bar_w(nb[1]) + 6, 156, f'{nb[1]:.2f}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Linf row
    sc.text('mi-t', 222, 196, 'L∞', size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('lia', 236, 192, 'a', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.rect('bia', bx0, 182, bar_w(na[2]), 12, fill=BLUE, stroke='none', rx=3, o=0)
    sc.text('via', bx0 + bar_w(na[2]) + 6, 192, f'{na[2]:g}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('lib', 236, 208, 'b', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.rect('bib', bx0, 198, bar_w(nb[2]), 12, fill=TEAL, stroke='none', rx=3, o=0)
    sc.text('vib', bx0 + bar_w(nb[2]) + 6, 208, f'{nb[2]:g}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('bot', 20, 248, 360, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bot-t', 200, 248 + 17 + 5,
            bi(f'L₁ picks a ({na[0]:g} < {nb[0]:g});  L₂ & L∞ pick b',
               f'L₁ 选 a（{na[0]:g} < {nb[0]:g}）；L₂ 与 L∞ 选 b'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: plot a=(5,0) and b=(3,3)
    s1 = ax.show(1)
    s1.update({
        'va': {'o': 1}, 'la': {'o': 1, 'fill': YELLOW},
        'vb': {'o': 1}, 'lb': {'o': 1, 'fill': YELLOW},
        'r-hdr': {'o': 1},
    })
    sc.change(bi('In this made-up comparison in shared units, method a misses by (5, 0) while method b misses by (3, 3).',
                 '在这个同单位的虚构对比里，方法 a 的两项误差是 (5, 0)，方法 b 的两项误差是 (3, 3)。'), s1)

    # Step 2: L1 norm favors a
    sc.change(bi(f'Adding absolute errors (L₁ norm) gives {na[0]:g} for a versus {nb[0]:g} for b, so one big miss looks smaller.',
                 f'若把绝对误差直接相加（L₁ 范数），a 得 {na[0]:g} 而 b 得 {nb[0]:g}，单次大失误反而显得更小。'), {
        'la': {'fill': BLUE}, 'lb': {'fill': TEAL},
        'm1-t': {'o': 1, 'fill': YELLOW},
        'l1a': {'o': 1}, 'b1a': {'o': 1, 'fill': YELLOW}, 'v1a': {'o': 1, 'fill': YELLOW},
        'l1b': {'o': 1}, 'b1b': {'o': 1}, 'v1b': {'o': 1},
    })

    # Step 3: L2 norm flips to b
    sc.change(bi(f'Measuring straight-line length (L₂ norm) gives {nb[1]:.2f} for b versus {na[1]:g} for a, flipping the winner to b.',
                 f'若改量直线对角长度（L₂ 范数），b 约为 {nb[1]:.2f} 而 a 为 {na[1]:g}，胜负立刻反转给 b。'), {
        'm1-t': {'fill': GREY}, 'b1a': {'fill': BLUE}, 'v1a': {'fill': BLUE},
        'm2-t': {'o': 1, 'fill': YELLOW},
        'l2a': {'o': 1}, 'b2a': {'o': 1}, 'v2a': {'o': 1},
        'l2b': {'o': 1}, 'b2b': {'o': 1, 'fill': YELLOW}, 'v2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Linf norm favors b
    sc.change(bi(f'Checking only the worst single miss (L∞ norm) scores {nb[2]:g} for b versus {na[2]:g} for a, again favoring b.',
                 f'若只看最糟的单项误差（L∞ 范数），b 只有 {nb[2]:g} 而 a 为 {na[2]:g}，同样偏爱误差分散的 b。'), {
        'm2-t': {'fill': GREY}, 'b2b': {'fill': TEAL}, 'v2b': {'fill': TEAL},
        'mi-t': {'o': 1, 'fill': YELLOW},
        'lia': {'o': 1}, 'bia': {'o': 1}, 'via': {'o': 1},
        'lib': {'o': 1}, 'bib': {'o': 1, 'fill': YELLOW}, 'vib': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope
    sc.change(bi('In this small example, none of the three rules is wrong: choosing a norm decides whether you punish total miss or big spikes.',
                 '在这个小例子里，三种尺子都没有算错：选择哪种范数，就是在规定更惩罚总误差还是单次尖峰。'), {
        'mi-t': {'fill': GREY}, 'bib': {'fill': TEAL}, 'vib': {'fill': TEAL},
        'bot': {'o': 1}, 'bot-t': {'o': 1},
    })

    return sc


def scene_norms_and_normalize():
    sc = Scene(bi('Measuring (3, −4) and scaling to 1',
                  '向量 (3, −4) 的三种长度与单位缩放'), h=318)
    ax = Axes(sc, 'ax', x=48, y=48, w=188, h=172,
              xlim=(-1.2, 4.0), ylim=(-4.6, 1.2),
              xticks=[-1, 0, 1, 2, 3, 4], yticks=[-4, -3, -2, -1, 0, 1],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(3), ax.Y(-4)
    pux, puy = ax.X(ux[0]), ax.Y(ux[1])

    sc.line('ax-x0', ax.X(-1.2), oy, ax.X(4.0), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-4.6), ox, ax.Y(1.2), color=DIM, sw=1.1, o=0)

    circ_pts = [(ax.X(math.cos(a)), ax.Y(math.sin(a))) for a in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', circ_pts, color=DIM, sw=1.5, dash='4 3', o=0)

    sc.line('l1-h', ox, oy, px, oy, color=GREY, sw=2.4, dash='5 3', o=0)
    sc.line('l1-v', px, oy, px, py, color=GREY, sw=2.4, dash='5 3', o=0)
    sc.line('li-v', px, oy, px, py, color=PURPLE, sw=3.4, o=0)

    sc.arrow('vx', ox, oy, px, py, color=BLUE, sw=2.8, o=0)
    sc.circle('dot-x', px, py, 4.5, fill=BLUE, o=0)
    sc.text('lbl-x', px - 10, py + 6, 'x = (3, −4)', size=13, color=BLUE, weight=700, anchor='end', o=0)

    sc.arrow('vu', ox, oy, pux, puy, color=TEAL, sw=3.0, o=0)
    sc.circle('dot-u', pux, puy, 4.5, fill=TEAL, o=0)
    sc.text('lbl-u', pux + 16, puy - 12, f'({ux[0]:g}, {ux[1]:g})',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    rx = 252
    sc.text('r1', rx, 78, f'‖x‖₁ = {nx[0]:g}', size=14, color=GREY, weight=700, anchor='start', o=0)
    sc.text('r2', rx, 110, f'‖x‖₂ = {nx[1]:g}', size=14, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('ri', rx, 142, f'‖x‖∞ = {nx[2]:g}', size=14, color=PURPLE, weight=700, anchor='start', o=0)
    sc.text('ro', rx, 176, '‖x‖∞ ≤ ‖x‖₂ ≤ ‖x‖₁', size=13, color=GREY, weight=600, anchor='start', o=0)
    sc.text('rn', rx, 210, f'‖x / {nx[1]:g}‖₂ = 1', size=14, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('bar', 16, 268, 368, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bt', 200, 268 + 17 + 5,
            bi('Match coordinate units first; 0 cannot rescale',
               '先对齐各坐标单位尺度；零向量无法做单位缩放'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: vector x = (3, -4)
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'vx': {'o': 1}, 'dot-x': {'o': 1, 'fill': YELLOW}, 'lbl-x': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Start with made-up vector x = (3, −4): three units right and four units down from the origin.',
                 '从虚构向量 x = (3, −4) 出发：从原点向右走三格、向下走四格。'), s1)

    # Step 2: L1 = 7
    sc.change(bi(f'Grid-walk length L₁ adds the two leg sizes along the axes: 3 + 4 = {nx[0]:g}.',
                 f'沿坐标网格走折线的 L₁ 长度把两段绝对值相加：3 + 4 = {nx[0]:g}。'), {
        'vx': {'o': 0.55}, 'dot-x': {'fill': BLUE, 'o': 0.55}, 'lbl-x': {'fill': BLUE, 'o': 0.75},
        'l1-h': {'o': 1, 'stroke': YELLOW}, 'l1-v': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: L2 = 5
    sc.change(bi(f'Straight-line length L₂ takes the diagonal shortcut across the right triangle, giving {nx[1]:g}.',
                 f'直线对角长度 L₂ 沿直角三角形斜边直接测量，得出长度为 {nx[1]:g}。'), {
        'l1-h': {'stroke': GREY, 'o': 0.3}, 'l1-v': {'stroke': GREY, 'o': 0.3}, 'r1': {'fill': GREY},
        'vx': {'o': 1}, 'dot-x': {'fill': YELLOW, 'o': 1}, 'lbl-x': {'fill': YELLOW, 'o': 1},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Linf = 4
    sc.change(bi(f'Worst-coordinate size L∞ keeps only the larger leg ({nx[2]:g}), illustrating {nx[2]:g} ≤ {nx[1]:g} ≤ {nx[0]:g}.',
                 f'最大单项幅度 L∞ 只保留较长的一条边（{nx[2]:g}），满足大小顺序 {nx[2]:g} ≤ {nx[1]:g} ≤ {nx[0]:g}。'), {
        'vx': {'o': 0.5}, 'dot-x': {'fill': BLUE, 'o': 0.5}, 'lbl-x': {'fill': BLUE, 'o': 0.75},
        'r2': {'fill': BLUE},
        'li-v': {'o': 1, 'stroke': YELLOW}, 'ri': {'o': 1, 'fill': YELLOW}, 'ro': {'o': 1},
    })

    # Step 5: Normalize x / 5 = (0.6, -0.8)
    sc.change(bi(f'Dividing x by its straight-line length {nx[1]:g} shrinks it to ({ux[0]:g}, {ux[1]:g}) on the radius-1 circle.',
                 f'把 x 除以直线长度 {nx[1]:g}，会沿原方向缩到半径为 1 的圆周点 ({ux[0]:g}, {ux[1]:g}) 上。'), {
        'l1-h': {'o': 0}, 'l1-v': {'o': 0}, 'li-v': {'o': 0},
        'ri': {'fill': PURPLE},
        'vx': {'o': 0.45}, 'dot-x': {'o': 0.45}, 'lbl-x': {'o': 0.85},
        'ucirc': {'o': 1}, 'vu': {'o': 1},
        'dot-u': {'o': 1, 'fill': YELLOW}, 'lbl-u': {'o': 1, 'fill': YELLOW},
        'rn': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway & scope
    sc.change(bi('In practice, norms only compare coordinates meaningfully when their units and scales are matched first, and zero cannot be rescaled.',
                 '实际使用时，只有先对齐各坐标的单位与尺度，范数大小才可比；且零向量无法做单位缩放。'), {
        'dot-u': {'fill': TEAL}, 'lbl-u': {'fill': TEAL}, 'rn': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('three-norms-compare', scene_three_norms_compare),
                 ('norms-and-normalize', scene_norms_and_normalize)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
