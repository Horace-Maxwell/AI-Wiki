import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neural-odes')
theta_val = 2.0
h0 = 0.4
ref = ns['exact'](theta_val, h0)
h_exact_end = float(ref[0])

# Exact smooth curve across t in [0, 1]
ts_dense = np.linspace(0.0, 1.0, 33)
hs_exact = [float(np.arcsinh(np.exp(theta_val * t) * np.sinh(h0))) for t in ts_dense]

# 4-step forward Euler path (matches solve(2., 4, method='euler'))
n_coarse = 4
ts_4 = [i / n_coarse for i in range(n_coarse + 1)]
hs_euler = [h0]
for _ in range(n_coarse):
    hs_euler.append(hs_euler[-1] + (1.0 / n_coarse) * theta_val * float(np.tanh(hs_euler[-1])))
assert abs(hs_euler[-1] - float(ns['solve'](theta_val, n_coarse, h0, 'euler')[0])) < 1e-12
h_euler_end = hs_euler[-1]

# 4-step reverse Euler path starting from h_euler_end (matches reverse_euler(2., 4, terminal))
hs_rev = [h_euler_end]
for _ in range(n_coarse):
    hs_rev.append(hs_rev[-1] - (1.0 / n_coarse) * theta_val * float(np.tanh(hs_rev[-1])))
hs_rev_t = list(reversed(hs_rev))   # ordered at t = 0, 0.25, 0.5, 0.75, 1.0
h_rev_start = hs_rev_t[0]
assert abs(h_rev_start - float(ns['reverse_euler'](theta_val, n_coarse, h_euler_end))) < 1e-12

# 4-step RK4 path (matches solve(2., 4, method='rk4'))
hs_rk4 = [h0]
dt4 = 1.0 / n_coarse
for _ in range(n_coarse):
    cur = hs_rk4[-1]
    k1 = theta_val * float(np.tanh(cur))
    k2 = theta_val * float(np.tanh(cur + 0.5 * dt4 * k1))
    k3 = theta_val * float(np.tanh(cur + 0.5 * dt4 * k2))
    k4 = theta_val * float(np.tanh(cur + dt4 * k3))
    hs_rk4.append(cur + dt4 * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0)
assert abs(hs_rk4[-1] - float(ns['solve'](theta_val, n_coarse, h0, 'rk4')[0])) < 1e-12
rk4_err = float(np.max(np.abs(ns['solve'](theta_val, n_coarse, h0, 'rk4') - ref)))

OUT = R / 'public' / 'anim' / 'neural-odes'
dims = {}


def scene_solver_steps_and_reverse():
    sc = Scene(bi('Why the solver rule changes the answer',
                  '为什么求解器会改变连续模型结果'), h=256)

    ax = Axes(sc, 'ax', x=52, y=24, w=324, h=182,
              xlim=(0.0, 1.05), ylim=(0.0, 2.05),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[0.0, 0.5, 1.0, 1.5, 2.0],
              xlabel=bi('time', '时间'), shown=False)

    # Curves and step polylines
    sc.polyline('c-exact', ax.pts(ts_dense.tolist(), hs_exact), color=TEAL, sw=2.4, o=0)
    sc.polyline('c-euler', ax.pts(ts_4, hs_euler), color=BLUE, sw=2.1, o=0)
    sc.polyline('c-rev', ax.pts(ts_4, hs_rev_t), color=RED, sw=2.0, dash='5 3', o=0)

    for i, t_v in enumerate(ts_4):
        sc.circle(f'eu-pt-{i}', ax.X(t_v), ax.Y(hs_euler[i]), 3.5, fill=BLUE, o=0)
        sc.circle(f'rv-pt-{i}', ax.X(t_v), ax.Y(hs_rev_t[i]), 3.5, fill=RED, o=0)
        sc.circle(f'rk-pt-{i}', ax.X(t_v), ax.Y(hs_rk4[i]), 4.2, fill=TEAL, o=0)

    # Labels placed in completely curve-free regions (upper-left and lower-right)
    sc.text('y-hdr', 58, 22, bi('state', '状态'), size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-rk', 68, 56, bi(f'4-stage solver: {hs_rk4[-1]:.2f} ✓', f'高阶四步求解：{hs_rk4[-1]:.2f} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-eu', 214, 152, bi(f'4 straight steps: {h_euler_end:.2f}', f'直走四步：{h_euler_end:.2f}'),
            size=13, color=BLUE, anchor='start', weight=600, o=0)
    sc.text('lbl-rv', 214, 176, bi(f'step back: {h_rev_start:.2f} × (not {h0:.2f})',
                                   f'反向四步：{h_rev_start:.2f} ×（非 {h0:.2f}）'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Smooth exact trajectory from 0.40 to 1.83
    s1 = ax.show(1)
    s1.update({
        'y-hdr': {'o': 1},
        'c-exact': {'o': 1, 'stroke': YELLOW},
        'rk-pt-0': {'o': 1, 'fill': YELLOW},
        'rk-pt-4': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Starting at {h0:.2f}, the true smooth rate-of-change curve climbs to {h_exact_end:.2f} by time 1.',
                 f'从初值 {h0:.2f} 出发，真实平滑变化曲线在时间 1 爬升到 {h_exact_end:.2f}。'), s1)

    # Step 2: 4 coarse forward Euler steps lag below and land at 1.62
    s2 = {
        'c-exact': {'stroke': GREY},
        'rk-pt-0': {'o': 0}, 'rk-pt-4': {'o': 0},
        'c-euler': {'o': 1, 'stroke': YELLOW},
        'lbl-eu': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_coarse + 1):
        s2[f'eu-pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Four coarse straight-line steps use the slope at each step start, lagging below to {h_euler_end:.2f}.',
                 f'用每段起点斜率向前直走 {n_coarse} 步会偏低，终点只到 {h_euler_end:.2f}。'), s2)

    # Step 3: 4 reverse Euler steps from 1.62 miss 0.40 and land at 0.23
    s3 = {
        'c-euler': {'stroke': BLUE},
        'lbl-eu': {'fill': BLUE},
        'c-rev': {'o': 1, 'stroke': YELLOW},
        'lbl-rv': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_coarse + 1):
        s3[f'eu-pt-{i}'] = {'fill': BLUE}
        s3[f'rv-pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Stepping backward {n_coarse} times from {h_euler_end:.2f} uses steeper later slopes and lands at {h_rev_start:.2f}, missing {h0:.2f}.',
                 f'从 {h_euler_end:.2f} 反向退回 {n_coarse} 步会用到更陡斜率，落到 {h_rev_start:.2f} 而非原初值 {h0:.2f}。'), s3)

    # Step 4: 4-step RK4 samples mid-step slopes and hits 1.83 on the true curve
    s4 = {
        'c-rev': {'stroke': RED},
        'lbl-rv': {'fill': RED},
        'c-exact': {'stroke': TEAL},
        'lbl-rk': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_coarse + 1):
        s4[f'rv-pt-{i}'] = {'fill': RED}
        s4[f'rk-pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A higher-order {n_coarse}-step solver samples mid-step slopes and lands on {hs_rk4[-1]:.2f}, matching the curve.',
                 f'高阶求解器在步内多点采样斜率，仅用 {n_coarse} 步就落在 {hs_rk4[-1]:.2f}，紧贴真实曲线。'), s4)

    # Step 5: Final takeaway frame
    s5 = {'lbl-rk': {'fill': TEAL}}
    for i in range(n_coarse + 1):
        s5[f'rk-pt-{i}'] = {'fill': TEAL}
    sc.change(bi('Calling depth continuous does not hide the solver: step rules shape forward accuracy, and reverse steps do not undo forward ones.',
                 '连续深度绕不开数值求解器：步进规则决定前向精度，简单反向步进也无法精确还原起点。'), s5)

    return sc


dims['solver-steps-and-reverse'] = scene_solver_steps_and_reverse().write(OUT, 'solver-steps-and-reverse')
print(json.dumps(dims))
