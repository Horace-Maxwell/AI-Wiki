import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('coordinate-descent')
F = ns['F']
cyclic = ns['cyclic']
objective = ns['objective']
nonsmooth = ns['nonsmooth']

rows = cyclic(3)
# rows[k] = (x, y, val):
# 0: (0, 0, 0), 1: (1/2, -1/4, -5/16), 2: (5/8, -5/16, -85/256), 3: (21/32, -21/64, -1365/4096)
x_opt, y_opt = F(2, 3), F(-1, 3)
f_opt = F(-1, 3)
gap1 = rows[1][2] - f_opt   # 1/48
gap2 = rows[2][2] - f_opt   # 1/768
gap3 = rows[3][2] - f_opt   # 1/12288

# Nonsmooth counterexample at t = 1/4
t_val = F(1, 4)
h_axis = nonsmooth(-t_val, 0)        # 1/32
h_diag = nonsmooth(-t_val, -t_val)   # -3/16

OUT = R / 'public' / 'anim' / 'coordinate-descent'
dims = {}


def scene_cyclic_vs_simultaneous():
    sc = Scene(bi('Cyclic update reads new x immediately', '循环更新立刻读取新的 x'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=152,
              xlim=(-0.12, 0.88), ylim=(-0.48, 0.22),
              xticks=[0, 0.25, 0.5, 0.75], yticks=[-0.4, -0.2, 0, 0.2],
              xlabel='x', ylabel='y', shown=False)

    sc.line('ax-x0', ax.X(-0.12), ax.Y(0), ax.X(0.88), ax.Y(0), color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-0.48), ax.X(0), ax.Y(0.22), color=DIM, sw=1.1, o=0)

    # Optimal point (2/3, -1/3)
    sc.circle('p-opt', ax.X(float(x_opt)), ax.Y(float(y_opt)), 5.0, fill=TEAL, o=0)
    sc.text('l-opt', ax.X(float(x_opt)) + 6, ax.Y(float(y_opt)) + 16, '(2/3, −1/3)', size=13, color=TEAL, weight=700, anchor='middle', o=0)

    # Start (0, 0)
    sc.circle('p0', ax.X(0), ax.Y(0), 4.8, fill=YELLOW, o=0)
    sc.text('l0', ax.X(0) + 6, ax.Y(0) - 10, '(0, 0)', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Half-step x -> 1/2, y stays 0 (also equals simultaneous update!)
    x1, y1 = float(rows[1][0]), float(rows[1][1])
    sc.arrow('a-x1', ax.X(0), ax.Y(0), ax.X(x1), ax.Y(0), color=YELLOW, sw=2.6, o=0)
    sc.circle('p-sim', ax.X(x1), ax.Y(0), 4.8, fill=YELLOW, o=0)
    sc.text('l-sim', ax.X(x1), ax.Y(0) - 12, bi('(1/2, 0) simultaneous', '(1/2, 0) 同时更新'), size=13, color=YELLOW, weight=700, o=0)

    # Cyclic y-step using NEW x=1/2 -> (1/2, -1/4)
    sc.arrow('a-y1', ax.X(x1), ax.Y(0), ax.X(x1), ax.Y(y1), color=YELLOW, sw=2.6, o=0)
    sc.circle('p1', ax.X(x1), ax.Y(y1), 5.0, fill=YELLOW, o=0)
    sc.text('l1', ax.X(x1) - 8, ax.Y(y1) + 4, '(1/2, −1/4)', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Sweeps 2 and 3 staircase
    x2, y2 = float(rows[2][0]), float(rows[2][1])
    x3, y3 = float(rows[3][0]), float(rows[3][1])
    stair = [
        (ax.X(x1), ax.Y(y1)),
        (ax.X(x2), ax.Y(y1)), (ax.X(x2), ax.Y(y2)),
        (ax.X(x3), ax.Y(y2)), (ax.X(x3), ax.Y(y3)),
    ]
    sc.polyline('stair23', stair, color=YELLOW, sw=2.4, o=0)
    sc.circle('p2', ax.X(x2), ax.Y(y2), 4.0, fill=BLUE, o=0)
    sc.circle('p3', ax.X(x3), ax.Y(y3), 4.5, fill=YELLOW, o=0)

    # Bottom bar
    sc.rect('bar', 20, 252, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 252 + 17 + 5,
            bi(f'Sweep gaps: {gap1} → {gap2} → {gap3}',
               f'每轮间隙：{gap1} → {gap2} → {gap3}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start (0, 0) and minimizer (2/3, -1/3)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'p-opt': {'o': 1}, 'l-opt': {'o': 1},
               'p0': {'o': 1, 'fill': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Start at (0, 0) on coupled bowl F(x, y) = x² + xy + y² − x, whose true bottom sits at (2/3, −1/3).',
                 '从原点 (0, 0) 出发优化耦合二次函数 F(x, y) = x² + xy + y² − x，它的唯一最低点在 (2/3, −1/3)。'), s1)

    # Step 2: Update x first -> (1/2, 0) (note simultaneous stops here)
    sc.change(bi('Hold y at zero and tune x alone: x moves to 1/2. Updating both coordinates from the old values lands at (1/2, 0).',
                 '先固定 y 为零单独调优 x，x 移至 1/2。若两坐标同时按旧值更新，这一轮就会落在 (1/2, 0)。'), {
        'p0': {'fill': BLUE}, 'l0': {'fill': GREY},
        'a-x1': {'o': 1, 'stroke': YELLOW}, 'p-sim': {'o': 1, 'fill': YELLOW}, 'l-sim': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cyclic y-step reads new x = 1/2 -> (1/2, -1/4)
    sc.change(bi('Cycling on, y is tuned using the brand-new x = 1/2 right away and drops to −1/4, ending one sweep (a pass over x, then y).',
                 '接着调 y 时立刻用刚算出的新 x = 1/2，y 降到 −1/4，这样就走完一轮扫描（先 x 后 y 各一次）。'), {
        'a-x1': {'stroke': BLUE}, 'p-sim': {'fill': GREY}, 'l-sim': {'fill': GREY},
        'a-y1': {'o': 1, 'stroke': YELLOW}, 'p1': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Sweeps 2 and 3 stair-step toward (2/3, -1/3)
    sc.change(bi(f'Sweeps two and three stair-step one axis at a time to ({rows[2][0]}, −{abs(rows[2][1])}) and ({rows[3][0]}, −{abs(rows[3][1])}), closing in on the minimum.',
                 f'第二、三轮继续一次只走一个坐标轴，阶梯式推进到 ({rows[2][0]}, −{abs(rows[2][1])}) 与 ({rows[3][0]}, −{abs(rows[3][1])})，逼近最低点。'), {
        'a-y1': {'stroke': BLUE}, 'p1': {'fill': BLUE}, 'l1': {'fill': BLUE},
        'stair23': {'o': 1, 'stroke': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW}, 'p3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway bar (gap shrinks 16x per sweep)
    sc.change(bi(f'On this quadratic, each full sweep shrinks the remaining gap to the minimum by 16×: {gap1} → {gap2} → {gap3}.',
                 f'在这个二次函数上，每完成一轮循环扫描，距最低点的函数值差距就缩小为原来的十六分之一：{gap1} → {gap2} → {gap3}。'), {
        'stair23': {'stroke': TEAL}, 'p2': {'fill': BLUE}, 'p3': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_nonsmooth_stuck_origin():
    sc = Scene(bi('Best on each axis, yet diagonal drops', '沿单轴都在原点最小，沿对角线却能下降'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=312, h=148,
              xlim=(-0.6, 0.45), ylim=(-0.38, 0.45),
              xticks=[-0.5, -0.25, 0, 0.25], yticks=[-0.2, 0, 0.2, 0.4],
              xlabel='s', ylabel='H', shown=False)

    sc.line('ax-x0', ax.X(-0.6), ax.Y(0), ax.X(0.45), ax.Y(0), color=GREY, sw=1.1, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-0.38), ax.X(0), ax.Y(0.45), color=GREY, sw=1.1, o=0)

    # Slice along x-axis (or y-axis): H(s, 0) = max(s, 0) + s^2/2 >= 0
    ss = [-0.55 + i * 0.95 / 60 for i in range(61)]
    axis_vals = [max(s, 0.0) + 0.5 * s * s for s in ss]
    # Slice along diagonal (s, s): H(s, s) = s + s^2
    diag_vals = [s + s * s for s in ss]

    sc.polyline('c-axis', ax.pts(ss, axis_vals), color=BLUE, sw=2.6, o=0)
    sc.polyline('c-diag', ax.pts(ss, diag_vals), color=TEAL, sw=2.6, o=0)

    sc.circle('p0', ax.X(0), ax.Y(0), 5.0, fill=YELLOW, o=0)
    sc.text('l-axis', ax.X(-0.56), ax.Y(0.34), bi('Single axis H(s, 0)', '单轴切片 H(s, 0)'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Check point s = -1/4
    sc.circle('pa', ax.X(-float(t_val)), ax.Y(float(h_axis)), 4.6, fill=YELLOW, o=0)
    sc.text('la', ax.X(-0.56), ax.Y(0.23), f'H(−1/4, 0) = {h_axis}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.circle('pd', ax.X(-float(t_val)), ax.Y(float(h_diag)), 5.0, fill=YELLOW, o=0)
    sc.text('ld', ax.X(-0.56), ax.Y(-0.33), f'H(−1/4, −1/4) = −{abs(h_diag)}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-diag', ax.X(0.06), ax.Y(-0.06), bi('Diagonal H(s, s)', '对角切片 H(s, s)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('Sharp corner max(x, y) couples axes—stuck at (0, 0)',
               '非光滑尖角 max(x, y) 耦合两轴，单轴搜索卡在 (0, 0)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Axis slice H(s, 0) has unique minimum at s = 0
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'c-axis': {'o': 1, 'stroke': YELLOW},
               'l-axis': {'o': 1, 'fill': YELLOW}, 'p0': {'o': 1}})
    sc.change(bi('On H(x, y) = max(x, y) + (x² + y²)/2, moving along either single axis from the origin gives max(s, 0) + s²/2 ≥ 0.',
                 '对函数 H(x, y)，从原点单独沿任一坐标轴移动 s 都给出 max(s, 0) + s²/2 ≥ 0，原点看似最低。'), s1)

    # Step 2: Check s = -1/4 on axis -> +1/32 > 0
    sc.change(bi(f'Stepping to s = −1/4 along either axis alone raises H to +{h_axis}, so one-axis-at-a-time search stays stuck at (0, 0).',
                 f'无论沿哪条轴单独退到 s = −1/4，函数值都会升至 +{h_axis}，导致逐坐标搜索卡死在原点 (0, 0)。'), {
        'c-axis': {'stroke': BLUE}, 'l-axis': {'fill': BLUE},
        'pa': {'o': 1, 'fill': YELLOW}, 'la': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Joint diagonal move H(s, s) = s + s^2 drops to -3/16 at s = -1/4
    sc.change(bi(f'Yet moving both axes together along the diagonal to (−1/4, −1/4) drops H to −{abs(h_diag)} < 0, proving the origin is not a minimum.',
                 f'但若同时调整两个坐标沿对角线移到 (−1/4, −1/4)，函数值却降到 −{abs(h_diag)} < 0，说明原点并非真最低点。'), {
        'pa': {'fill': BLUE}, 'la': {'fill': GREY},
        'c-diag': {'o': 1, 'stroke': YELLOW}, 'l-diag': {'o': 1, 'fill': YELLOW},
        'pd': {'o': 1, 'fill': YELLOW}, 'ld': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Convexity alone does not guarantee coordinate descent succeeds when a sharp, non-separable corner like max(x, y) couples the axes.',
                 '仅有凸性并不足以保证坐标下降奏效：像 max(x, y) 这样把两轴绑在一起的尖角会让单轴最优失灵。'), {
        'c-diag': {'stroke': TEAL}, 'l-diag': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('cyclic-vs-simultaneous', scene_cyclic_vs_simultaneous),
                 ('nonsmooth-stuck-origin', scene_nonsmooth_stuck_origin)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
