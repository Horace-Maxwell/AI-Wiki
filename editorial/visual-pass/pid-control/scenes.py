import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pid-control')
simulate = ns['simulate']
metrics = ns['metrics']
DT = ns['DT']
THETA0 = ns['THETA0']
THETA_D = ns['THETA_D']
TAU_LIM = 1.2

pd_err, _, _ = simulate(0.0)
pid_err, _, _ = simulate(1.0)
wu_err, _, _ = simulate(2.0, tau_max=TAU_LIM)
aw_err, _, _ = simulate(2.0, tau_max=TAU_LIM, kaw=5.0)

_, _, ess_pd = metrics(pd_err)
os_pid, _, _ = metrics(pid_err)
os_wu, _, _ = metrics(wu_err)
os_aw, _, _ = metrics(aw_err)

th0_abs = abs(float(THETA0))

# Sample angle theta(t) = THETA_D - err(t) over [0, 8 s]
t_max = 8.0
idx = np.linspace(0, int(round(t_max / DT)), 65, dtype=int)
ts = idx * DT
th_pd = THETA_D - pd_err[idx]
th_pid = THETA_D - pid_err[idx]
th_wu = THETA_D - wu_err[idx]
th_aw = THETA_D - aw_err[idx]

OUT = R / 'public' / 'anim' / 'pid-control'
dims = {}


def scene_joint_gravity_sag_and_windup():
    sc = Scene(bi('Fixing gravity sag without wild overshoot',
                  '消除重力下垂，又防止积分冲过头'), h=308)

    ax = Axes(sc, 'ax', x=52, y=28, w=316, h=182,
              xlim=(0, 8), ylim=(-1.7, 0.75),
              xticks=[0, 2, 4, 6, 8], yticks=[-1.5, -1.0, -0.5, 0.0, 0.5],
              xlabel=bi('time (s)', '时间 (s)'),
              ylabel=bi('angle (rad)', '关节角 (rad)'), shown=False)

    # Target horizontal line theta = 0
    sc.line('goal', ax.X(0), ax.Y(0), ax.X(8), ax.Y(0),
            stroke=GREY, width=1.5, dash='4 3', o=0)

    # Curves
    sc.polyline('c-pd', ax.pts(ts, th_pd), stroke=BLUE, width=2.5, o=0)
    sc.polyline('c-pid', ax.pts(ts, th_pid), stroke=TEAL, width=2.5, o=0)
    sc.polyline('c-wu', ax.pts(ts, th_wu), stroke=RED, width=2.3, dash='5 3', o=0)
    sc.polyline('c-aw', ax.pts(ts, th_aw), stroke=PURPLE, width=2.5, o=0)

    # Sag indicator between 0 and -0.4083 at t = 7.4
    sag_y = -float(ess_pd)
    sc.line('sag-ln', ax.X(7.4), ax.Y(0), ax.X(7.4), ax.Y(sag_y),
            stroke=BLUE, width=2.0, o=0)

    # Peak markers for windup & anti-windup
    i_wu = int(np.argmax(th_wu))
    i_aw = int(np.argmax(th_aw))
    sc.circle('p-wu', ax.X(float(ts[i_wu])), ax.Y(float(th_wu[i_wu])), 4.6, fill=RED, o=0)
    sc.circle('p-aw', ax.X(float(ts[i_aw])), ax.Y(float(th_aw[i_aw])), 4.6, fill=PURPLE, o=0)

    # Labels positioned cleanly away from curves
    sc.text('l-pd', ax.X(5.5), ax.Y(sag_y) + 18,
            bi(f'PD sags −{ess_pd:.4f}', f'PD 下垂 −{ess_pd:.4f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('l-pid', ax.X(4.8), ax.Y(-0.18),
            bi(f'PID → 0 ({os_pid:.1f}%)', f'PID → 0（{os_pid:.1f}%）'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('l-wu', ax.X(float(ts[i_wu])) + 8, ax.Y(float(th_wu[i_wu])) - 4,
            bi(f'windup {os_wu:.1f}% ✗', f'积分饱和 {os_wu:.1f}% ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('l-aw', ax.X(4.5), ax.Y(0.26),
            bi(f'anti-windup {os_aw:.1f}% ✓', f'抗饱和 {os_aw:.1f}% ✓'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 258, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 281,
            bi('Integral removes sag; anti-windup tames overshoot',
               '积分项消除重力下垂，抗饱和抑制满载超调'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: PD stops short at -0.4083 rad
    s1 = ax.show(1)
    s1.update({
        'goal': {'o': 1},
        'c-pd': {'o': 1, 'stroke': YELLOW},
        'sag-ln': {'o': 1, 'stroke': YELLOW},
        'l-pd': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Swinging from −{th0_abs:.2f} rad toward horizontal 0, spring-and-damper PD stops {ess_pd:.4f} rad short against gravity.',
                 f'从下垂 −{th0_abs:.2f} rad 抬向水平 0 时，PD 控制停在差 {ess_pd:.4f} rad 处，靠剩余误差平衡重力。'), s1)

    # Step 2: Adding integral (Ki = 1) lifts curve to 0 with 7.7% overshoot
    sc.change(bi(f'Adding the integral term accumulates past error to hold the weight, reaching 0 with {os_pid:.1f}% overshoot.',
                 f'加入积分项累积历史误差来托住重物，关节顺利抬到 0，超调为 {os_pid:.1f}%。'), {
        'c-pd': {'stroke': BLUE}, 'sag-ln': {'stroke': BLUE}, 'l-pd': {'fill': BLUE},
        'c-pid': {'o': 1, 'stroke': YELLOW},
        'l-pid': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Torque cap 1.2 N m causes windup -> 37.3% overshoot
    sc.change(bi(f'Cap motor torque at {TAU_LIM:.1f} N·m and the integral piles up while maxed out, causing a {os_wu:.1f}% overshoot.',
                 f'把电机力矩限在 {TAU_LIM:.1f} N·m 后，满载期间积分持续堆积，冲过头产生 {os_wu:.1f}% 的超调。'), {
        'c-pid': {'stroke': TEAL, 'o': 0.45}, 'l-pid': {'o': 0},
        'c-wu': {'o': 1, 'stroke': YELLOW},
        'p-wu': {'o': 1, 'fill': YELLOW},
        'l-wu': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Back-calculation anti-windup cuts overshoot from 37.3% to 12.6%
    sc.change(bi(f'Anti-windup drains that excess integral during saturation, cutting overshoot from {os_wu:.1f}% down to {os_aw:.1f}%.',
                 f'抗积分饱和在电机满载时及时泄掉多余积分，把超调从 {os_wu:.1f}% 压低到 {os_aw:.1f}%。'), {
        'c-wu': {'stroke': RED}, 'p-wu': {'fill': RED}, 'l-wu': {'fill': RED},
        'c-aw': {'o': 1, 'stroke': YELLOW},
        'p-aw': {'o': 1, 'fill': YELLOW},
        'l-aw': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Spring and damper smooth the swing; integral action removes sag, but needs gain bounds and anti-windup.',
                 '比例与阻尼让摆动平稳，积分能消除重力下垂，但必须配合增益上界与抗饱和保护。'), {
        'c-aw': {'stroke': PURPLE}, 'p-aw': {'fill': PURPLE}, 'l-aw': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['joint-gravity-sag-and-windup'] = scene_joint_gravity_sag_and_windup().write(
    OUT, 'joint-gravity-sag-and-windup'
)
print(json.dumps(dims))
