import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robot-dynamics')
L1, L2 = ns['L1'], ns['L2']
mass_matrix = ns['mass_matrix']
coriolis = ns['coriolis']
gravity = ns['gravity']
tau_closed_form = ns['tau_closed_form']

q_horiz = np.zeros(2)
q_bent = np.radians([0.0, 90.0])
qd_rest = np.zeros(2)
qd_spin = np.array([1.0, 0.0])
qdd_zero = np.zeros(2)
qdd_acc = np.array([1.0, 0.0])

g_h = gravity(q_horiz)                                     # [29.43, 9.81]
g_b = gravity(q_bent)                                      # [19.62, 0.0]
c_b = coriolis(q_bent, qd_spin)                            # [0.0, 1.0]
m_b = mass_matrix(q_bent) @ qdd_acc                        # [3.0, 1.0]
t_tot = tau_closed_form(q_bent, qd_spin, qdd_acc)          # [22.62, 2.0]

g_h1, g_h2 = float(g_h[0]), float(g_h[1])
g_b1, g_b2 = float(g_b[0]), abs(float(g_b[1]))
c_b1, c_b2 = abs(float(c_b[0])), float(c_b[1])
m_b1, m_b2 = float(m_b[0]), float(m_b[1])
tot1, tot2 = float(t_tot[0]), float(t_tot[1])

OUT = R / 'public' / 'anim' / 'robot-dynamics'
dims = {}


def scene_torque_terms_and_posture():
    sc = Scene(bi('What builds each motor torque on an arm',
                  '机械臂的电机力矩由哪几部分组成'), h=304)

    # Left panel: 2R point-mass arm in vertical xy plane
    ax = Axes(sc, 'ax', x=36, y=28, w=150, h=170,
              xlim=(-0.25, 2.25), ylim=(-0.35, 1.35),
              xticks=[0, 1, 2], yticks=[0, 1],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Links & masses: starts horizontal (0,0)->(1,0)->(2,0), folds to (0,0)->(1,0)->(1,1)
    sc.line('lk-1', ax.X(0), ax.Y(0), ax.X(L1), ax.Y(0), stroke=BLUE, width=3.4, o=0)
    sc.line('lk-2', ax.X(L1), ax.Y(0), ax.X(L1 + L2), ax.Y(0), stroke=TEAL, width=3.4, o=0)
    sc.circle('jt-0', ax.X(0), ax.Y(0), 4.6, fill=WHITE, o=0)
    sc.circle('m-1', ax.X(L1), ax.Y(0), 5.6, fill=BLUE, o=0)
    sc.circle('m-2', ax.X(L1 + L2), ax.Y(0), 5.6, fill=TEAL, o=0)

    # Downward gravity arrows on m1 and m2
    sc.arrow('ga-1', ax.X(L1), ax.Y(-0.08), ax.X(L1), ax.Y(-0.32), color=BLUE, width=1.8, o=0)
    sc.arrow('ga-2', ax.X(L1 + L2), ax.Y(-0.08), ax.X(L1 + L2), ax.Y(-0.32), color=BLUE, width=1.8, o=0)
    # Outward fling arrow on m2 when spinning at (1, 1)
    sc.arrow('fl-2', ax.X(L1 + 0.12), ax.Y(L2), ax.X(L1 + 0.52), ax.Y(L2), color=PURPLE, width=2.0, o=0)

    # Right panel: stacked horizontal torque bars for Shoulder (tau_1) and Elbow (tau_2)
    bx, bw_max = 216.0, 118.0
    scale = bw_max / 30.0  # 30 N m -> 118 px

    sc.rect('card', 202, 26, 184, 206, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 294, 48, bi('Motor torque (N·m)', '关节电机力矩 (N·m)'),
            size=13, color=WHITE, weight=700, o=0)

    # Shoulder row (y = 86)
    sc.text('s-lbl', bx, 76, bi('Shoulder', '肩关节'), size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('s-g', bx, 84, g_h1 * scale, 18, fill=BLUE, rx=2, o=0)
    sc.rect('s-m', bx + g_b1 * scale, 84, 0.1, 18, fill=TEAL, rx=2, o=0)
    sc.text('s-val', bx + g_h1 * scale + 6, 98, f'{g_h1:.2f}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Elbow row (y = 144)
    sc.text('e-lbl', bx, 134, bi('Elbow', '肘关节'), size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.rect('e-g', bx, 142, g_h2 * scale, 18, fill=BLUE, rx=2, o=0)
    sc.rect('e-c', bx, 142, 0.1, 18, fill=PURPLE, rx=2, o=0)
    sc.rect('e-m', bx + c_b2 * scale * 4, 142, 0.1, 18, fill=TEAL, rx=2, o=0)
    sc.text('e-val', bx + g_h2 * scale + 6, 156, f'{g_h2:.2f}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Legend inside card bottom
    sc.text('leg', 294, 212,
            bi('gravity + fling + inertia', '重力 + 运动甩力 + 惯性'),
            size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 252, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 275,
            bi('Torque adds posture-dependent inertia, fling and gravity',
               '电机力矩 = 随姿态改变的惯性项 + 运动甩力 + 重力项'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Horizontal arm at rest -> gravity torques [29.43, 9.81]
    s1 = ax.show(1)
    s1.update({
        'lk-1': {'o': 1}, 'lk-2': {'o': 1},
        'jt-0': {'o': 1}, 'm-1': {'o': 1}, 'm-2': {'o': 1},
        'ga-1': {'o': 1, 'stroke': YELLOW}, 'ga-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        's-lbl': {'o': 1}, 'e-lbl': {'o': 1},
        's-g': {'o': 1, 'fill': YELLOW}, 's-val': {'o': 1, 'fill': YELLOW},
        'e-g': {'o': 1, 'fill': YELLOW}, 'e-val': {'o': 1, 'fill': YELLOW},
        'leg': {'o': 1},
    })
    sc.change(bi(f'For this arm (two 1 kg, 1 m links), holding it horizontal at rest needs {g_h1:.2f} N·m at the shoulder and {g_h2:.2f} N·m at the elbow.',
                 f'在这条手臂上（两根 1 kg、1 m 的连杆），哪怕静止，水平托住它也要肩部 {g_h1:.2f} N·m、肘部 {g_h2:.2f} N·m。'), s1)

    # Step 2: Fold elbow up to 90 deg -> gravity drops to [19.62, 0]
    sc.change(bi(f'Fold the elbow up to 90°: the outer mass sits above the elbow, so elbow torque drops to {g_b2:.0f} and shoulder torque to {g_b1:.2f} N·m.',
                 f'把肘部向上折到 90°：末端质量正好位于肘部上方，肘部力矩降为 {g_b2:.0f}，肩部降为 {g_b1:.2f} N·m。'), {
        'ga-1': {'stroke': BLUE}, 'ga-2': {'o': 0},
        'lk-2': {'x2': ax.X(L1), 'y2': ax.Y(L2), 'stroke': YELLOW},
        'm-2': {'cx': ax.X(L1), 'cy': ax.Y(L2), 'fill': YELLOW},
        's-g': {'width': g_b1 * scale, 'fill': YELLOW},
        's-val': {'x': bx + g_b1 * scale + 6, 'text': f'{g_b1:.2f}', 'fill': YELLOW},
        'e-g': {'width': 0.1, 'o': 0},
        'e-val': {'x': bx + 6, 'text': f'{g_b2:.2f}', 'fill': YELLOW},
    })

    # Step 3: Steady shoulder spin (1 rad/s, 0 accel) adds centripetal fling c = [0, 1.00]
    sc.change(bi(f'Spin the shoulder at 1 rad/s with zero acceleration: outward fling still demands {c_b2:.2f} N·m at the elbow to hold 90°.',
                 f'让肩部以 1 rad/s 匀速转动：就算角加速度为零，外甩效应仍要肘部出力 {c_b2:.2f} N·m 才能稳住 90°。'), {
        'lk-2': {'stroke': TEAL}, 'm-2': {'fill': TEAL},
        's-g': {'fill': BLUE}, 's-val': {'fill': BLUE},
        'fl-2': {'o': 1, 'stroke': YELLOW},
        'e-c': {'o': 1, 'width': max(6.0, c_b2 * scale * 2.5), 'fill': YELLOW},
        'e-val': {'x': bx + max(6.0, c_b2 * scale * 2.5) + 6, 'text': f'+{c_b2:.2f}', 'fill': YELLOW},
    })

    # Step 4: Shoulder acceleration (1 rad/s^2) adds coupled M*qdd = [3, 1], total [22.62, 2.00]
    ew_c = max(6.0, c_b2 * scale * 2.5)
    ew_m = max(6.0, m_b2 * scale * 2.5)
    sc.change(bi(f'Speeding the shoulder up by 1 rad/s² adds inertia torque to both joints; totals become {tot1:.2f} and {tot2:.2f} N·m.',
                 f'再让肩部以 1 rad/s² 加速，惯性力矩同时加到两个关节上，总力矩变为 {tot1:.2f} 与 {tot2:.2f} N·m。'), {
        'fl-2': {'stroke': PURPLE}, 'e-c': {'fill': PURPLE},
        'lk-1': {'stroke': YELLOW},
        's-m': {'o': 1, 'x': bx + g_b1 * scale, 'width': m_b1 * scale, 'fill': YELLOW},
        's-val': {'x': bx + tot1 * scale + 6, 'text': f'{tot1:.2f}', 'fill': YELLOW},
        'e-m': {'o': 1, 'x': bx + ew_c, 'width': ew_m, 'fill': YELLOW},
        'e-val': {'x': bx + ew_c + ew_m + 6, 'text': f'{tot2:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Robot dynamics sums inertia, motion fling and gravity—all changing with posture—to link torque and motion.',
                 '机器人动力学把随姿态改变的惯性、运动甩力与重力三项相加，把关节力矩与运动联系起来。'), {
        'lk-1': {'stroke': BLUE},
        's-m': {'fill': TEAL}, 's-val': {'fill': WHITE},
        'e-m': {'fill': TEAL}, 'e-val': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['torque-terms-and-posture'] = scene_torque_terms_and_posture().write(
    OUT, 'torque-terms-and-posture'
)
print(json.dumps(dims))
