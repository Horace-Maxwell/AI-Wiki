import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('orthogonal-projection')

dot = ns['dot']
project_line = ns['project_line']
x_pt = ns['x']   # [2.0, 3.0]
u_dir = ns['u']  # [1.0, 2.0]
p_pt = ns['p']   # [1.6, 3.2]
r_vec = ns['r']  # [0.4, -0.2]
ORANGE = '#ffa657'

a_star = dot(u_dir, x_pt) / dot(u_dir, u_dir)  # 1.6
err1 = [x_pt[i] - 1.0 * u_dir[i] for i in range(2)]
err2 = [x_pt[i] - 2.0 * u_dir[i] for i in range(2)]
d1 = math.hypot(*err1)
d2 = math.hypot(*err2)
dr = math.hypot(*r_vec)

OUT = R / 'public' / 'anim' / 'orthogonal-projection'
dims = {}


def scene_drop_perpendicular():
    sc = Scene(bi('Drop a right angle for the closest fit',
                  '向直线作垂线找到最近的近似点'), h=316)
    ax = Axes(sc, 'ax', x=112, y=44, w=176, h=176,
              xlim=(-0.4, 4.0), ylim=(-0.2, 4.2),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2, 3, 4],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_pt[0]), ax.Y(x_pt[1])
    pp = (ax.X(p_pt[0]), ax.Y(p_pt[1]))
    c1 = (ax.X(1.0 * u_dir[0]), ax.Y(1.0 * u_dir[1]))
    c2 = (ax.X(2.0 * u_dir[0]), ax.Y(2.0 * u_dir[1]))

    sc.line('ax-x0', ax.X(-0.4), oy, ax.X(4.0), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.2), ox, ax.Y(4.2), color=GREY, sw=1.2, o=0)

    sc.line('uline', ax.X(-0.1), ax.Y(-0.2), ax.X(2.1), ax.Y(4.2), color=GREY, sw=2.2, o=0)
    sc.text('lbl-u', ax.X(0.75), ax.Y(0.75), f'u = ({u_dir[0]:.0f}, {u_dir[1]:.0f})',
            size=13, color=GREY, anchor='start', o=0)

    sc.circle('dot-x', px, py, 5, fill=BLUE, o=0)
    sc.text('lbl-x', px + 10, py + 4, f'x = ({x_pt[0]:.0f}, {x_pt[1]:.0f})',
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.line('err-line', px, py, c1[0], c1[1], color=ORANGE, sw=2.4, dash='4 3', o=0)
    sc.circle('bead', c1[0], c1[1], 5.5, fill=TEAL, o=0)
    sc.text('lbl-d1', ax.X(2.15), ax.Y(1.95), bi(f'distance {d1:.2f}', f'距离 {d1:.2f}'), size=13, color=WHITE, weight=600, anchor='start', o=0)
    sc.text('lbl-d2', ax.X(2.25), ax.Y(3.75), bi(f'distance {d2:.2f}', f'距离 {d2:.2f}'), size=13, color=WHITE, weight=600, anchor='start', o=0)
    sc.text('lbl-dr', ax.X(2.25), ax.Y(3.55), bi(f'shortest {dr:.2f}', f'最短 {dr:.2f}'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    un = (u_dir[0] / math.hypot(*u_dir) * 0.28, u_dir[1] / math.hypot(*u_dir) * 0.28)
    rn = (r_vec[0] / dr * 0.28, r_vec[1] / dr * 0.28)
    ra = [
        (ax.X(p_pt[0] - un[0]), ax.Y(p_pt[1] - un[1])),
        (ax.X(p_pt[0] - un[0] + rn[0]), ax.Y(p_pt[1] - un[1] + rn[1])),
        (ax.X(p_pt[0] + rn[0]), ax.Y(p_pt[1] + rn[1])),
    ]
    sc.polyline('ra', ra, color=TEAL, sw=1.8, o=0)

    sc.arrow('vp', ox, oy, pp[0], pp[1], color=TEAL, sw=2.8, o=0)
    sc.text('lbl-p', pp[0] - 10, pp[1] + 2, 'p',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.rect('bar', 18, 268, 364, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bt', 200, 268 + 17 + 5,
            bi('x = p (kept) + r (dropped, at 90° to u)',
               'x = p（保留）+ r（丢弃，与 u 成直角）'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: line along u and data point x
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'uline': {'o': 1}, 'lbl-u': {'o': 1},
        'dot-x': {'o': 1, 'fill': YELLOW}, 'lbl-x': {'o': 1, 'color': YELLOW},
    })
    sc.change(bi('Pin made-up point x = (2, 3), and restrict approximations to multiples along the line through u = (1, 2).',
                 '固定虚构数据点 x = (2, 3)，并规定近似点只能沿着方向 u = (1, 2) 的直线滑动。'), s1)

    # Step 2: test candidate 1*u = (1, 2)
    sc.change(bi(f'Trying 1·u = (1, 2) leaves straight-line distance {d1:.2f} from x.',
                 f'先试直线上的候选点 1·u = (1, 2)，它离 x 的直线距离为 {d1:.2f}。'), {
        'dot-x': {'fill': BLUE}, 'lbl-x': {'color': BLUE},
        'err-line': {'o': 1, 'color': YELLOW},
        'bead': {'o': 1, 'fill': YELLOW},
        'lbl-d1': {'o': 1, 'color': YELLOW},
    })

    # Step 3: slide bead to 2*u = (2, 4)
    sc.change(bi(f'Sliding further up the line to 2·u = (2, 4) shortens that distance to {d2:.2f}.',
                 f'继续沿直线往上滑到 2·u = (2, 4)，离 x 的距离缩短到 {d2:.2f}。'), {
        'bead': {'cx': c2[0], 'cy': c2[1], 'fill': YELLOW},
        'err-line': {'x2': c2[0], 'y2': c2[1], 'color': YELLOW},
        'lbl-d1': {'o': 0}, 'lbl-d2': {'o': 1, 'color': YELLOW},
    })

    # Step 4: drop perpendicular to p = (1.6, 3.2)
    sc.change(bi(f'Dropping a perpendicular lands at p = ({p_pt[0]:.1f}, {p_pt[1]:.1f}), where leftover gap r meets the line at a right angle with shortest length {dr:.2f}.',
                 f'向直线作垂线落在 p = ({p_pt[0]:.1f}, {p_pt[1]:.1f})，此时剩余差距 r 与直线成直角，距离达到最短的 {dr:.2f}。'), {
        'bead': {'cx': pp[0], 'cy': pp[1], 'fill': YELLOW},
        'err-line': {'x2': pp[0], 'y2': pp[1], 'color': YELLOW, 'dash': ''},
        'lbl-d2': {'o': 0}, 'lbl-dr': {'o': 1, 'color': YELLOW},
        'ra': {'o': 1}, 'lbl-p': {'o': 1},
    })

    # Step 5: split x = p + r & takeaway
    sc.change(bi('In this example, projection keeps p along u and drops perpendicular r—though the dropped part need not be useless noise.',
                 '在这个小例子里，投影保留沿 u 的分量 p 并丢掉垂直分量 r，但被丢掉的部分未必是无用噪声。'), {
        'bead': {'fill': TEAL}, 'err-line': {'color': ORANGE}, 'lbl-dr': {'color': ORANGE},
        'vp': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1, 'color': YELLOW},
    })

    return sc


def scene_distance_curve():
    sc = Scene(bi('The closest point is the curve\'s lowest point',
                  '最近的点就在曲线的最低处'), h=308)
    ax = Axes(sc, 'ax', x=52, y=48, w=314, h=162,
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
    sc.text('lbl-r2', ax.X(0.48), ax.Y(dmin) - 10, bi(f'floor {dmin:.1f}', f'底值 {dmin:.1f}'), size=13, color=TEAL, weight=600, o=0)

    sc.circle('dot', ax.X(0.0), ax.Y(d0), 5.5, fill=BLUE, o=0)
    sc.line('drop', ax.X(a_star), ax.Y(0), ax.X(a_star), ax.Y(dmin), color=TEAL, sw=1.8, dash='4 3', o=0)

    ag = 2.8
    dg = sq_dist(ag)
    sc.line('gap-line', ax.X(ag), ax.Y(dmin), ax.X(ag), ax.Y(dg), color=ORANGE, sw=2.6, o=0)
    sc.circle('gap-top', ax.X(ag), ax.Y(dg), 4, fill=ORANGE, o=0)
    sc.text('gap-lbl', ax.X(2.35), ax.Y(6.8), '(a − a*)²‖u‖₂² ≥ 0',
            size=13, color=ORANGE, weight=700, anchor='end', o=0)

    sc.text('t-a0', ax.X(0.22), ax.Y(d0) + 4, f'a = 0 → {d0:.0f}', size=13, color=WHITE, weight=600, anchor='start', o=0)
    sc.text('t-a1', ax.X(1.18), ax.Y(d1_sq) - 14, f'a = 1 → {d1_sq:.0f}', size=13, color=WHITE, weight=600, anchor='start', o=0)
    sc.text('t-a2', ax.X(1.82), ax.Y(d2_sq) - 18, f'a = 2 → {d2_sq:.0f}', size=13, color=WHITE, weight=600, anchor='end', o=0)
    sc.text('t-min', ax.X(a_star), ax.Y(dmin) - 22, f'a* = {a_star:.1f} → {dmin:.1f}', size=13, color=TEAL, weight=700, o=0)

    sc.rect('bar', 18, 260, 364, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bt', 200, 260 + 17 + 5,
            bi('‖x − au‖₂² = ‖r‖₂² + (a − a*)²‖u‖₂²',
               '‖x − au‖₂² = ‖r‖₂² + (a − a*)²‖u‖₂²（处处不小于谷底）'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: show curve and a=0
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1},
        'dot': {'o': 1, 'fill': YELLOW},
        't-a0': {'o': 1, 'color': YELLOW},
    })
    sc.change(bi(f'Slide a point along the line as a multiple a of u, and plot its squared distance to x. At a = 0 it is {d0:.0f}.',
                 f'让点沿直线移动，取 u 的 a 倍，画出它到 x 的距离平方；a = 0 时是 {d0:.0f}。'), s1)

    # Step 2: slide to a=1
    sc.change(bi(f'Sliding to a = 1 drops the squared distance from {d0:.0f} down to {d1_sq:.0f}.',
                 f'把倍数推到 a = 1，平方距离从 {d0:.0f} 大幅降到 {d1_sq:.0f}。'), {
        'dot': {'cx': ax.X(1.0), 'cy': ax.Y(d1_sq), 'fill': YELLOW},
        't-a0': {'o': 0}, 't-a1': {'o': 1, 'color': YELLOW},
    })

    # Step 3: overshoot to a=2
    sc.change(bi(f'At a = 2 the squared distance is {d2_sq:.0f}—lower than at a = 1, yet already past the bottom of the bowl.',
                 f'继续推到 a = 2 时平方距离为 {d2_sq:.0f}，虽比 a = 1 更小，但已经滑过了碗底。'), {
        'dot': {'cx': ax.X(2.0), 'cy': ax.Y(d2_sq), 'fill': YELLOW},
        't-a1': {'o': 0}, 't-a2': {'o': 1, 'color': YELLOW},
    })

    # Step 4: settle at unique minimum a* = 1.6
    sc.change(bi(f'At a* = {a_star:.1f}, the right-angle point, the squared distance is lowest: {dmin:.1f}. Nothing is lower.',
                 f'a* = {a_star:.1f} 是直角垂足，平方距离最低，只有 {dmin:.1f}，别处都更大。'), {
        'dot': {'cx': ax.X(a_star), 'cy': ax.Y(dmin), 'fill': YELLOW},
        't-a2': {'o': 0}, 't-min': {'o': 1, 'color': YELLOW},
        'drop': {'o': 1, 'stroke': YELLOW}, 'base-r': {'o': 1}, 'lbl-r2': {'o': 1},
    })

    # Step 5: mark the (a - a*)^2 ||u||_2^2 gap in yellow + takeaway
    sc.change(bi('Squared distance = floor 0.2 + a square, never negative. So a* = 1.6 is lowest, no calculus. Other distances need a new proof.',
                 '平方距离 = 底值 0.2 + 一个永不为负的平方，所以 a* = 1.6 最低，无需微积分；换别的距离要另证。'), {
        'dot': {'fill': TEAL}, 't-min': {'color': TEAL}, 'drop': {'stroke': TEAL},
        'gap-line': {'o': 1, 'color': YELLOW}, 'gap-top': {'o': 1, 'fill': YELLOW}, 'gap-lbl': {'o': 1, 'color': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1, 'color': YELLOW},
    })

    return sc


for name, fn in [('drop-perpendicular', scene_drop_perpendicular),
                 ('distance-curve', scene_distance_curve)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
