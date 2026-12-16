import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('convexity')
jensen_gap = ns['jensen_gap']
bowl = ns['bowl']
saddle = ns['saddle']

x_pt = [F(2), F(-1)]
y_pt = [F(-1), F(3)]
fx = bowl(x_pt)                                   # 3
fy = bowl(y_pt)                                   # 22
g14 = jensen_gap(bowl, x_pt, y_pt, F(1, 4))       # 99/16
g12 = jensen_gap(bowl, x_pt, y_pt, F(1, 2))       # 33/4

sad_pos = jensen_gap(saddle, [F(1), F(0)], [F(-1), F(0)], F(1, 2))   # 1
sad_neg = jensen_gap(saddle, [F(0), F(1)], [F(0), F(-1)], F(1, 2))   # -1

OUT = R / 'public' / 'anim' / 'convexity'
dims = {}


def scene_chord_above_curve():
    sc = Scene(bi('Chord stays above a convex curve', '凸函数的弦始终位于曲线上方'), h=308)

    ax = Axes(sc, 'ax', x=50, y=50, w=206, h=144,
              xlim=(0.0, 1.0), ylim=(0.0, 24.0),
              xticks=[0, 0.5, 1], yticks=[0, 10, 20],
              xlabel='θ', ylabel='f(z)', shown=False)

    def mix_val(th):
        a = th * float(x_pt[0]) + (1 - th) * float(y_pt[0])
        b = th * float(x_pt[1]) + (1 - th) * float(y_pt[1])
        return (a + b) ** 2 + 2 * b * b

    def chord_val(th):
        return th * float(fx) + (1 - th) * float(fy)

    ts = [i / 40 for i in range(41)]
    sc.polyline('curve', ax.pts(ts, [mix_val(t) for t in ts]), color=BLUE, sw=2.5, o=0)
    sc.line('chord', ax.X(0), ax.Y(float(fy)), ax.X(1), ax.Y(float(fx)),
            color=TEAL, sw=2.0, dash='5 3', o=0)
    sc.circle('py', ax.X(0), ax.Y(float(fy)), 4.0, fill=BLUE, o=0)
    sc.circle('px', ax.X(1), ax.Y(float(fx)), 4.0, fill=BLUE, o=0)

    # Gap at theta = 1/4
    sc.line('g14', ax.X(0.25), ax.Y(mix_val(0.25)), ax.X(0.25), ax.Y(chord_val(0.25)),
            color=YELLOW, sw=2.6, o=0)
    sc.circle('p14c', ax.X(0.25), ax.Y(mix_val(0.25)), 3.8, fill=YELLOW, o=0)
    sc.circle('p14l', ax.X(0.25), ax.Y(chord_val(0.25)), 3.8, fill=YELLOW, o=0)

    # Gap at theta = 1/2
    sc.line('g12', ax.X(0.5), ax.Y(mix_val(0.5)), ax.X(0.5), ax.Y(chord_val(0.5)),
            color=YELLOW, sw=2.8, o=0)
    sc.circle('p12c', ax.X(0.5), ax.Y(mix_val(0.5)), 4.0, fill=YELLOW, o=0)
    sc.circle('p12l', ax.X(0.5), ax.Y(chord_val(0.5)), 4.0, fill=YELLOW, o=0)

    # Right readout card
    sc.rect('card', 270, 50, 114, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 327, 72, bi('Jensen gap', '琴生差值'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 327, 102, f'f(y) = {fy}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 327, 124, f'f(x) = {fx}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 327, 152, f'θ=1/4: +{g14}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 327, 176, f'θ=1/2: +{g12}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('f(θx+(1−θ)y) ≤ θf(x)+(1−θ)f(y)  for all θ ∈ [0, 1]',
               '对任意 θ ∈ [0, 1]，均有 f(θx+(1−θ)y) ≤ θf(x)+(1−θ)f(y)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot bowl along segment between y=(-1,3) and x=(2,-1)
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'px': {'o': 1}, 'py': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Follow a bowl-shaped cost f(z) along the straight segment from y (θ = 0, cost {fy}) to x (θ = 1, cost {fx}).',
                 f'沿连接两点 y（起点 θ = 0，成本 {fy}）与 x（终点 θ = 1，成本 {fx}）的线段，追踪碗状二次成本曲线 f(z)。'), s1)

    # Step 2: Draw chord and check theta = 1/4
    sc.change(bi(f'Connect the two endpoint costs with a straight chord: at mix weight θ = 1/4, the chord sits +{g14} above the curve (the Jensen gap).',
                 f'用直线弦连接两端成本：在混合权重 θ = 1/4 处，弦高出实际曲线 +{g14}（这一差值称为琴生差值）。'), {
        'curve': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'chord': {'o': 1},
        'g14': {'o': 1, 'stroke': YELLOW}, 'p14c': {'o': 1, 'fill': YELLOW}, 'p14l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Check midpoint theta = 1/2
    sc.change(bi(f'At the halfway mix θ = 1/2, the gap widens to +{g12}: mixing two valid choices costs less than averaging their separate costs.',
                 f'在中点混合 θ = 1/2 处，弦高出曲线 +{g12}：把两个方案折中混合后的成本低于两者成本的平均。'), {
        'g14': {'stroke': TEAL, 'o': 0.5}, 'p14c': {'fill': TEAL, 'o': 0.5}, 'p14l': {'fill': TEAL, 'o': 0.5},
        'r3': {'fill': TEAL},
        'g12': {'o': 1, 'stroke': YELLOW}, 'p12c': {'o': 1, 'fill': YELLOW}, 'p12l': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A function on a convex set is convex when this chord stays at or above the curve for every pair of points and every mix weight θ.',
                 '定义在凸集合上的函数，若对任意两点及任意混合比例 θ 都有弦不低于曲线，就称为凸函数。'), {
        'g12': {'stroke': TEAL}, 'p12c': {'fill': TEAL}, 'p12l': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'card': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_saddle_counterexample():
    sc = Scene(bi('One negative gap disproves convexity', '一个负差值反例就能推翻凸性'), h=308)

    # Left: saddle along a-axis (b=0): f(a,0) = a^2 -> chord above, gap = +1
    axL = Axes(sc, 'axL', x=42, y=70, w=136, h=124,
               xlim=(-1.2, 1.2), ylim=(-1.2, 1.2),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='a (b=0)', ylabel='a²−b²', equal=True, shown=False)
    sc.text('hl', 110, 44, bi('Slice b = 0: gap +1', '切片 b = 0：差值 +1'), size=13, color=TEAL, weight=700, o=0)
    sc.line('lx0', axL.X(-1.2), axL.Y(0), axL.X(1.2), axL.Y(0), color=DIM, sw=1.0, o=0)
    xs = [-1.0 + i * 2.0 / 40 for i in range(41)]
    sc.polyline('cl', axL.pts(xs, [v * v for v in xs]), color=BLUE, sw=2.4, o=0)
    sc.line('chl', axL.X(-1), axL.Y(1), axL.X(1), axL.Y(1), color=TEAL, sw=2.0, dash='4 3', o=0)
    sc.line('gl', axL.X(0), axL.Y(0), axL.X(0), axL.Y(1), color=YELLOW, sw=2.6, o=0)
    sc.text('tgl', axL.X(0.14), axL.Y(0.5) + 4, f'+{sad_pos}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right: saddle along b-axis (a=0): f(0,b) = -b^2 -> chord below, gap = -1
    axR = Axes(sc, 'axR', x=232, y=70, w=136, h=124,
               xlim=(-1.2, 1.2), ylim=(-1.2, 1.2),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='b (a=0)', ylabel='a²−b²', equal=True, shown=False)
    sc.text('hr', 300, 44, bi('Slice a = 0: gap −1', '切片 a = 0：差值 −1'), size=13, color=RED, weight=700, o=0)
    sc.line('rx0', axR.X(-1.2), axR.Y(0), axR.X(1.2), axR.Y(0), color=DIM, sw=1.0, o=0)
    sc.polyline('cr', axR.pts(xs, [-v * v for v in xs]), color=BLUE, sw=2.4, o=0)
    sc.line('chr', axR.X(-1), axR.Y(-1), axR.X(1), axR.Y(-1), color=RED, sw=2.0, dash='4 3', o=0)
    sc.line('gr', axR.X(0), axR.Y(0), axR.X(0), axR.Y(-1), color=YELLOW, sw=2.6, o=0)
    sc.text('tgr', axR.X(0.14), axR.Y(-0.5) + 4, f'−{abs(sad_neg)}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('One negative gap disproves convexity; tests ≠ proof',
               '有限次抽查不能证明凸性；只要一个负差值就足以推翻它'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot saddle slice along a-axis (b = 0): curve a^2
    s1 = axL.show(1)
    s1.update({'hl': {'o': 1, 'fill': YELLOW}, 'lx0': {'o': 1}, 'cl': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Slice the saddle surface a² − b² along b = 0: it looks like an upward-curving bowl a².',
                 '沿 b = 0 切开马鞍面 a² − b²，这一方向上的截面是向上弯曲的抛物线 a²。'), s1)

    # Step 2: Draw chord and gap +1 on b = 0 slice
    sc.change(bi(f'Connecting a = −1 and a = 1 on this slice puts the chord +{sad_pos} above the curve at the midpoint—passing every test on this axis.',
                 f'在这一截面上连接 a = −1 与 a = 1，中点处弦高出曲线 +{sad_pos}——光沿这条轴抽查会看似满足凸性。'), {
        'cl': {'stroke': BLUE}, 'chl': {'o': 1},
        'gl': {'o': 1, 'stroke': YELLOW}, 'tgl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Slice along b-axis (a = 0) -> curve -b^2
    s3 = axR.show(1)
    s3.update({'hl': {'fill': TEAL}, 'gl': {'stroke': TEAL}, 'tgl': {'fill': TEAL},
               'hr': {'o': 1, 'fill': YELLOW}, 'rx0': {'o': 1}, 'cr': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Now slice the same surface along the perpendicular axis a = 0: the curve bends downward as −b².',
                 '再换到垂直方向沿 a = 0 切开同一个曲面：截面变成向下拱起的 −b²。'), s3)

    # Step 4: Draw chord between (0, 1) and (0, -1) -> gap = -1
    sc.change(bi(f'Connecting b = −1 and b = 1 drops the chord below the curve with midpoint gap −{abs(sad_neg)}, breaking the convexity rule.',
                 f'连接 b = −1 与 b = 1 时，直线弦落到曲线下方，中点差值变为 −{abs(sad_neg)}，直接违反凸函数定义。'), {
        'cr': {'stroke': BLUE}, 'chr': {'o': 1},
        'gr': {'o': 1, 'stroke': YELLOW}, 'tgr': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A single negative gap disproves convexity right away, whereas passing any finite batch of spot checks never proves every pair works.',
                 '只要抓到一个负差值反例就能立刻推翻凸性；而有限次抽查通过，绝不能证明所有点对都成立。'), {
        'hr': {'fill': RED}, 'gr': {'stroke': RED}, 'tgr': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('chord-above-curve', scene_chord_above_curve),
                 ('saddle-counterexample', scene_saddle_counterexample)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
