import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('trajectory-optimization')
trapezoid = ns['trapezoid']
hermite_simpson = ns['hermite_simpson']

J_star = 12
t_fine = np.linspace(0.0, 1.0, 81)
x_star = 3 * t_fine ** 2 - 2 * t_fine ** 3
u_star = 6 - 12 * t_fine

t_4 = np.linspace(0.0, 1.0, 5)
ut_4, Jt_4 = trapezoid(4)                       # J = 15.0588
err_u4 = float(np.abs(ut_4 - (6 - 12 * t_4)).max())

t_16 = np.linspace(0.0, 1.0, 17)
ut_16, Jt_16 = trapezoid(16)                    # J = 12.1814

# Exact RK4 replay trajectory of N=4 and N=16 piecewise-linear trapezoidal controls
def replay_trace(tk, uk, steps=80):
    dt = 1.0 / steps
    s = np.array([0.0, 0.0])
    xs = [0.0]
    f = lambda t, st: np.array([st[1], float(np.interp(t, tk, uk))])
    for n in range(steps):
        t = n * dt
        k1 = f(t, s)
        k2 = f(t + dt / 2, s + dt / 2 * k1)
        k3 = f(t + dt / 2, s + dt / 2 * k2)
        k4 = f(t + dt, s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        xs.append(float(s[0]))
    return np.array(xs)


x_rep4 = replay_trace(t_4, ut_4, 80)
x_rep16 = replay_trace(t_16, ut_16, 80)
end_rep4 = float(x_rep4[-1])                    # 1.05882
end_rep16 = float(x_rep16[-1])                  # 1.00372

# Exact knot states x_k of trapezoid(4) by trapezoidal quadrature of its knot velocities
# Recompute z for N=4 to get exact collocated knot positions x_k
h4 = 0.25
v_k4 = [0.0]
for k in range(4):
    v_k4.append(v_k4[-1] + 0.5 * h4 * (float(ut_4[k]) + float(ut_4[k + 1])))
x_k4 = [0.0]
for k in range(4):
    x_k4.append(x_k4[-1] + 0.5 * h4 * (v_k4[k] + v_k4[k + 1]))

OUT = R / 'public' / 'anim' / 'trajectory-optimization'
dims = {}


def scene_block_move_collocation_and_drift():
    sc = Scene(bi('Why more points make a motion plan truer',
                  '为什么点越多，运动规划越准'), h=340)

    # Top panel: position x(t) over [0, 1]
    ax_x = Axes(sc, 'ax', x=54, y=28, w=314, h=70,
                xlim=(0, 1), ylim=(-0.05, 1.14),
                xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
                ylabel=bi('position', '位置'), shown=False)

    # Bottom panel: force u(t) over [0, 1]
    ax_u = Axes(sc, 'au', x=54, y=138, w=314, h=70,
                xlim=(0, 1), ylim=(-7.5, 7.5),
                xticks=[0, 0.5, 1], yticks=[-6, 0, 6],
                xlabel=bi('time (s)', '时间（秒）'),
                ylabel=bi('push', '推力'), shown=False)

    sc.line('gx', ax_x.X(0), ax_x.Y(1.0), ax_x.X(1), ax_x.Y(1.0),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.line('zu', ax_u.X(0), ax_u.Y(0.0), ax_u.X(1), ax_u.Y(0.0),
            stroke=DIM, width=1.2, dash='3 3', o=0)

    # Analytic optimum x*(t) and u*(t) = 6 - 12t
    sc.polyline('cx-opt', ax_x.pts(t_fine, x_star), stroke=BLUE, width=2.2, dash='3 3', o=0)
    sc.polyline('cu-opt', ax_u.pts(t_fine, u_star), stroke=BLUE, width=2.2, dash='3 3', o=0)

    # Trapezoidal collocation control (morphs N=4 -> N=16) and N=4 knot dots
    sc.polyline('cu-trp', ax_u.pts(t_4, ut_4), stroke=PURPLE, width=2.4, o=0)
    for k in range(5):
        sc.circle(f'kx-{k}', ax_x.X(float(t_4[k])), ax_x.Y(float(x_k4[k])), 4.0, fill=PURPLE, o=0)
        sc.circle(f'ku-{k}', ax_u.X(float(t_4[k])), ax_u.Y(float(ut_4[k])), 4.0, fill=PURPLE, o=0)

    # Exact physics open-loop replay of trapezoidal control (drifts to 1.05882 at N=4 -> 1.00372 at N=16)
    sc.polyline('cx-rep', ax_x.pts(t_fine, x_rep4), stroke=RED, width=2.5, o=0)
    sc.circle('p-end', ax_x.X(1.0), ax_x.Y(end_rep4), 4.6, fill=RED, o=0)

    # Clean readout card below axes
    sc.rect('card', 12, 248, 376, 32, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 269,
            bi(f'Best push: +6 fading to −6, effort {J_star}',
               f'最好的推法：+6 逐渐变到 −6，用力总量 {J_star}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 290, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 313,
            bi('More points, closer to the true motion',
               '点越多，越接近真实运动'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True continuous optimum (x* = 3t^2 - 2t^3, u* = 6 - 12t, J* = 12)
    s1 = {**ax_x.show(1), **ax_u.show(1)}
    s1.update({
        'gx': {'o': 1}, 'zu': {'o': 1},
        'cx-opt': {'o': 1, 'stroke': YELLOW},
        'cu-opt': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'st-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Slide a block to a goal and stop there in 1 second, using as little force as possible. The best push goes from +6 to −6.',
                 f'让物块在 1 秒内移到目标并停住，用力尽量小。最好的推法是从 +6 逐渐变到 −6。'), s1)

    # Step 2: Coarse trapezoidal collocation (N = 4 intervals, 5 knots) -> discrete cost 15.0588
    s2 = {
        'cx-opt': {'stroke': BLUE, 'o': 0.55},
        'cu-opt': {'stroke': BLUE, 'o': 0.55},
        'cu-trp': {'o': 1, 'stroke': YELLOW},
        'st-txt': {'text': bi(f'4 pieces, 5 points: effort {Jt_4:.4f}',
                              f'4 段、5 个点：用力总量 {Jt_4:.4f}'),
                   'fill': YELLOW},
    }
    for k in range(5):
        s2[f'kx-{k}'] = {'o': 1, 'fill': YELLOW}
        s2[f'ku-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Cut the time into 4 pieces and fix the push at 5 points. Solving gives a total effort of {Jt_4:.4f}.',
                 f'把时间切成 4 段，只在 5 个点上定下推力，解出的用力总量是 {Jt_4:.4f}。'), s2)

    # Step 3: Replay N = 4 control on true physics -> overshoots to x(1) = 1.05882!
    s3 = {
        'cu-trp': {'stroke': PURPLE},
        'cx-rep': {'o': 1, 'stroke': YELLOW},
        'p-end': {'o': 1, 'fill': YELLOW},
        'st-txt': {'text': bi(f'Replay with 4 pieces: ends at {end_rep4:.5f} ✗',
                              f'4 段回放：停在 {end_rep4:.5f} ✗'),
                   'fill': YELLOW},
    }
    for k in range(5):
        s3[f'kx-{k}'] = {'fill': PURPLE}
        s3[f'ku-{k}'] = {'fill': PURPLE}
    sc.change(bi(f'Physics is only guaranteed at those points. Replaying the push, the block ends at {end_rep4:.5f}, not 1.',
                 f'物理规律只在这些点上保证成立。照这个推法回放，物块停在 {end_rep4:.5f}，不是 1。'), s3)

    # Step 4: Refining mesh to N = 16 tightens cost to 12.1814 and replay end to 1.00372
    s4 = {
        'cu-trp': {'points': pts_str(ax_u.pts(t_16, ut_16)), 'stroke': YELLOW},
        'cx-rep': {'points': pts_str(ax_x.pts(t_fine, x_rep16)), 'stroke': YELLOW},
        'p-end': {'cy': ax_x.Y(end_rep16), 'fill': YELLOW},
        'st-txt': {'text': bi(f'16 pieces: effort {Jt_16:.4f}, ends at {end_rep16:.5f} ✓',
                              f'16 段：用力总量 {Jt_16:.4f}，停在 {end_rep16:.5f} ✓'),
                   'fill': YELLOW},
    }
    for k in range(5):
        s4[f'kx-{k}'] = {'o': 0}
        s4[f'ku-{k}'] = {'o': 0}
    sc.change(bi(f'With 16 pieces the effort drops to {Jt_16:.4f} and the block ends at {end_rep16:.5f}, much closer to 1.',
                 f'切成 16 段后，用力总量降到 {Jt_16:.4f}，物块停在 {end_rep16:.5f}，更接近 1。'), s4)

    # Step 5: Takeaway
    sc.change(bi(f'In this example, more points give a near-exact answer, but a real machine would still need to correct itself as it moves.',
                 f'在这个例子里，点越多答案越接近精确，但真实机器运动时仍需要边走边纠正。'), {
        'cu-trp': {'stroke': TEAL},
        'cx-rep': {'stroke': TEAL},
        'p-end': {'fill': TEAL},
        'st-txt': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['block-move-collocation-and-drift'] = scene_block_move_collocation_and_drift().write(
    OUT, 'block-move-collocation-and-drift'
)
print(json.dumps(dims))
