import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robot-kinematics')
L1, L2, L3 = ns['L1'], ns['L2'], ns['L3']
th = ns['th']
exp_screw = ns['exp_screw']
S_list = ns['S_list']

deg1, deg2, deg3 = [int(round(x)) for x in np.degrees(th)]
phi_deg = int(round(np.degrees(th.sum())))
L_tot = L1 + L2 + L3
x_w0 = L1 + L2


def joints_at(a1, a2, a3):
    """Joint positions [(0,0), j2, j3, tip] after applying space PoE screws."""
    E1 = exp_screw(S_list[0], a1)
    E2 = exp_screw(S_list[1], a2)
    E3 = exp_screw(S_list[2], a3)
    p0 = np.array([0.0, 0.0, 0.0, 1.0])
    p1 = E1 @ np.array([L1, 0.0, 0.0, 1.0])
    p2 = E1 @ E2 @ np.array([L1 + L2, 0.0, 0.0, 1.0])
    p3 = E1 @ E2 @ E3 @ np.array([L_tot, 0.0, 0.0, 1.0])
    return [(0.0, 0.0), (float(p1[0]), float(p1[1])),
            (float(p2[0]), float(p2[1])), (float(p3[0]), float(p3[1]))]


pts_0 = joints_at(0.0, 0.0, 0.0)
pts_1 = joints_at(0.0, 0.0, th[2])
pts_2 = joints_at(0.0, th[1], th[2])
pts_3 = joints_at(th[0], th[1], th[2])
tx_f, ty_f = pts_3[3]

OUT = R / 'public' / 'anim' / 'robot-kinematics'
dims = {}


def scene_planar_3r_poe_chain():
    sc = Scene(bi('From joint angles to gripper pose',
                  '从关节角算出夹爪的位置与朝向'), h=308)

    ax = Axes(sc, 'ax', x=44, y=28, w=320, h=190,
              xlim=(-0.2, 2.55), ylim=(-0.6, 1.75),
              xticks=[0, 1, 2], yticks=[-0.5, 0, 0.5, 1, 1.5],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Ghost of home pose along x-axis
    sc.line('home-g', ax.X(0), ax.Y(0), ax.X(L_tot), ax.Y(0),
            stroke=DIM, width=2.0, dash='4 3', o=0)

    # Three arm links
    for k, col in ((1, BLUE), (2, PURPLE), (3, TEAL)):
        p, q = pts_0[k - 1], pts_0[k]
        sc.line(f'lk-{k}', ax.X(p[0]), ax.Y(p[1]), ax.X(q[0]), ax.Y(q[1]),
                stroke=col, width=3.4, o=0)

    # Heading arrow at tip (length 0.28 in data coords)
    hx0, hy0 = pts_0[3][0] + 0.26, pts_0[3][1]
    sc.arrow('hd', ax.X(pts_0[3][0]), ax.Y(pts_0[3][1]), ax.X(hx0), ax.Y(hy0),
             color=TEAL, width=2.0, o=0)

    # Three joint pivots + tip dot
    for k in range(3):
        p = pts_0[k]
        sc.circle(f'jt-{k}', ax.X(p[0]), ax.Y(p[1]), 4.6, fill=WHITE, o=0)
    sc.circle('tip', ax.X(pts_0[3][0]), ax.Y(pts_0[3][1]), 5.2, fill=TEAL, o=0)

    # Labels positioned safely away from links
    sc.text('l-home', ax.X(L_tot), ax.Y(0) - 14, f'({L_tot:.1f}, 0)',
            size=13, color=GREY, weight=700, o=0)
    sc.text('l-act', ax.X(x_w0), ax.Y(-0.48), '',
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('l-tip', ax.X(tx_f) + 12, ax.Y(ty_f) - 14,
            bi(f'({tx_f:.4f}, {ty_f:.4f}), {phi_deg}°',
               f'({tx_f:.4f}, {ty_f:.4f})，{phi_deg}°'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 258, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 281,
            bi('Chain each joint turn from home for one exact pose',
               '从零位依次叠加关节转动，算出唯一的末端位姿'),
            size=13, color=YELLOW, weight=700, o=0)

    def pose_updates(pts, ang_rad):
        u = {}
        for k in (1, 2, 3):
            p, q = pts[k - 1], pts[k]
            u[f'lk-{k}'] = {'x1': ax.X(p[0]), 'y1': ax.Y(p[1]),
                            'x2': ax.X(q[0]), 'y2': ax.Y(q[1])}
        for k in range(3):
            u[f'jt-{k}'] = {'cx': ax.X(pts[k][0]), 'cy': ax.Y(pts[k][1])}
        tx, ty = pts[3]
        u['tip'] = {'cx': ax.X(tx), 'cy': ax.Y(ty)}
        u['hd'] = {'x1': ax.X(tx), 'y1': ax.Y(ty),
                   'x2': ax.X(tx + 0.26 * math.cos(ang_rad)),
                   'y2': ax.Y(ty + 0.26 * math.sin(ang_rad))}
        return u

    # Step 1: Straight home pose (0, 0, 0) -> tip at (2.3, 0)
    s1 = ax.show(1)
    s1.update({
        'home-g': {'o': 1},
        'lk-1': {'o': 1, 'stroke': BLUE},
        'lk-2': {'o': 1, 'stroke': PURPLE},
        'lk-3': {'o': 1, 'stroke': YELLOW},
        'jt-0': {'o': 1}, 'jt-1': {'o': 1}, 'jt-2': {'o': 1},
        'tip': {'o': 1, 'fill': YELLOW}, 'hd': {'o': 1, 'stroke': YELLOW},
        'l-home': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start at the straight home pose: three links of lengths {L1:.1f}, {L2:.1f} and {L3:.1f} reach x = {L_tot:.1f}.',
                 f'从伸直的零位出发：长 {L1:.1f}、{L2:.1f}、{L3:.1f} 的三根连杆一直伸到 x = {L_tot:.1f}。'), s1)

    # Step 2: Turn joint 3 by -60 deg about its home pivot (1.8, 0)
    s2 = pose_updates(pts_1, th[2])
    s2['l-home'] = {'fill': GREY}
    s2['jt-2'].update({'fill': YELLOW})
    s2['lk-3'].update({'stroke': YELLOW})
    s2['tip'].update({'fill': YELLOW})
    s2['hd'].update({'stroke': YELLOW})
    s2['l-act'] = {'o': 1, 'x': ax.X(0.95), 'y': ax.Y(-0.36),
                   'text': bi(f'wrist {deg3}° at {x_w0:.1f}', f'腕关节在 {x_w0:.1f} 转 {deg3}°'),
                   'fill': YELLOW}
    sc.change(bi(f'Turn the outer wrist joint by {deg3}° around its home pivot at {x_w0:.1f}, swinging just the tip link.',
                 f'先让最外侧腕关节绕零位支点 {x_w0:.1f} 转 {deg3}°，只摆动最外侧连杆。'), s2)

    # Step 3: Turn joint 2 by +45 deg about its unmoved home pivot (1.0, 0)
    s3 = pose_updates(pts_2, th[1] + th[2])
    s3['jt-2'].update({'fill': WHITE})
    s3['jt-1'].update({'fill': YELLOW})
    s3['lk-2'].update({'stroke': YELLOW})
    s3['lk-3'].update({'stroke': YELLOW})
    s3['l-act'] = {'x': ax.X(0.65), 'y': ax.Y(0.55),
                   'text': bi(f'elbow +{deg2}° at {L1:.1f}', f'肘关节在 {L1:.1f} 转 +{deg2}°'),
                   'fill': YELLOW}
    sc.change(bi(f'Next turn the elbow by {deg2}° around its still-unmoved pivot at {L1:.1f}, carrying both outer links.',
                 f'再让肘关节绕尚未移动的支点 {L1:.1f} 转 {deg2}°，带着外侧两根连杆一起转。'), s3)

    # Step 4: Turn joint 1 by +30 deg about base (0, 0) -> (1.5560, 1.4022), heading 15 deg
    s4 = pose_updates(pts_3, th[0] + th[1] + th[2])
    s4['jt-1'].update({'fill': WHITE})
    s4['jt-0'].update({'fill': YELLOW})
    s4['lk-1'].update({'stroke': YELLOW})
    s4['lk-2'].update({'stroke': PURPLE})
    s4['lk-3'].update({'stroke': TEAL})
    s4['l-act'] = {'o': 0}
    s4['l-tip'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Finally turn the base shoulder by {deg1}°, landing the tip at ({tx_f:.4f}, {ty_f:.4f}) aimed at {phi_deg}°.',
                 f'最后让基座肩关节转 {deg1}°，末端落在 ({tx_f:.4f}, {ty_f:.4f})，朝向 {phi_deg}°。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Forward kinematics chains each joint’s motion from home into one exact gripper position and heading.',
                 '正向运动学把各关节相对零位的转动依次复合，得到唯一确定的末端位置与朝向。'), {
        'jt-0': {'fill': WHITE}, 'lk-1': {'stroke': BLUE},
        'tip': {'fill': TEAL}, 'hd': {'stroke': TEAL}, 'l-tip': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['planar-3r-poe-chain'] = scene_planar_3r_poe_chain().write(
    OUT, 'planar-3r-poe-chain'
)
print(json.dumps(dims))
