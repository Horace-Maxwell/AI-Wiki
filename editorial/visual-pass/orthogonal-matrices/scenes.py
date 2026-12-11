import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('orthogonal-matrices')

apply = ns['apply']
dot = ns['dot']
check_orthogonal = ns['check_orthogonal']
Q = ns['q']        # [[0., -1.], [1., 0.]]
x_v = ns['x']      # [3., 4.]
y_v = ns['y']      # [2., -1.]
qx = ns['qx']      # [-4., 3.]
qy = ns['qy']      # [1., 2.]
qtx = apply(list(zip(*Q)), qx)  # [3., 4.]

len_x = math.hypot(*x_v)
len_qx = math.hypot(*qx)
d_xy = dot(x_v, y_v)
d_qxy = dot(qx, qy)

R_mat = [[-1., 0.], [0., 1.]]
D_mat = [[2., 0.], [0., 1.]]
ok_q, err_q = check_orthogonal(Q)
ok_r, err_r = check_orthogonal(R_mat)
ok_d, err_d = check_orthogonal(D_mat)

BLUE2 = '#9bd0ff'
OUT = R / 'public' / 'anim' / 'orthogonal-matrices'
dims = {}


def scene_preserve_geometry():
    sc = Scene(bi('Orthogonal Q preserves length and angle', '正交矩阵 Q 保持长度与夹角'), h=312)
    ax = Axes(sc, 'ax', x=72, y=42, w=256, h=172,
              xlim=(-4.6, 4.6), ylim=(-1.6, 4.6),
              xticks=[-4, -2, 0, 2, 4], yticks=[-1, 0, 1, 2, 3, 4],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_v[0]), ax.Y(x_v[1])
    py1, py2 = ax.X(y_v[0]), ax.Y(y_v[1])
    pqx, pqy = ax.X(qx[0]), ax.Y(qx[1])
    pqy1, pqy2 = ax.X(qy[0]), ax.Y(qy[1])

    sc.line('ax-x0', ax.X(-4.6), oy, ax.X(4.6), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-1.6), ox, ax.Y(4.6), color=GREY, sw=1.2, o=0)

    # Moving vectors vx and vy
    sc.arrow('vx', ox, oy, px, py, color=YELLOW, sw=2.8, o=0)
    sc.text('lx', px + 8, py - 4, f'x=({x_v[0]:.0f},{x_v[1]:.0f})', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.arrow('vy', ox, oy, py1, py2, color=YELLOW, sw=2.6, o=0)
    sc.text('ly', py1 + 8, py2 + 4, f'y=({y_v[0]:.0f},{y_v[1]:.0f})', size=13, color=YELLOW, weight=600, anchor='start', o=0)

    # Ghost original x for reference
    sc.arrow('gx', ox, oy, px, py, color=BLUE, sw=1.6, dash='4 3', o=0)
    sc.text('lqx', pqx + 6, pqy - 16, f'Qx=({qx[0]:.0f},{qx[1]:.0f})', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('lqy', ax.X(-0.18), ax.Y(2.45), f'Qy=({qy[0]:.0f},{qy[1]:.0f})', size=13, color=YELLOW, weight=600, anchor='end', o=0)

    # Bottom readout strip (clear of ax-xl)
    sc.rect('bar', 24, 264, 352, 34, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('b1', 200, 264 + 17 + 5, f'‖x‖₂ = {len_x:.0f},   x·y = {d_xy:.0f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('b2', 200, 264 + 17 + 5, f'‖Qx‖₂ = {len_qx:.0f} = ‖x‖₂', size=13, color=YELLOW, weight=700, o=0)
    sc.text('b3', 200, 264 + 17 + 5, f'(Qx)·(Qy) = {d_qxy:.0f} = x·y', size=13, color=YELLOW, weight=700, o=0)
    sc.text('b4', 200, 264 + 17 + 5, f'Qᵀ(Qx) = ({qtx[0]:.0f}, {qtx[1]:.0f}) = x', size=13, color=YELLOW, weight=700, o=0)

    # Step 1: start with x and y
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'vx': {'o': 1}, 'lx': {'o': 1}, 'vy': {'o': 1}, 'ly': {'o': 1},
               'bar': {'o': 1}, 'b1': {'o': 1}})
    sc.change(bi(f'Start with x = ({x_v[0]:.0f}, {x_v[1]:.0f}) and y = ({y_v[0]:.0f}, {y_v[1]:.0f}): ‖x‖₂ = {len_x:.0f} and x·y = {d_xy:.0f}.',
                 f'从 x = ({x_v[0]:.0f}, {x_v[1]:.0f}) 与 y = ({y_v[0]:.0f}, {y_v[1]:.0f}) 出发：‖x‖₂ = {len_x:.0f}，内积 x·y = {d_xy:.0f}。'), s1)

    # Step 2: rotate x to Qx = (-4, 3)
    sc.change(bi(f'Quarter turn Q sends x to Qx = ({qx[0]:.0f}, {qx[1]:.0f}); its length stays {len_qx:.0f}.',
                 f'四分之一圈旋转 Q 把 x 送到 Qx = ({qx[0]:.0f}, {qx[1]:.0f})，长度仍为 {len_qx:.0f}。'), {
        'gx': {'o': 0.45}, 'vy': {'color': BLUE2}, 'ly': {'color': BLUE2},
        'vx': {'x2': pqx, 'y2': pqy, 'color': YELLOW},
        'lx': {'o': 0}, 'lqx': {'o': 1},
        'b1': {'o': 0}, 'b2': {'o': 1},
    })

    # Step 3: rotate y to Qy = (1, 2)
    sc.change(bi(f'Q rotates y to Qy = ({qy[0]:.0f}, {qy[1]:.0f}); the inner product stays (Qx)·(Qy) = {d_qxy:.0f}.',
                 f'Q 同时把 y 送到 Qy = ({qy[0]:.0f}, {qy[1]:.0f})，内积仍保持 (Qx)·(Qy) = {d_qxy:.0f}。'), {
        'vx': {'color': TEAL}, 'lqx': {'color': TEAL},
        'vy': {'x2': pqy1, 'y2': pqy2, 'color': YELLOW},
        'ly': {'o': 0}, 'lqy': {'o': 1},
        'b2': {'o': 0}, 'b3': {'o': 1},
    })

    # Step 4: Q^T undoes Q
    sc.change(bi(f'Applying Qᵀ rotates Qx back to ({qtx[0]:.0f}, {qtx[1]:.0f}) = x, because Q⁻¹ = Qᵀ.',
                 f'乘上 Qᵀ 就把 Qx 转回原位 ({qtx[0]:.0f}, {qtx[1]:.0f}) = x，因为 Q⁻¹ = Qᵀ。'), {
        'vy': {'color': TEAL, 'o': 0.5}, 'lqy': {'color': TEAL, 'o': 0.5},
        'vx': {'x2': px, 'y2': py, 'color': YELLOW},
        'lqx': {'o': 0}, 'lx': {'o': 1, 'color': YELLOW},
        'b3': {'o': 0}, 'b4': {'o': 1},
    })

    # Step 5: takeaway
    sc.change(bi('Orthogonal matrices change coordinates while preserving Euclidean lengths, inner products, and angles.',
                 '正交矩阵只更换坐标，完整保留欧氏长度、内积与夹角。'), {
        'vx': {'color': TEAL}, 'lx': {'color': TEAL}, 'b4': {'color': TEAL},
    })

    return sc


def scene_orthonormal_vs_stretch():
    sc = Scene(bi('Columns must be perpendicular and unit', '列垂直还不够：每列长度还必须为 1'), h=305)
    ax = Axes(sc, 'ax', x=42, y=58, w=196, h=148,
              xlim=(-1.5, 2.5), ylim=(-1.3, 1.7),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-1.5), oy, ax.X(2.5), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-1.3), ox, ax.Y(1.7), color=GREY, sw=1.2, o=0)

    # Unit circle reference
    cpts = [(ax.X(math.cos(a)), ax.Y(math.sin(a))) for a in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', cpts, color=DIM, sw=1.4, dash='4 3', o=0)

    # Two column vectors c1, c2 (animated across Q, R, D)
    sc.arrow('c1', ox, oy, ax.X(Q[0][0]), ax.Y(Q[1][0]), color=YELLOW, sw=2.8, o=0)
    sc.arrow('c2', ox, oy, ax.X(Q[0][1]), ax.Y(Q[1][1]), color=TEAL, sw=2.8, o=0)
    sc.text('lc1', ax.X(0.15), ax.Y(1.25), 'c₁', size=13, color=YELLOW, weight=700, o=0)
    sc.text('lc2', ax.X(-1.2), ax.Y(0.25), 'c₂', size=13, color=TEAL, weight=700, o=0)

    # Right panel: Gram check card (wide enough for "Not orthogonal ✗")
    sc.rect('card', 252, 62, 134, 146, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.text('chdr', 319, 84, bi('Check QᵀQ = I', '检验 QᵀQ = I'), size=13, color=GREY, weight=700, o=0)
    sc.text('m-q', 319, 114, bi('Rotation Q', '旋转 Q'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('m-r', 319, 114, bi('Reflection', '反射'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('m-d', 319, 114, bi('Stretch (2, 1)', '拉伸 (2, 1)'), size=13, color=YELLOW, weight=700, o=0)

    sc.text('e-q', 319, 146, f'err = {err_q:.0f}', size=14, color=TEAL, weight=700, o=0)
    sc.text('e-r', 319, 146, f'err = {err_r:.0f}', size=14, color=TEAL, weight=700, o=0)
    sc.text('e-d', 319, 146, f'err = {err_d:.0f}', size=14, color=RED, weight=700, o=0)

    sc.text('s-ok', 319, 180, bi('Orthogonal ✓', '正交矩阵 ✓'), size=13, color=TEAL, weight=700, o=0)
    sc.text('s-no', 319, 180, bi('Not orthogonal ✗', '非正交 ✗'), size=13, color=RED, weight=700, o=0)

    # Step 1: Plot unit circle and Rotation Q's two columns
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'ucirc': {'o': 1},
               'c1': {'o': 1}, 'c2': {'o': 1}, 'lc1': {'o': 1}, 'lc2': {'o': 1}})
    sc.change(bi('Plot the columns of rotation Q: c₁ = (0, 1) and c₂ = (−1, 0) sit at 90° on the unit circle.',
                 '先画出旋转矩阵 Q 的两列：c₁ = (0, 1) 与 c₂ = (−1, 0) 彼此垂直，端点都在单位圆上。'), s1)

    # Step 2: Gram check for Rotation Q
    sc.change(bi(f'Check QᵀQ = I: because both columns are perpendicular unit vectors, the error is {err_q:.0f}.',
                 f'检验 QᵀQ = I：两列垂直且长度为 1，误差为 {err_q:.0f}，所以 Q 是正交矩阵。'), {
        'card': {'o': 1}, 'chdr': {'o': 1}, 'm-q': {'o': 1}, 'e-q': {'o': 1}, 's-ok': {'o': 1},
    })

    # Step 3: Reflection diag(-1, 1)
    sc.change(bi(f'Reflection diag(-1, 1) flips orientation, yet columns stay unit and perpendicular (err = {err_r:.0f}).',
                 f'反射 diag(-1, 1) 反转朝向，但两列仍垂直且长度为 1（误差 = {err_r:.0f}）。'), {
        'c1': {'x2': ax.X(R_mat[0][0]), 'y2': ax.Y(R_mat[1][0]), 'color': YELLOW},
        'c2': {'x2': ax.X(R_mat[0][1]), 'y2': ax.Y(R_mat[1][1]), 'color': TEAL},
        'lc1': {'x': ax.X(-1.15), 'y': ax.Y(-0.28)},
        'lc2': {'x': ax.X(0.25), 'y': ax.Y(1.25)},
        'm-q': {'o': 0}, 'e-q': {'o': 0},
        'm-r': {'o': 1}, 'e-r': {'o': 1},
    })

    # Step 4: Stretch diag(2, 1) fails
    sc.change(bi(f'diag(2, 1) keeps perpendicular columns, but column 1 stretches past the unit circle (err = {err_d:.0f}).',
                 f'diag(2, 1) 两列虽垂直，但第一列伸出单位圆、长度为 2（误差 = {err_d:.0f}）。'), {
        'c1': {'x2': ax.X(D_mat[0][0]), 'y2': ax.Y(D_mat[1][0]), 'color': YELLOW},
        'c2': {'x2': ax.X(D_mat[0][1]), 'y2': ax.Y(D_mat[1][1]), 'color': BLUE},
        'lc1': {'x': ax.X(2.0), 'y': ax.Y(-0.28), 'color': YELLOW},
        'lc2': {'x': ax.X(0.25), 'y': ax.Y(1.25), 'color': BLUE},
        'm-r': {'o': 0}, 'e-r': {'o': 0}, 's-ok': {'o': 0},
        'm-d': {'o': 1}, 'e-d': {'o': 1}, 's-no': {'o': 1},
        'card': {'stroke': RED},
    })

    # Step 5: Takeaway
    sc.change(bi('An orthogonal matrix requires orthonormal columns: perpendicular to each other and length 1.',
                 '正交矩阵要求列向量标准正交：既要彼此垂直，也要每列长度为 1。'), {
        'c1': {'color': RED}, 'lc1': {'color': RED},
    })

    return sc


for name, fn in [('preserve-geometry', scene_preserve_geometry), ('orthonormal-vs-stretch', scene_orthonormal_vs_stretch)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
