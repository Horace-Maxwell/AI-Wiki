import json, math, sys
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
    sc = Scene(bi('Closest point on a line: slopes cancel out',
                  '求直线上的最近点：目标斜率与法向平衡'), h=308)

    ax = Axes(sc, 'ax', x=46, y=48, w=176, h=148,
              xlim=(-0.4, 3.6), ylim=(-1.1, 2.3),
              xticks=[0, 1, 2, 3], yticks=[-1, 0, 1, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    sc.line('ax-x0', ax.X(-0.4), ax.Y(0), ax.X(3.6), ax.Y(0), color=DIM, sw=1.0, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-1.1), ax.X(0), ax.Y(2.3), color=DIM, sw=1.0, o=0)

    # Allowed line x1 + x2 = 2
    sc.line('cline', ax.X(-0.2), ax.Y(2.2), ax.X(3.0), ax.Y(-1.0), color=TEAL, sw=2.2, o=0)
    sc.text('lcl', ax.X(0.18), ax.Y(2.05), 'x₁+x₂=2', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Target a = (3, 1) and circle of radius sqrt(2) tangent at (2, 0)
    ax3, ay1 = ax.X(3), ax.Y(1)
    r = math.sqrt(2)
    ring_pts = [(ax.X(3 + r * math.cos(math.pi * (0.65 + 0.9 * k / 32))),
                 ax.Y(1 + r * math.sin(math.pi * (0.65 + 0.9 * k / 32)))) for k in range(33)]
    sc.polyline('ring', ring_pts, color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.circle('pa', ax3, ay1, 4.2, fill=BLUE, o=0)
    sc.text('la', ax3 - 6, ay1 - 12, 'a=(3,1)', size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Optimal point x* = (2, 0)
    px, py = ax.X(float(x2[0])), ax.Y(float(x2[1]))
    sc.circle('pxs', px, py, 4.6, fill=TEAL, o=0)
    sc.text('lxs', ax.X(2.65), ax.Y(0.22), 'x*', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Gradients at x* = (2, 0): ∇f = (-1, -1) and ν*∇c = (1, 1)
    sc.arrow('vgf', px, py, ax.X(1), ax.Y(-1), color=BLUE, sw=2.6, o=0)
    sc.text('lgf', ax.X(1.42), ax.Y(-0.95), '∇f', size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.arrow('vgc', px, py, ax.X(3), ax.Y(1), color=PURPLE, sw=2.6, o=0)
    sc.text('lgc', ax.X(2.42), ax.Y(0.85), 'ν*∇c', size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Right readout card
    sc.rect('card', 236, 52, 150, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('At x* = (2, 0)', '在 x* = (2, 0)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 102, bi('slope: (−1, −1)', '误差斜率: (−1, −1)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 128, bi(f'push: {nu2}·(1, 1)', f'法向推力: {nu2}·(1, 1)'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 311, 156, bi('forces cancel to 0', '两股方向正好抵消'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 182, bi(f'slide t → {loss2} + t²', f'沿线滑 t → {loss2} + t²'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Sliding along the line adds +t²: unique best point',
               '沿允许直线滑动 t 只会多出 +t²：这是唯一最优点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Target a=(3,1) and allowed line x1+x2=2
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'cline': {'o': 1}, 'lcl': {'o': 1},
               'pa': {'o': 1, 'fill': YELLOW}, 'la': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('In this made-up adjustment problem, original scores a = (3, 1) miss the required sum rule x₁ + x₂ = 2.',
                 '在这个虚构分数校准例子里，原始分数 a = (3, 1) 不满足总和必须等于 2 的直线约束。'), s1)

    # Step 2: Loss circle touches line at x* = (2, 0)
    sc.change(bi(f'Expanding circles around a first touch the line at x* = ({x2[0]}, {x2[1]}), where the circle runs tangent to the line.',
                 f'以 a 为圆心向外扩大的等误差圆，最先在 x* = ({x2[0]}, {x2[1]}) 处与允许直线相切。'), {
        'pa': {'fill': BLUE}, 'la': {'fill': BLUE},
        'ring': {'o': 1, 'stroke': YELLOW},
        'pxs': {'o': 1, 'fill': YELLOW}, 'lxs': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Gradient balance
    sc.change(bi(f'At x*, the error slope (−1, −1) points straight across the line, balanced by multiplier ν* = {nu2} along the line’s perpendicular.',
                 f'在 x* 处，误差斜率 (−1, −1) 垂直穿过直线，与乘子 ν* = {nu2} 放大的直线法向正好抵消。'), {
        'ring': {'stroke': BLUE}, 'pxs': {'fill': TEAL}, 'lxs': {'fill': TEAL}, 'ch': {'fill': GREY},
        'vgf': {'o': 1, 'stroke': YELLOW}, 'lgf': {'o': 1, 'fill': YELLOW},
        'vgc': {'o': 1, 'stroke': YELLOW}, 'lgc': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Global minimum check
    sc.change(bi(f'In this small example, sliding (t, −t) along the line raises cost to {loss2} + t²; for other curves, balanced slopes may mark a peak or saddle.',
                 f'在这个小例子里，沿线滑动只会让代价变成 {loss2} + t²；但对一般曲线，斜率抵消点也可能是山峰或鞍点。'), {
        'vgf': {'stroke': BLUE}, 'lgf': {'fill': BLUE},
        'vgc': {'stroke': PURPLE}, 'lgc': {'fill': PURPLE},
        'r1': {'fill': BLUE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': TEAL},
        'r4': {'o': 1}, 'card': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_multiplier_sensitivity():
    sc = Scene(bi('A multiplier gives local slope, not full drop',
                  '乘子只给出瞬时斜率，不等于跨一大步的降幅'), h=308)

    ax = Axes(sc, 'ax', x=52, y=48, w=196, h=144,
              xlim=(1.4, 4.2), ylim=(-0.2, 1.8),
              xticks=[2, 3, 4], yticks=[0, 0.5, 1.0, 1.5],
              xlabel=bi('required sum b', '要求总和 b'), ylabel=bi('min cost V', '最小代价 V'), shown=False)

    sc.line('ax-x0', ax.X(1.4), ax.Y(0), ax.X(4.2), ax.Y(0), color=DIM, sw=1.0, o=0)

    bs = [1.5 + i * 2.6 / 52 for i in range(53)]
    sc.polyline('vcurve', ax.pts(bs, [(4 - b) ** 2 / 4 for b in bs]), color=BLUE, sw=2.5, o=0)

    # Tangent at b = 2: V(b) ~= 1 - 1*(b - 2)
    sc.line('vtan', ax.X(1.6), ax.Y(1.4), ax.X(3.15), ax.Y(-0.15),
            color=TEAL, sw=2.0, dash='5 3', o=0)

    sc.circle('p2', ax.X(2), ax.Y(float(loss2)), 4.5, fill=BLUE, o=0)
    sc.circle('p3ex', ax.X(3), ax.Y(float(loss3)), 4.5, fill=PURPLE, o=0)
    sc.circle('p3ln', ax.X(3), ax.Y(0.0), 4.0, fill=TEAL, o=0)
    sc.line('gap', ax.X(3), ax.Y(0.0), ax.X(3), ax.Y(float(loss3)), color=PURPLE, sw=2.6, o=0)
    sc.text('lgap', ax.X(3.12), ax.Y(0.46), '+1/4', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Right readout card
    sc.rect('card', 260, 48, 128, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 324, 70, 'V = (4 − b)²/4', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 324, 98, f'b=2: V={loss2}, ν*={nu2}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 324, 124, bi('slope at 2: −1', '2 处斜率: −1'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 324, 152, f'b=3: V={loss3}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 324, 176, bi('drop 3/4 ≠ 1', '实降 3/4 ≠ 1'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('−ν* is the instant rate of change, not a 1-unit drop',
               '−ν* 只是当前点的瞬时变化率，不等于跨一整步的降幅'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot V(b) and mark b = 2
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'vcurve': {'o': 1},
               'p2': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In our made-up sum problem, changing required total b traces a curved minimum-cost bowl V(b): at b = 2, cost is {loss2} and multiplier ν* = {nu2}.',
                 f'在这个总和约束虚构算例里，改变要求总和 b 会画出一条弯曲的最小代价曲线：b = 2 时 V = {loss2}，乘子 ν* = {nu2}。'), s1)

    # Step 2: Draw tangent slope = -nu* = -1
    sc.change(bi('At b = 2, the tangent line has slope −ν* = −1; extending that straight line to b = 3 would predict cost 0.',
                 '在 b = 2 处，切线斜率恰为 −ν* = −1；若按这条直线外推到 b = 3，会预测代价降到 0。'), {
        'p2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'vtan': {'o': 1, 'stroke': YELLOW}, 'p3ln': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Actual V(3) = 1/4 -> drop of 3/4, not 1
    sc.change(bi(f'In fact, at b = 3 the true minimum cost is {loss3}—a drop of 3/4 rather than 1, because the cost curve bends upward.',
                 f'实际上 b = 3 时的真实最小代价是 {loss3}（只降了 3/4 而非 1），因为代价曲线在向上弯曲。'), {
        'vtan': {'stroke': TEAL}, 'p3ln': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'p3ex': {'o': 1, 'fill': YELLOW}, 'gap': {'o': 1, 'stroke': YELLOW}, 'lgap': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, −ν* measures how fast the best cost starts changing for a tiny nudge in b, not the change over a whole unit.',
                 '在这个小例子里，−ν* 衡量的是微调约束阈值时的瞬时变化率，而不是变动一整单位后的精确差值。'), {
        'p3ex': {'fill': PURPLE}, 'gap': {'stroke': PURPLE}, 'lgap': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('gradient-meets-line', scene_gradient_meets_line),
                 ('multiplier-sensitivity', scene_multiplier_sensitivity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
