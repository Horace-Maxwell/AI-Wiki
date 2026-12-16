import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('model-predictive-control')
A, B, K = ns['A'], ns['B'], ns['K']
N, dt = ns['N'], ns['dt']
mpc_input = ns['mpc_input']
simulate = ns['simulate']
Phi, Gam, F, Vrow, Cmat, Minv, rho, sigma = (
    ns['Phi'], ns['Gam'], ns['F'], ns['Vrow'], ns['Cmat'], ns['Minv'], ns['rho'], ns['sigma']
)

st_lqr = simulate('lqr')
st_clp = simulate('clipped')
st_mpc = simulate('mpc')


def trace_policy(policy, steps=80):
    x = np.array([4.0, 0.0])
    xs = [x.copy()]
    warm = (np.zeros(N), np.zeros(2 * N), np.zeros(2 * N))
    for _ in range(steps):
        if policy == 'mpc':
            u, warm = mpc_input(x, warm)
        else:
            u = float((K @ x)[0])
            if policy == 'clipped':
                u = float(np.clip(u, -1.0, 1.0))
        x = A @ x + B[:, 0] * u
        xs.append(x.copy())
    return np.array(xs)


# First-step 30-step (3 s) MPC forecast from x0 = [4, 0]
x0 = np.array([4.0, 0.0])
q0 = F @ x0
lo0 = np.concatenate([-np.ones(N), -np.ones(N) - Phi[1::2] @ x0])
hi0 = np.concatenate([np.ones(N), np.ones(N) - Phi[1::2] @ x0])
u_plan, z0, y0 = np.zeros(N), np.zeros(2 * N), np.zeros(2 * N)
for _ in range(300):
    u_plan = Minv @ (sigma * u_plan - q0 + Cmat.T @ (rho * z0 - y0))
    Cu = Cmat @ u_plan
    z0 = np.clip(Cu + y0 / rho, lo0, hi0)
    y0 = y0 + rho * (Cu - z0)
x_pred = np.vstack([x0, (Phi @ x0 + Gam @ u_plan).reshape(N, 2)])
ts_pred = np.arange(N + 1) * dt

xs_lqr = trace_policy('lqr')
xs_clp = trace_policy('clipped')
xs_mpc = trace_policy('mpc')
ts = np.arange(81) * dt

umax_lqr, vmax_lqr = float(st_lqr['umax']), float(st_lqr['vmax'])
vmax_clp, xmin_clp, set_clp = float(st_clp['vmax']), abs(float(st_clp['xmin'])), float(st_clp['settle'])
vmax_mpc, xmin_mpc, set_mpc = float(st_mpc['vmax']), abs(float(st_mpc['xmin'])), float(st_mpc['settle'])
hor_s = N * dt

OUT = R / 'public' / 'anim' / 'model-predictive-control'
dims = {}


def scene_mpc_speed_limit_vs_clipped_lqr():
    sc = Scene(bi('Look ahead so limits do not catch you late',
                  '提前往前规划，才不会在限速前刹不住车'), h=320)

    # Top panel: position x(t) from 4 to 0 over [0, 8 s]
    ax_x = Axes(sc, 'ax', x=52, y=28, w=316, h=74,
                xlim=(0, 8), ylim=(-0.7, 4.3),
                xticks=[0, 2, 4, 6, 8], yticks=[0, 2, 4],
                ylabel=bi('pos x', '位置 x'), shown=False)

    # Bottom panel: velocity v(t) over [0, 8 s] with safety floor v = -1
    ax_v = Axes(sc, 'av', x=52, y=148, w=316, h=74,
                xlim=(0, 8), ylim=(-3.3, 0.6),
                xticks=[0, 2, 4, 6, 8], yticks=[-3, -2, -1, 0],
                xlabel=bi('time (s)', '时间 (s)'),
                ylabel=bi('vel v', '速度 v'), shown=False)

    sc.line('zx', ax_x.X(0), ax_x.Y(0), ax_x.X(8), ax_x.Y(0), stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.line('vlim', ax_v.X(0), ax_v.Y(-1), ax_v.X(8), ax_v.Y(-1), stroke=GREY, width=1.5, dash='4 3', o=0)
    sc.text('l-lim', ax_v.X(7.9), ax_v.Y(-1.82),
            bi('speed limit −1', '安全限速 −1'), size=13, color=GREY, anchor='end', o=0)

    # Trajectories (subsampled cleanly every 2 steps)
    idx = np.arange(0, 81, 2)
    sc.polyline('px-lqr', ax_x.pts(ts[idx], xs_lqr[idx, 0]), stroke=BLUE, width=2.2, dash='3 3', o=0)
    sc.polyline('pv-lqr', ax_v.pts(ts[idx], xs_lqr[idx, 1]), stroke=BLUE, width=2.2, dash='3 3', o=0)

    sc.polyline('px-clp', ax_x.pts(ts[idx], xs_clp[idx, 0]), stroke=RED, width=2.3, o=0)
    sc.polyline('pv-clp', ax_v.pts(ts[idx], xs_clp[idx, 1]), stroke=RED, width=2.3, o=0)

    # 3-second MPC forecast from t = 0
    sc.polyline('px-pre', ax_x.pts(ts_pred, x_pred[:, 0]), stroke=PURPLE, width=2.6, dash='4 2', o=0)
    sc.polyline('pv-pre', ax_v.pts(ts_pred, x_pred[:, 1]), stroke=PURPLE, width=2.6, dash='4 2', o=0)
    sc.circle('p-step1', ax_x.X(dt), ax_x.Y(float(x_pred[1, 0])), 4.6, fill=YELLOW, o=0)

    # Full closed-loop MPC trajectory
    sc.polyline('px-mpc', ax_x.pts(ts[idx], xs_mpc[idx, 0]), stroke=TEAL, width=2.6, o=0)
    sc.polyline('pv-mpc', ax_v.pts(ts[idx], xs_mpc[idx, 1]), stroke=TEAL, width=2.6, o=0)

    # Labels in open areas
    sc.text('l-clp', ax_v.X(7.9), ax_v.Y(-2.82),
            bi(f'clipped LQR: |v|={vmax_clp:.3f} ✗', f'截断LQR：速度 {vmax_clp:.3f} ✗'),
            size=13, color=RED, anchor='end', weight=700, o=0)
    sc.text('l-mpc', ax_x.X(4.3), ax_x.Y(2.6),
            bi(f'MPC: |v|≤{vmax_mpc:.0f}, {set_mpc:.1f} s ✓', f'MPC：守住限速 {vmax_mpc:.0f}，{set_mpc:.1f} s ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 272, 376, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 294,
            bi('Plan N steps with limits, apply move 1, then re-plan',
               '带着约束向前规划 N 步，只执行第一步，下一步再重算'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plain LQR ignores both force limit 1 (asks 11.05) and speed limit 1 (hits 3.116)
    s1 = {**ax_x.show(1), **ax_v.show(1)}
    s1.update({
        'zx': {'o': 1}, 'vlim': {'o': 1}, 'l-lim': {'o': 1},
        'px-lqr': {'o': 1, 'stroke': YELLOW},
        'pv-lqr': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'In this test, a cart must go from 4 to 0. A simple controller (LQR) ignores limits: it asks for push {umax_lqr:.2f} and reaches speed {vmax_lqr:.3f}.',
                 f'这个测试里，小车要从 4 开到 0。简单控制器（LQR）不管限制：推力要到 {umax_lqr:.2f}，速度达 {vmax_lqr:.3f}。'), s1)

    # Step 2: Clipping LQR to |u| <= 1 still breaks |v| <= 1 (2.051) and overshoots (-0.534)
    sc.change(bi(f'Cut its push down to 1 and it still breaks the speed limit of 1: speed reaches {vmax_clp:.3f}, and the cart overshoots past 0.',
                 f'把推力硬截到 1，仍会超过限速 1：速度达 {vmax_clp:.3f}，小车还冲过了 0。'), {
        'px-lqr': {'stroke': BLUE, 'o': 0.35}, 'pv-lqr': {'stroke': BLUE, 'o': 0.35},
        'px-clp': {'o': 1, 'stroke': YELLOW}, 'pv-clp': {'o': 1, 'stroke': YELLOW},
        'l-clp': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: MPC predicts 3.0 s (30 steps) ahead obeying both limits, applies only step 1
    sc.change(bi(f'Another controller (MPC) predicts {hor_s:.0f} s ahead with both limits in mind, then carries out only the first move of its plan.',
                 f'另一种控制器（MPC）带着两个限制向前预测 {hor_s:.0f} 秒，然后只执行计划里的第一步。'), {
        'px-clp': {'stroke': RED}, 'pv-clp': {'stroke': RED}, 'l-clp': {'fill': RED},
        'px-pre': {'o': 1, 'stroke': YELLOW}, 'pv-pre': {'o': 1, 'stroke': YELLOW},
        'p-step1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Re-planning at every step keeps |v| <= 1.000 and settles in 4.9 s (vs 6.0 s)
    sc.change(bi(f'It re-plans at every step, stays within speed {vmax_mpc:.0f}, brakes early and settles in {set_mpc:.1f} s, against {set_clp:.1f} s for the cut-down one.',
                 f'它每一步都重新规划，速度不超过 {vmax_mpc:.0f}，提前刹车，{set_mpc:.1f} 秒停稳；被截断的那个要 {set_clp:.1f} 秒。'), {
        'px-pre': {'o': 0}, 'pv-pre': {'o': 0}, 'p-step1': {'o': 0},
        'px-mpc': {'o': 1, 'stroke': YELLOW}, 'pv-mpc': {'o': 1, 'stroke': YELLOW},
        'l-mpc': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this test, planning ahead with the limits, doing one move, then planning again kept both limits.',
                 '在这个测试里，带着限制往前规划、走一步、再规划，两个限制都守住了。'), {
        'px-mpc': {'stroke': TEAL}, 'pv-mpc': {'stroke': TEAL}, 'l-mpc': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['mpc-speed-limit-vs-clipped-lqr'] = scene_mpc_speed_limit_vs_clipped_lqr().write(
    OUT, 'mpc-speed-limit-vs-clipped-lqr'
)
print(json.dumps(dims))
