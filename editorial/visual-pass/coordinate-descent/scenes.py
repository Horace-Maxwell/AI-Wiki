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
               'p0': {'o': 1}, 'l0': {'o': 1}})
    sc.change(bi('Start at (0, 0) on F(x, y) = x² + xy + y² − x; the unique minimizer is (2/3, −1/3).',
                 '从 (0, 0) 出发最小化 F(x, y) = x² + xy + y² − x，唯一最小点在 (2/3, −1/3)。'), s1)

    # Step 2: Update x first -> (1/2, 0) (note simultaneous stops here)
    sc.change(bi('Minimize x with y = 0 fixed: x moves to 1/2. A simultaneous update using old x = 0 stops at (1/2, 0).',
                 '固定 y = 0 最小化 x，得到 x = 1/2。若同时更新仍读旧 x = 0，整轮就停在 (1/2, 0)。'), {
        'p0': {'fill': BLUE}, 'l0': {'fill': GREY},
        'a-x1': {'o': 1}, 'p-sim': {'o': 1}, 'l-sim': {'o': 1},
    })

    # Step 3: Cyclic y-step reads new x = 1/2 -> (1/2, -1/4)
    sc.change(bi('Cyclic Gauss–Seidel reads the new x = 1/2 immediately, dropping y to −1/4 to finish sweep 1.',
                 '循环更新立刻使用新 x = 1/2，把 y 调到 −1/4，完成第 1 轮扫描。'), {
        'a-x1': {'stroke': BLUE}, 'p-sim': {'fill': GREY}, 'l-sim': {'fill': GREY},
        'a-y1': {'o': 1}, 'p1': {'o': 1}, 'l1': {'o': 1},
    })

    # Step 4: Sweeps 2 and 3 stair-step toward (2/3, -1/3)
    sc.change(bi(f'Sweeps 2 and 3 stair-step to ({rows[2][0]}, {rows[2][1]}) and ({rows[3][0]}, {rows[3][1]}), moving closer to (2/3, −1/3).',
                 f'第 2、3 轮继续阶梯式推进到 ({rows[2][0]}, {rows[2][1]}) 与 ({rows[3][0]}, {rows[3][1]})，逐步逼近 (2/3, −1/3)。'), {
        'a-y1': {'stroke': BLUE}, 'p1': {'fill': BLUE}, 'l1': {'fill': BLUE},
        'stair23': {'o': 1}, 'p2': {'o': 1, 'fill': YELLOW}, 'p3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway bar (gap shrinks 16x per sweep)
    sc.change(bi(f'On this quadratic, each full cyclic sweep shrinks the objective gap by 16×: {gap1} → {gap2} → {gap3}.',
                 f'在这个二次式上，每完成一轮循环扫描，目标间隙就缩小为原来的 1/16：{gap1} → {gap2} → {gap3}。'), {
        'stair23': {'stroke': TEAL}, 'p2': {'fill': BLUE}, 'p3': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_nonsmooth_stuck_origin():
    sc = Scene(bi('Axis-optimal at (0,0), yet diagonal drops', '沿坐标轴都在原点最小，沿对角线却能下降'), h=308)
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
    sc.text('l-axis', ax.X(-0.56), ax.Y(0.34), bi('Axis H(s,0)', '单轴 H(s,0)'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Check point s = -1/4
    sc.circle('pa', ax.X(-float(t_val)), ax.Y(float(h_axis)), 4.6, fill=YELLOW, o=0)
    sc.text('la', ax.X(-0.56), ax.Y(0.23), f'H(−1/4,0)={h_axis}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.circle('pd', ax.X(-float(t_val)), ax.Y(float(h_diag)), 5.0, fill=YELLOW, o=0)
    sc.text('ld', ax.X(-0.56), ax.Y(-0.33), f'H(−1/4,−1/4)={h_diag}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-diag', ax.X(0.08), ax.Y(-0.06), bi('Diag H(s,s)', '对角 H(s,s)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('Nonsmooth max(x,y) couples axes—stuck at (0,0)',
               '非光滑 max(x,y) 耦合两轴，单轴搜索卡在 (0,0)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Axis slice H(s, 0) has unique minimum at s = 0
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'c-axis': {'o': 1, 'stroke': YELLOW},
               'l-axis': {'o': 1, 'fill': YELLOW}, 'p0': {'o': 1}})
    sc.change(bi('For H(x, y) = max(x, y) + (x² + y²)/2, moving along either axis alone gives max(s, 0) + s²/2 ≥ 0.',
                 '对 H(x, y) = max(x, y) + (x² + y²)/2，单独沿任一坐标轴移动都得到 max(s, 0) + s²/2 ≥ 0。'), s1)

    # Step 2: Check s = -1/4 on axis -> +1/32 > 0
    sc.change(bi(f'Even stepping left to (−1/4, 0) or (0, −1/4) raises H to +{h_axis}, so coordinate descent stays stuck at (0, 0).',
                 f'即便退到 (−1/4, 0) 或 (0, −1/4)，目标值也升到 +{h_axis}，坐标下降因此卡死在 (0, 0)。'), {
        'c-axis': {'stroke': BLUE}, 'l-axis': {'fill': BLUE},
        'pa': {'o': 1}, 'la': {'o': 1},
    })

    # Step 3: Joint diagonal move H(s, s) = s + s^2 drops to -3/16 at s = -1/4
    sc.change(bi(f'Move both coordinates together along (s, s): H(−1/4, −1/4) = {h_diag} < 0, proving (0, 0) is not a minimum.',
                 f'同时沿对角线 (s, s) 移动：H(−1/4, −1/4) = {h_diag} < 0，说明 (0, 0) 根本不是联合最小点。'), {
        'pa': {'fill': BLUE}, 'la': {'fill': GREY},
        'c-diag': {'o': 1, 'stroke': YELLOW}, 'l-diag': {'o': 1, 'fill': YELLOW},
        'pd': {'o': 1}, 'ld': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Convexity alone is not enough: with a coupled nonsmooth term, coordinate-wise optimality no longer implies a joint minimum.',
                 '仅有凸性还不够：遇到耦合的非光滑项时，逐坐标最优不再推出联合最小点。'), {
        'c-diag': {'stroke': TEAL}, 'l-diag': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('cyclic-vs-simultaneous', scene_cyclic_vs_simultaneous),
                 ('nonsmooth-stuck-origin', scene_nonsmooth_stuck_origin)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
