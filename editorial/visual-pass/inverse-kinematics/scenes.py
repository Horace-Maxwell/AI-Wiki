import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inverse-kinematics')
L2R = ns['L2R']
solve = ns['solve']
fk = ns['fk']

tgt_in = np.array([0.366, 1.366])
tgt_out = np.array([2.5, 0.5])
th_start = np.radians([0.0, 30.0])
r_max = float(L2R.sum())

th_right, _, _ = solve(th_start, tgt_in, L2R, 0.1)
th_left, _, _ = solve(th_start, tgt_in, L2R, 0.0)
th_out, _, _ = solve([0.3, 0.5], tgt_out, L2R, 0.5)
err_out = float(np.linalg.norm(tgt_out - fk(th_out, L2R)))

r_d0, r_d1 = round(float(np.degrees(th_right[0])), 1), round(float(np.degrees(th_right[1])), 1)
l_d0, l_d1 = round(float(np.degrees(th_left[0])), 1), round(float(np.degrees(th_left[1])), 1)


def arm_pts(th):
    j1 = (float(L2R[0] * np.cos(th[0])), float(L2R[0] * np.sin(th[0])))
    j2 = (float(j1[0] + L2R[1] * np.cos(th[0] + th[1])),
          float(j1[1] + L2R[1] * np.sin(th[0] + th[1])))
    return (0.0, 0.0), j1, j2


p_st = arm_pts(th_start)
p_rt = arm_pts(th_right)
p_lf = arm_pts(th_left)
p_ou = arm_pts(th_out)

OUT = R / 'public' / 'anim' / 'inverse-kinematics'
dims = {}


def scene_ik_solutions_and_reach():
    sc = Scene(bi('Going backward from hand target to joints',
                  '从目标位置反推关节怎么弯'), h=308)

    ax = Axes(sc, 'ax', x=44, y=28, w=326, h=192,
              xlim=(-1.55, 2.85), ylim=(-0.35, 2.15),
              xticks=[-1, 0, 1, 2], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Reachable boundary circle arc of radius 2 in first quadrant / upper sector
    angs = np.linspace(-0.12, 1.82, 38)
    arc_pts = [(ax.X(r_max * np.cos(a)), ax.Y(r_max * np.sin(a))) for a in angs]
    sc.polyline('reach-arc', arc_pts, stroke=DIM, width=1.6, dash='4 3', o=0)
    sc.text('l-arc', ax.X(1.76), ax.Y(1.38), bi('reach 2', '臂展 2'),
            size=13, color=GREY, anchor='start', o=0)

    # Arm 1: starts at th_start, bends to elbow-right (p_rt), stays there!
    sc.line('a1-1', ax.X(p_st[0][0]), ax.Y(p_st[0][1]), ax.X(p_st[1][0]), ax.Y(p_st[1][1]),
            stroke=BLUE, width=3.2, o=0)
    sc.line('a1-2', ax.X(p_st[1][0]), ax.Y(p_st[1][1]), ax.X(p_st[2][0]), ax.Y(p_st[2][1]),
            stroke=BLUE, width=3.2, o=0)
    sc.circle('j1-0', ax.X(0), ax.Y(0), 4.6, fill=WHITE, o=0)
    sc.circle('j1-1', ax.X(p_st[1][0]), ax.Y(p_st[1][1]), 4.4, fill=BLUE, o=0)
    sc.circle('j1-2', ax.X(p_st[2][0]), ax.Y(p_st[2][1]), 4.8, fill=BLUE, o=0)

    # Arm 2: elbow-left posture (p_lf)
    sc.line('a2-1', ax.X(p_lf[0][0]), ax.Y(p_lf[0][1]), ax.X(p_lf[1][0]), ax.Y(p_lf[1][1]),
            stroke=PURPLE, width=2.8, dash='5 3', o=0)
    sc.line('a2-2', ax.X(p_lf[1][0]), ax.Y(p_lf[1][1]), ax.X(p_lf[2][0]), ax.Y(p_lf[2][1]),
            stroke=PURPLE, width=2.8, dash='5 3', o=0)
    sc.circle('j2-1', ax.X(p_lf[1][0]), ax.Y(p_lf[1][1]), 4.4, fill=PURPLE, o=0)

    # Arm 3: stretched straight toward unreachable target (p_ou)
    sc.line('a3-1', ax.X(0), ax.Y(0), ax.X(p_ou[2][0]), ax.Y(p_ou[2][1]),
            stroke=BLUE, width=2.6, o=0)
    sc.circle('j3-2', ax.X(p_ou[2][0]), ax.Y(p_ou[2][1]), 4.4, fill=BLUE, o=0)

    # Targets & unreachable gap segment
    sc.circle('t-in', ax.X(tgt_in[0]), ax.Y(tgt_in[1]), 5.6, fill=TEAL, o=0)
    sc.line('gap', ax.X(p_ou[2][0]), ax.Y(p_ou[2][1]), ax.X(tgt_out[0]), ax.Y(tgt_out[1]),
            stroke=RED, width=2.2, dash='3 3', o=0)
    sc.circle('t-out', ax.X(tgt_out[0]), ax.Y(tgt_out[1]), 5.4, fill=RED, o=0)

    # Clean non-overlapping labels
    sc.text('l-tin', ax.X(tgt_in[0]), ax.Y(tgt_in[1]) - 11,
            f'({tgt_in[0]:.3f}, {tgt_in[1]:.3f})', size=13, color=TEAL, weight=700, o=0)
    sc.text('l-rt', ax.X(0.96), ax.Y(0.86),
            f'({r_d0:.0f}°, {r_d1:.0f}°)',
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('l-lf', ax.X(-1.44), ax.Y(1.16),
            f'({l_d0:.0f}°, {l_d1:.0f}°)',
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('l-out', ax.X(2.42), ax.Y(0.14),
            f'{err_out:.4f} ✗',
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 258, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 281,
            bi('Inverse kinematics can have two answers or none',
               '反求关节角可能有两个解，或根本无解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start guess (0, 30 deg) and target (0.366, 1.366) inside reach radius 2
    s1 = ax.show(1)
    s1.update({
        'reach-arc': {'o': 1}, 'l-arc': {'o': 1},
        'a1-1': {'o': 1}, 'a1-2': {'o': 1},
        'j1-0': {'o': 1}, 'j1-1': {'o': 1}, 'j1-2': {'o': 1},
        't-in': {'o': 1, 'fill': YELLOW}, 'l-tin': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Two unit links reach out to radius {r_max:.0f}. Starting at (0°, 30°), which joint angles touch the target dot?',
                 f'两根长为 1 的连杆最远够到半径 {r_max:.0f}。从 (0°, 30°) 出发，关节该怎么弯才能碰到目标点？'), s1)

    # Step 2: Damped updates bend into nearby elbow-right solution (30, 90 deg)
    sc.change(bi(f'Damped steps bend the arm smoothly into the nearby elbow-right posture ({r_d0:.1f}°, {r_d1:.1f}°).',
                 f'带阻尼的小步迭代让手臂平滑弯成邻近的右肘姿态 ({r_d0:.1f}°, {r_d1:.1f}°)。'), {
        't-in': {'fill': TEAL}, 'l-tin': {'fill': TEAL},
        'a1-1': {'x2': ax.X(p_rt[1][0]), 'y2': ax.Y(p_rt[1][1]), 'stroke': YELLOW},
        'a1-2': {'x1': ax.X(p_rt[1][0]), 'y1': ax.Y(p_rt[1][1]),
                 'x2': ax.X(p_rt[2][0]), 'y2': ax.Y(p_rt[2][1]), 'stroke': YELLOW},
        'j1-1': {'cx': ax.X(p_rt[1][0]), 'cy': ax.Y(p_rt[1][1]), 'fill': YELLOW},
        'j1-2': {'cx': ax.X(p_rt[2][0]), 'cy': ax.Y(p_rt[2][1]), 'fill': YELLOW},
        'l-rt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Show second elbow-left solution (120, -90 deg) touching exact same spot
    sc.change(bi(f'A second elbow-left posture ({l_d0:.1f}°, {l_d1:.1f}°) hits the exact same point—undamped steps jump over to it.',
                 f'另一组左肘姿态 ({l_d0:.1f}°, {l_d1:.1f}°) 也能碰到同一点——无阻尼的大步会直接跳过去。'), {
        'a1-1': {'stroke': TEAL}, 'a1-2': {'stroke': TEAL},
        'j1-1': {'fill': TEAL}, 'j1-2': {'fill': TEAL}, 'l-rt': {'fill': TEAL},
        'a2-1': {'o': 1, 'stroke': YELLOW}, 'a2-2': {'o': 1, 'stroke': YELLOW},
        'j2-1': {'o': 1, 'fill': YELLOW}, 'l-lf': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Unreachable target (2.5, 0.5) outside circle -> stretched straight, gap 0.5495
    sc.change(bi(f'Outside the circle at ({tgt_out[0]:.1f}, {tgt_out[1]:.1f}), no solution exists; strongly damped steps stretch straight out, {err_out:.4f} short.',
                 f'圆外的 ({tgt_out[0]:.1f}, {tgt_out[1]:.1f}) 超出臂展无解；较大阻尼的迭代把手臂伸直指向它，最近仍差 {err_out:.4f}。'), {
        'a2-1': {'stroke': PURPLE}, 'a2-2': {'stroke': PURPLE},
        'j2-1': {'fill': PURPLE}, 'l-lf': {'fill': PURPLE},
        'a3-1': {'o': 1, 'stroke': YELLOW}, 'j3-2': {'o': 1, 'fill': YELLOW},
        't-out': {'o': 1, 'fill': YELLOW}, 'gap': {'o': 1, 'stroke': YELLOW},
        'l-out': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway — all elements clearly visible on final frame!
    sc.change(bi('Going backward from a hand target can yield two postures or none—and enough damping tames wild steps.',
                 '从末端位置反推关节角可能有两个解或无解，而足够的阻尼能让迭代不再乱跳。'), {
        'a3-1': {'stroke': BLUE}, 'j3-2': {'fill': BLUE},
        't-out': {'fill': RED}, 'gap': {'stroke': RED}, 'l-out': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['ik-solutions-and-reach'] = scene_ik_solutions_and_reach().write(
    OUT, 'ik-solutions-and-reach'
)
print(json.dumps(dims))
