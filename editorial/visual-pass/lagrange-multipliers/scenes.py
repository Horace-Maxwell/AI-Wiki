import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lagrange-multipliers')
project_sum = ns['project_sum']

x2, nu2, loss2 = project_sum([3, 1], 2)   # [2, 0], 1, 1
x3, nu3, loss3 = project_sum([3, 1], 3)   # [5/2, 1/2], 1/2, 1/4

OUT = R / 'public' / 'anim' / 'lagrange-multipliers'
dims = {}


def scene_gradient_meets_line():
    sc = Scene(bi('Gradient balances the constraint normal', '目标梯度与约束法向在最优点平衡'), h=308)

    ax = Axes(sc, 'ax', x=46, y=48, w=178, h=148,
              xlim=(-0.4, 3.6), ylim=(-1.1, 2.3),
              xticks=[0, 1, 2, 3], yticks=[-1, 0, 1, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    sc.line('ax-x0', ax.X(-0.4), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.0, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-1.1), ax.X(0), ax.Y(2.3), color=DIM, sw=1.0, o=0)

    # Allowed line x1 + x2 = 2
    sc.line('cline', ax.X(-0.2), ax.Y(2.2), ax.X(3.0), ax.Y(-1.0), color=TEAL, sw=2.2, o=0)
    sc.text('lcl', ax.X(0.18), ax.Y(2.05), 'x₁+x₂=2', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Target a = (3, 1) and circle of radius sqrt(2) tangent at (2, 0) (drawn as polyline)
    ax3, ay1 = ax.X(3), ax.Y(1)
    r = math.sqrt(2)
    ring_pts = [(ax.X(3 + r * math.cos(math.pi * (0.65 + 0.9 * k / 32))),
                 ax.Y(1 + r * math.sin(math.pi * (0.65 + 0.9 * k / 32)))) for k in range(33)]
    sc.polyline('ring', ring_pts, color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.circle('pa', ax3, ay1, 4.2, fill=BLUE, o=0)
    sc.text('la', ax3 - 6, ay1 - 12, 'a=(3,1)', size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Optimal point x* = (2, 0)
    px, py = ax.X(float(x2[0])), ax.Y(float(x2[1]))
    sc.circle('pxs', px, py, 4.6, fill=YELLOW, o=0)
    sc.text('lxs', ax.X(2.65), ax.Y(0.22), 'x*', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Gradients at x* = (2, 0): ∇f = (-1, -1) and ν*∇c = (1, 1)
    sc.arrow('vgf', px, py, ax.X(1), ax.Y(-1), color=YELLOW, sw=2.6, o=0)
    sc.text('lgf', ax.X(1.42), ax.Y(-0.95), '∇f', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.arrow('vgc', px, py, ax.X(3), ax.Y(1), color=PURPLE, sw=2.6, o=0)
    sc.text('lgc', ax.X(2.42), ax.Y(0.85), 'ν*∇c', size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Right readout card
    sc.rect('card', 238, 52, 148, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 74, bi('At x* = (2, 0)', '在 x* = (2, 0)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 102, '∇f = (−1, −1)', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 128, f'ν* = {nu2}, ∇c = (1, 1)', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 312, 156, '∇f + ν*∇c = 0', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 312, 182, f'loss = {loss2} + t²', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 248 + 19 + 5,
            bi('Any feasible shift (t, −t) adds +t²: unique global min',
               '沿直线任移 (t, −t) 都会增加 +t²：唯一全局最小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Target a=(3,1) and allowed line x1+x2=2
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'cline': {'o': 1}, 'lcl': {'o': 1}, 'pa': {'o': 1}, 'la': {'o': 1}})
    sc.change(bi('Target a = (3, 1) lies off the allowed line x₁ + x₂ = 2.',
                 '目标点 a = (3, 1) 不在允许的直线 x₁ + x₂ = 2 上。'), s1)

    # Step 2: Loss circle touches line at x* = (2, 0)
    sc.change(bi(f'The closest point on the line is x* = ({x2[0]}, {x2[1]}), where a loss circle is tangent to the line.',
                 f'直线上最近的点是 x* = ({x2[0]}, {x2[1]})，损失等高圆恰好在此与直线相切。'), {
        'ring': {'o': 1}, 'pxs': {'o': 1}, 'lxs': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
    })

    # Step 3: Gradient balance ∇f + ν*∇c = 0
    sc.change(bi(f'At (2, 0), ∇f = (−1, −1) is nonzero but exactly balanced by ν*∇c = (1, 1) with ν* = {nu2}.',
                 f'在 (2, 0) 处，∇f = (−1, −1) 虽非零，却与 ν* = {nu2} 的约束法向 ν*∇c = (1, 1) 正好抵消。'), {
        'vgf': {'o': 1}, 'lgf': {'o': 1}, 'vgc': {'o': 1, 'stroke': YELLOW}, 'lgc': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1}, 'r2': {'o': 1}, 'r3': {'o': 1},
    })

    # Step 4: Global minimum check
    sc.change(bi(f'Any nonzero shift (t, −t) along the line raises loss from {loss2} to {loss2} + t², proving the unique global minimum.',
                 f'沿直线任意非零移动 (t, −t) 都会把损失从 {loss2} 增至 {loss2} + t²，证明这是唯一全局最小。'), {
        'vgf': {'stroke': BLUE}, 'lgf': {'fill': BLUE}, 'vgc': {'stroke': PURPLE}, 'lgc': {'fill': PURPLE}, 'pxs': {'fill': TEAL}, 'lxs': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW}, 'card': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_multiplier_sensitivity():
    sc = Scene(bi('Multiplier −ν* is a local sensitivity', '乘子 −ν* 是最优值的局部导数'), h=308)

    ax = Axes(sc, 'ax', x=52, y=48, w=206, h=144,
              xlim=(1.4, 4.2), ylim=(-0.2, 1.8),
              xticks=[2, 3, 4], yticks=[0, 0.5, 1.0, 1.5],
              xlabel='b', ylabel='V(b)', shown=False)

    sc.line('ax-x0', ax.X(1.4), ax.Y(0), ax.X(4.2), ax.Y(0), color=DIM, sw=1.0, o=0)

    bs = [1.5 + i * 2.6 / 52 for i in range(53)]
    sc.polyline('vcurve', ax.pts(bs, [(4 - b) ** 2 / 4 for b in bs]), color=BLUE, sw=2.5, o=0)

    # Tangent at b = 2: V(b) ~= 1 - 1*(b - 2)
    sc.line('vtan', ax.X(1.6), ax.Y(1.4), ax.X(3.15), ax.Y(-0.15),
            color=TEAL, sw=2.0, dash='5 3', o=0)

    sc.circle('p2', ax.X(2), ax.Y(float(loss2)), 4.5, fill=YELLOW, o=0)
    sc.circle('p3ex', ax.X(3), ax.Y(float(loss3)), 4.5, fill=YELLOW, o=0)
    sc.circle('p3ln', ax.X(3), ax.Y(0.0), 4.0, fill=TEAL, o=0)
    sc.line('gap', ax.X(3), ax.Y(0.0), ax.X(3), ax.Y(float(loss3)), color=YELLOW, sw=2.6, o=0)
    sc.text('lgap', ax.X(3.12), ax.Y(0.46), '+1/4', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right readout card
    sc.rect('card', 272, 48, 114, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 329, 70, 'V(b)=(4−b)²/4', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 329, 98, f'b=2: V={loss2}, ν*={nu2}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 329, 124, "V'(2) = −ν* = −1", size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 329, 152, f'b=3: V={loss3}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 329, 176, bi('drop 3/4 ≠ 1', '实降 3/4 ≠ 1'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 248 + 19 + 5,
            bi("V'(b) = −ν* is local slope, not a unit-step drop",
               "V'(b) = −ν* 给出局部斜率，不等于整单位变化的精确降幅"),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot V(b) and mark b = 2
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'vcurve': {'o': 1}, 'p2': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Plot the optimal loss V(b) = (4 − b)²/4: at b = 2, V(2) = {loss2} with multiplier ν* = {nu2}.',
                 f'画出最优损失 V(b) = (4 − b)²/4：在 b = 2 处，V(2) = {loss2}，乘子 ν* = {nu2}。'), s1)

    # Step 2: Draw tangent slope V'(2) = -nu* = -1
    sc.change(bi("The tangent at b = 2 has slope V'(2) = −ν* = −1, predicting a drop of 1 (to 0) at b = 3.",
                 "b = 2 处的切线斜率为 V'(2) = −ν* = −1，按线性外推会在 b = 3 处降到 0。"), {
        'p2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'vtan': {'o': 1, 'stroke': YELLOW}, 'p3ln': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Actual V(3) = 1/4 -> drop of 3/4, not 1
    sc.change(bi(f'Actually V(3) = {loss3} (a drop of 3/4, not 1) because V(b) curves upward as b increases.',
                 f'实际 V(3) = {loss3}（只降了 3/4 而非 1），因为 V(b) 随 b 增大向上弯曲。'), {
        'vtan': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'p3ex': {'o': 1}, 'gap': {'o': 1}, 'lgap': {'o': 1},
        'r3': {'o': 1}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi("So V'(b) = −ν* gives the local rate of change at b = 2, not the exact drop for a unit step.",
                 "因此 V'(b) = −ν* 给出的是 b = 2 处的局部变化率，而不是跨一整步的精确降幅。"), {
        'p3ex': {'fill': TEAL}, 'gap': {'stroke': TEAL}, 'lgap': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('gradient-meets-line', scene_gradient_meets_line),
                 ('multiplier-sensitivity', scene_multiplier_sensitivity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
