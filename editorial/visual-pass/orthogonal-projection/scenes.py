import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('orthogonal-projection')

dot = ns['dot']
project_line = ns['project_line']
x_pt = ns['x']  # [2.0, 3.0]
u_dir = ns['u']  # [1.0, 2.0]
p_pt = ns['p']  # [1.6, 3.2]
r_vec = ns['r']  # [0.4, -0.2]

a_star = dot(u_dir, x_pt) / dot(u_dir, u_dir)  # 1.6
err1 = [x_pt[i] - 1.0 * u_dir[i] for i in range(2)]
err2 = [x_pt[i] - 2.0 * u_dir[i] for i in range(2)]
d1 = math.hypot(*err1)
d2 = math.hypot(*err2)
dr = math.hypot(*r_vec)

OUT = R / 'public' / 'anim' / 'orthogonal-projection'
dims = {}


def scene_drop_perpendicular():
    sc = Scene(bi('Perpendicular gives the closest point', '作垂线找到直线上最近的近似点'), h=305)
    ax = Axes(sc, 'ax', x=101, y=46, w=198, h=198,
              xlim=(-0.4, 4.0), ylim=(-0.2, 4.2),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2, 3, 4],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_pt[0]), ax.Y(x_pt[1])
    pp = (ax.X(p_pt[0]), ax.Y(p_pt[1]))
    c1 = (ax.X(1.0 * u_dir[0]), ax.Y(1.0 * u_dir[1]))
    c2 = (ax.X(2.0 * u_dir[0]), ax.Y(2.0 * u_dir[1]))

    # Axes through origin
    sc.line('ax-x0', ax.X(-0.4), oy, ax.X(4.0), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.2), ox, ax.Y(4.2), color=GREY, sw=1.2, o=0)

    # Subspace line through origin along u=(1,2)
    sc.line('uline', ax.X(-0.1), ax.Y(-0.2), ax.X(2.1), ax.Y(4.2), color=GREY, sw=2.2, o=0)
    sc.text('lbl-u', ax.X(0.68), ax.Y(0.85), f'u=({u_dir[0]:.0f},{u_dir[1]:.0f})',
            size=13, color=GREY, anchor='start', o=0)

    # Data point x=(2,3)
    sc.circle('dot-x', px, py, 5, fill=YELLOW, o=0)
    sc.text('lbl-x', px + 10, py + 4, f'x=({x_pt[0]:.0f},{x_pt[1]:.0f})',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Moving candidate bead + error line from x to bead
    sc.line('err-line', px, py, c1[0], c1[1], color=YELLOW, sw=2.4, dash='4 3', o=0)
    sc.circle('bead', c1[0], c1[1], 5.5, fill=YELLOW, o=0)
    sc.text('lbl-d1', ax.X(2.2), ax.Y(1.9), f'‖x−u‖₂={d1:.2f}', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-d2', ax.X(2.35), ax.Y(3.6), f'‖x−2u‖₂={d2:.2f}', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-dr', ax.X(2.35), ax.Y(3.45), f'‖r‖₂={dr:.2f}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right angle marker at p between u and r
    un = (u_dir[0] / math.hypot(*u_dir) * 0.28, u_dir[1] / math.hypot(*u_dir) * 0.28)
    rn = (r_vec[0] / dr * 0.28, r_vec[1] / dr * 0.28)
    ra = [
        (ax.X(p_pt[0] - un[0]), ax.Y(p_pt[1] - un[1])),
        (ax.X(p_pt[0] - un[0] + rn[0]), ax.Y(p_pt[1] - un[1] + rn[1])),
        (ax.X(p_pt[0] + rn[0]), ax.Y(p_pt[1] + rn[1])),
    ]
    sc.polyline('ra', ra, color=TEAL, sw=1.8, o=0)

    # Final projection vector p and label placed right next to p
    sc.arrow('vp', ox, oy, pp[0], pp[1], color=TEAL, sw=2.8, o=0)
    sc.text('lbl-p', ax.X(p_pt[0]) - 10, ax.Y(p_pt[1]) + 4, 'p',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Step 1: line along u and data point x
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'uline': {'o': 1}, 'lbl-u': {'o': 1},
               'dot-x': {'o': 1}, 'lbl-x': {'o': 1}})
    sc.change(bi(f'Given data x = ({x_pt[0]:.0f}, {x_pt[1]:.0f}), we can only pick points along the line of u = ({u_dir[0]:.0f}, {u_dir[1]:.0f}).',
                 f'给定数据 x = ({x_pt[0]:.0f}, {x_pt[1]:.0f})，只能沿 u = ({u_dir[0]:.0f}, {u_dir[1]:.0f}) 的直线找近似。'), s1)

    # Step 2: test candidate 1*u = (1, 2)
    sc.change(bi(f'Candidate 1·u = ({u_dir[0]:.0f}, {u_dir[1]:.0f}) leaves distance {d1:.2f} from x.',
                 f'尝试 1·u = ({u_dir[0]:.0f}, {u_dir[1]:.0f})，离 x 的距离为 {d1:.2f}。'), {
        'dot-x': {'fill': BLUE}, 'lbl-x': {'color': BLUE},
        'err-line': {'o': 1}, 'bead': {'o': 1}, 'lbl-d1': {'o': 1},
    })

    # Step 3: slide bead to 2*u = (2, 4)
    sc.change(bi(f'Sliding up to 2·u = ({2*u_dir[0]:.0f}, {2*u_dir[1]:.0f}) shrinks the distance to {d2:.2f}.',
                 f'滑到 2·u = ({2*u_dir[0]:.0f}, {2*u_dir[1]:.0f})，距离缩小到 {d2:.2f}。'), {
        'bead': {'cx': c2[0], 'cy': c2[1]},
        'err-line': {'x2': c2[0], 'y2': c2[1]},
        'lbl-d1': {'o': 0}, 'lbl-d2': {'o': 1},
    })

    # Step 4: drop perpendicular to p = (1.6, 3.2)
    sc.change(bi(f'At p = ({p_pt[0]:.1f}, {p_pt[1]:.1f}), residual r = ({r_vec[0]:.1f}, {r_vec[1]:.1f}) is perpendicular (r·u = 0) and shortest ({dr:.2f}).',
                 f'落到垂足 p = ({p_pt[0]:.1f}, {p_pt[1]:.1f}) 时，残差 r = ({r_vec[0]:.1f}, {r_vec[1]:.1f}) 与 u 垂直且最短（{dr:.2f}）。'), {
        'bead': {'cx': pp[0], 'cy': pp[1], 'fill': YELLOW},
        'err-line': {'x2': pp[0], 'y2': pp[1], 'color': YELLOW, 'dash': ''},
        'lbl-d2': {'o': 0}, 'lbl-dr': {'o': 1},
        'ra': {'o': 1}, 'lbl-p': {'o': 1},
    })

    # Step 5: split x = p + r
    sc.change(bi('Orthogonal projection splits x into retained part p along u plus perpendicular residual r.',
                 '正交投影把 x 拆成沿 u 保留的分量 p，以及与之垂直的残差 r。'), {
        'bead': {'fill': TEAL}, 'err-line': {'color': RED}, 'lbl-dr': {'color': RED},
        'vp': {'o': 1},
    })

    return sc


def scene_distance_curve():
    sc = Scene(bi('Squared distance is minimized at a* = 1.6', '平方距离在 a* = 1.6 处取得唯一最小值'), h=300)
    ax = Axes(sc, 'ax', x=52, y=54, w=314, h=172,
              xlim=(0, 3.2), ylim=(0, 14.0),
              xticks=[0, 1, 2, 3], yticks=[0, 4, 8, 12],
              xlabel='a', ylabel='‖x − au‖₂²', shown=False)

    def sq_dist(a):
        e = [x_pt[i] - a * u_dir[i] for i in range(2)]
        return dot(e, e)

    a_vals = [i * 3.2 / 64 for i in range(65)]
    pts = ax.pts(a_vals, [sq_dist(a) for a in a_vals])
    d0, d1_sq, d2_sq, dmin = sq_dist(0.0), sq_dist(1.0), sq_dist(2.0), sq_dist(a_star)

    sc.polyline('curve', pts, color=BLUE, sw=2.6, o=0)
    sc.line('base-r', ax.X(0), ax.Y(dmin), ax.X(3.2), ax.Y(dmin), color=TEAL, sw=1.5, dash='4 3', o=0)
    sc.text('lbl-r2', ax.X(0.55), ax.Y(dmin) - 10, f'‖r‖₂² = {dmin:.1f}', size=13, color=TEAL, weight=600, o=0)

    sc.circle('dot', ax.X(0.0), ax.Y(d0), 5.5, fill=YELLOW, o=0)
    sc.line('drop', ax.X(a_star), ax.Y(0), ax.X(a_star), ax.Y(dmin), color=YELLOW, sw=1.8, dash='4 3', o=0)

    # Gap marker at a = 2.8 showing (a - a*)^2 ||u||^2 >= 0
    ag = 2.8
    dg = sq_dist(ag)
    sc.line('gap-line', ax.X(ag), ax.Y(dmin), ax.X(ag), ax.Y(dg), color=YELLOW, sw=2.6, o=0)
    sc.circle('gap-top', ax.X(ag), ax.Y(dg), 4, fill=YELLOW, o=0)
    sc.text('gap-lbl', ax.X(2.45), ax.Y(6.4), '(a−a*)²‖u‖₂²',
            size=13, color=YELLOW, weight=700, anchor='end', o=0)

    sc.text('t-a0', ax.X(0.25), ax.Y(d0) + 6, f'a=0 → {d0:.0f}', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('t-a1', ax.X(1.0) + 14, ax.Y(d1_sq) - 12, f'a=1 → {d1_sq:.0f}', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('t-a2', ax.X(2.0) - 12, ax.Y(d2_sq) - 16, f'a=2 → {d2_sq:.0f}', size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.text('t-min', ax.X(a_star), ax.Y(dmin) - 24, f'a*={a_star:.1f} → {dmin:.1f}', size=13, color=YELLOW, weight=700, o=0)

    # Step 1: show curve and a=0
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1}, 'dot': {'o': 1}, 't-a0': {'o': 1}})
    sc.change(bi(f'Plot squared error ‖x − au‖₂² as a varies; at a = 0 it equals ‖x‖₂² = {d0:.0f}.',
                 f'画出平方误差 ‖x − au‖₂² 随 a 的变化；a = 0 时为 ‖x‖₂² = {d0:.0f}。'), s1)

    # Step 2: slide to a=1
    sc.change(bi(f'Move to a = 1: squared distance drops from {d0:.0f} to {d1_sq:.0f}.',
                 f'移到 a = 1：平方距离从 {d0:.0f} 降到 {d1_sq:.0f}。'), {
        'dot': {'cx': ax.X(1.0), 'cy': ax.Y(d1_sq)},
        't-a0': {'o': 0}, 't-a1': {'o': 1},
    })

    # Step 3: overshoot to a=2
    sc.change(bi(f'At a = 2 it is {d2_sq:.0f}—lower than at a = 1, but we have already passed the bottom.',
                 f'到 a = 2 时降至 {d2_sq:.0f}，比 a = 1 更小，但其实已经越过了谷底。'), {
        'dot': {'cx': ax.X(2.0), 'cy': ax.Y(d2_sq)},
        't-a1': {'o': 0}, 't-a2': {'o': 1},
    })

    # Step 4: settle at unique minimum a* = 1.6
    sc.change(bi(f'At a* = {a_star:.1f}, the extra term (a − a*)²‖u‖₂² vanishes, hitting the unique minimum {dmin:.1f}.',
                 f'在 a* = {a_star:.1f} 处附加项 (a − a*)²‖u‖₂² 归零，取得唯一最小值 {dmin:.1f}。'), {
        'dot': {'cx': ax.X(a_star), 'cy': ax.Y(dmin), 'fill': YELLOW},
        't-a2': {'o': 0}, 't-min': {'o': 1},
        'drop': {'o': 1}, 'base-r': {'o': 1}, 'lbl-r2': {'o': 1},
    })

    # Step 5: mark the (a - a*)^2 ||u||_2^2 gap in yellow
    sc.change(bi('Because (a − a*)²‖u‖₂² ≥ 0 everywhere, the perpendicular residual proves optimality without calculus.',
                 '因为 (a − a*)²‖u‖₂² 处处非负，垂直残差不用微积分就证明了全局最优。'), {
        'dot': {'fill': TEAL}, 't-min': {'color': TEAL}, 'drop': {'stroke': TEAL},
        'gap-line': {'o': 1}, 'gap-top': {'o': 1}, 'gap-lbl': {'o': 1},
    })

    return sc


for name, fn in [('drop-perpendicular', scene_drop_perpendicular), ('distance-curve', scene_distance_curve)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
