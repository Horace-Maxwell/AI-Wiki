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
ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'orthogonal-matrices'
dims = {}


def scene_preserve_geometry():
    sc = Scene(bi('Quarter turn keeps lengths and angles',
                  '四分之一圈旋转保持长度与夹角不变'), h=312)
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

    sc.arrow('vx', ox, oy, px, py, color=BLUE, sw=2.8, o=0)
    sc.text('lx', px + 8, py - 4, f'x = ({x_v[0]:.0f}, {x_v[1]:.0f})', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.arrow('vy', ox, oy, py1, py2, color=BLUE2, sw=2.6, o=0)
    sc.text('ly', py1 + 8, py2 + 4, f'y = ({y_v[0]:.0f}, {y_v[1]:.0f})', size=13, color=BLUE2, weight=600, anchor='start', o=0)

    sc.arrow('gx', ox, oy, px, py, color=BLUE, sw=1.6, dash='4 3', o=0)
    sc.text('lqx', pqx + 6, pqy - 16, f'Qx = ({qx[0]:.0f}, {qx[1]:.0f})', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('lqy', ax.X(-0.18), ax.Y(2.45), f'Qy = ({qy[0]:.0f}, {qy[1]:.0f})', size=13, color=TEAL, weight=600, anchor='end', o=0)

    sc.rect('bar', 20, 264, 360, 34, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('b1', 200, 264 + 17 + 5, f'‖x‖₂ = {len_x:.0f},   x · y = {d_xy:.0f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('b2', 200, 264 + 17 + 5, f'‖Qx‖₂ = {len_qx:.0f} = ‖x‖₂', size=13, color=WHITE, weight=700, o=0)
    sc.text('b3', 200, 264 + 17 + 5, f'(Qx) · (Qy) = {d_qxy:.0f} = x · y', size=13, color=WHITE, weight=700, o=0)
    sc.text('b4', 200, 264 + 17 + 5, f'Qᵀ(Qx) = ({qtx[0]:.0f}, {qtx[1]:.0f}) = x', size=13, color=TEAL, weight=700, o=0)

    # Step 1: start with x and y
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'vx': {'o': 1, 'color': YELLOW}, 'lx': {'o': 1, 'color': YELLOW},
        'vy': {'o': 1, 'color': YELLOW}, 'ly': {'o': 1, 'color': YELLOW},
        'bar': {'o': 1}, 'b1': {'o': 1, 'color': YELLOW},
    })
    sc.change(bi(f'In this made-up pair of arrows, x = ({x_v[0]:.0f}, {x_v[1]:.0f}) has length {len_x:.0f}, and its dot product with y is {d_xy:.0f}.',
                 f'在这对虚构箭头里，x = ({x_v[0]:.0f}, {x_v[1]:.0f}) 的长度为 {len_x:.0f}，它与 y 的点积（方向对齐度）为 {d_xy:.0f}。'), s1)

    # Step 2: rotate x to Qx = (-4, 3)
    sc.change(bi(f'Counterclockwise quarter-turn matrix Q swings x to Qx = ({qx[0]:.0f}, {qx[1]:.0f}) while keeping its length at {len_qx:.0f}.',
                 f'逆时针转四分之一圈的矩阵 Q 把 x 旋到 Qx = ({qx[0]:.0f}, {qx[1]:.0f})，长度依然保持 {len_qx:.0f}。'), {
        'gx': {'o': 0.45}, 'vy': {'color': BLUE2}, 'ly': {'color': BLUE2},
        'vx': {'x2': pqx, 'y2': pqy, 'color': YELLOW},
        'lx': {'o': 0}, 'lqx': {'o': 1, 'color': YELLOW},
        'b1': {'o': 0}, 'b2': {'o': 1, 'color': YELLOW},
    })

    # Step 3: rotate y to Qy = (1, 2)
    sc.change(bi(f'Applying the same turn Q sends y to Qy = ({qy[0]:.0f}, {qy[1]:.0f}), leaving the dot product unchanged at {d_qxy:.0f} (same angle).',
                 f'同一个旋转 Q 把 y 旋到 Qy = ({qy[0]:.0f}, {qy[1]:.0f})，两箭头的点积仍为 {d_qxy:.0f}，夹角丝毫未变。'), {
        'vx': {'color': TEAL}, 'lqx': {'color': TEAL},
        'vy': {'x2': pqy1, 'y2': pqy2, 'color': YELLOW},
        'ly': {'o': 0}, 'lqy': {'o': 1, 'color': YELLOW},
        'b2': {'o': 0}, 'b3': {'o': 1, 'color': YELLOW},
    })

    # Step 4: Q^T undoes Q
    sc.change(bi(f'Multiplying by transpose Qᵀ (rows and columns swapped) turns Qx straight back to ({qtx[0]:.0f}, {qtx[1]:.0f}) without solving equations.',
                 f'乘上行列互换的转置矩阵 Qᵀ，就能不用解方程直接把 Qx 转回原位 ({qtx[0]:.0f}, {qtx[1]:.0f})。'), {
        'vy': {'color': TEAL, 'o': 0.5}, 'lqy': {'color': TEAL, 'o': 0.5},
        'vx': {'x2': px, 'y2': py, 'color': YELLOW},
        'lqx': {'o': 0}, 'lx': {'o': 1, 'color': YELLOW},
        'b3': {'o': 0}, 'b4': {'o': 1, 'color': YELLOW},
    })

    # Step 5: takeaway
    sc.change(bi('Square orthogonal matrices rotate or flip coordinates without stretching lengths or angles, unlike dropping a coordinate.',
                 '方形正交矩阵只旋转或翻转坐标，不拉伸长度也不改变夹角；而丢弃坐标的投影则会损失分量。'), {
        'vx': {'color': TEAL}, 'lx': {'color': TEAL}, 'b4': {'color': YELLOW},
    })

    return sc


def scene_orthonormal_vs_stretch():
    sc = Scene(bi('Columns need right angles and length 1',
                  '正交矩阵的两列：既要垂直，长度也须为 1'), h=305)
    ax = Axes(sc, 'ax', x=42, y=58, w=196, h=148,
              xlim=(-1.5, 2.5), ylim=(-1.3, 1.7),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-1.5), oy, ax.X(2.5), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-1.3), ox, ax.Y(1.7), color=GREY, sw=1.2, o=0)

    cpts = [(ax.X(math.cos(a)), ax.Y(math.sin(a))) for a in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', cpts, color=DIM, sw=1.4, dash='4 3', o=0)

    sc.arrow('c1', ox, oy, ax.X(Q[0][0]), ax.Y(Q[1][0]), color=BLUE, sw=2.8, o=0)
    sc.arrow('c2', ox, oy, ax.X(Q[0][1]), ax.Y(Q[1][1]), color=TEAL, sw=2.8, o=0)
    sc.text('lc1', ax.X(0.18), ax.Y(1.25), 'c₁', size=13, color=BLUE, weight=700, o=0)
    sc.text('lc2', ax.X(-1.2), ax.Y(0.25), 'c₂', size=13, color=TEAL, weight=700, o=0)

    sc.rect('card', 252, 62, 134, 146, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.text('chdr', 319, 84, bi('Check QᵀQ = I', '检验 QᵀQ = I'), size=13, color=GREY, weight=700, o=0)
    sc.text('m-q', 319, 114, bi('Quarter turn Q', '旋转矩阵 Q'), size=13, color=WHITE, weight=700, o=0)
    sc.text('m-r', 319, 114, bi('Mirror flip', '镜像翻转'), size=13, color=WHITE, weight=700, o=0)
    sc.text('m-d', 319, 114, bi('Stretch (2, 1)', '横向拉长 (2, 1)'), size=13, color=WHITE, weight=700, o=0)

    sc.text('e-q', 319, 146, bi(f'error = {err_q:.0f}', f'误差 = {err_q:.0f}'), size=14, color=TEAL, weight=700, o=0)
    sc.text('e-r', 319, 146, bi(f'error = {err_r:.0f}', f'误差 = {err_r:.0f}'), size=14, color=TEAL, weight=700, o=0)
    sc.text('e-d', 319, 146, bi(f'error = {err_d:.0f}', f'误差 = {err_d:.0f}'), size=14, color=ORANGE, weight=700, o=0)

    sc.text('s-ok', 319, 180, bi('Orthogonal ✓', '正交矩阵 ✓'), size=13, color=TEAL, weight=700, o=0)
    sc.text('s-no', 319, 180, bi('Not orthogonal ✗', '非正交矩阵 ✗'), size=13, color=ORANGE, weight=700, o=0)

    # Step 1: Plot unit circle and Rotation Q's two columns
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'ucirc': {'o': 1},
        'c1': {'o': 1, 'color': YELLOW}, 'c2': {'o': 1},
        'lc1': {'o': 1, 'color': YELLOW}, 'lc2': {'o': 1},
    })
    sc.change(bi('For quarter-turn Q, columns c₁ = (0, 1) and c₂ = (−1, 0) meet at a right angle and both land on the unit circle.',
                 '四分之一圈旋转 Q 的两列 c₁ = (0, 1) 与 c₂ = (−1, 0) 成直角，且箭头尖端都落在单位圆上。'), s1)

    # Step 2: Gram check for Rotation Q
    sc.change(bi(f'Testing QᵀQ = I checks all column dot products at once: perpendicular length-1 columns give error {err_q:.0f}.',
                 f'检验 QᵀQ = I 相当于同时核对各列长度与夹角：两列垂直且长度为 1，误差为 {err_q:.0f}。'), {
        'c1': {'color': BLUE}, 'lc1': {'color': BLUE},
        'card': {'o': 1}, 'chdr': {'o': 1},
        'm-q': {'o': 1, 'color': YELLOW}, 'e-q': {'o': 1, 'color': YELLOW}, 's-ok': {'o': 1},
    })

    # Step 3: Mirror reflection
    sc.change(bi(f'Flipping column one left to (−1, 0) mirrors the plane, yet both columns stay perpendicular on the unit circle (error {err_r:.0f}).',
                 f'把第一列向左翻成 (−1, 0) 会造成镜像翻转，但两列依旧垂直且留在单位圆上（误差 {err_r:.0f}）。'), {
        'c1': {'x2': ax.X(R_mat[0][0]), 'y2': ax.Y(R_mat[1][0]), 'color': YELLOW},
        'c2': {'x2': ax.X(R_mat[0][1]), 'y2': ax.Y(R_mat[1][1]), 'color': TEAL},
        'lc1': {'x': ax.X(-1.15), 'y': ax.Y(-0.28), 'color': YELLOW},
        'lc2': {'x': ax.X(0.25), 'y': ax.Y(1.25)},
        'm-q': {'o': 0}, 'e-q': {'o': 0},
        'm-r': {'o': 1, 'color': YELLOW}, 'e-r': {'o': 1},
    })

    # Step 4: Stretch (2, 1) fails
    sc.change(bi(f'Stretching column one out to (2, 0) keeps the right angle, yet its length becomes 2 and QᵀQ = I fails with error {err_d:.0f}.',
                 f'若把第一列拉长到 (2, 0)，虽然直角没变，但列长度变成 2，检验 QᵀQ = I 失败（误差 {err_d:.0f}）。'), {
        'c1': {'x2': ax.X(D_mat[0][0]), 'y2': ax.Y(D_mat[1][0]), 'color': YELLOW},
        'c2': {'x2': ax.X(D_mat[0][1]), 'y2': ax.Y(D_mat[1][1]), 'color': BLUE},
        'lc1': {'x': ax.X(2.0), 'y': ax.Y(-0.28), 'color': YELLOW},
        'lc2': {'x': ax.X(0.25), 'y': ax.Y(1.25), 'color': BLUE},
        'm-r': {'o': 0}, 'e-r': {'o': 0}, 's-ok': {'o': 0},
        'm-d': {'o': 1, 'color': YELLOW}, 'e-d': {'o': 1, 'color': YELLOW}, 's-no': {'o': 1},
        'card': {'stroke': ORANGE},
    })

    # Step 5: Takeaway
    sc.change(bi('In these 2×2 checks, right angles alone are not enough: a square orthogonal matrix needs perpendicular columns of length 1.',
                 '在这组 2×2 检验里，光有列与列垂直还不够：方形正交矩阵要求每列彼此垂直且长度都等于 1。'), {
        'c1': {'color': ORANGE}, 'lc1': {'color': ORANGE},
        'm-d': {'color': WHITE}, 'e-d': {'color': ORANGE},
    })

    return sc


for name, fn in [('preserve-geometry', scene_preserve_geometry),
                 ('orthonormal-vs-stretch', scene_orthonormal_vs_stretch)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
