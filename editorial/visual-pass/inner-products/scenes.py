import contextlib, io, json, math, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inner-products')

dot = ns['dot']
cosine = ns['cosine']
x_vec = ns['x']  # [1, 2]
y_vec = ns['y']  # [2, -1]

d_xy = dot(x_vec, y_vec)          # 0.0
c_xy = cosine(x_vec, y_vec)       # 0.0
d_xx = dot(x_vec, x_vec)          # 5.0
c_xx = cosine(x_vec, x_vec)       # 1.0
d_10 = dot(x_vec, [10, 20])       # 50.0
c_10 = cosine(x_vec, [10, 20])    # 1.0
d_neg = dot(x_vec, [-1, -2])      # -5.0
c_neg = cosine(x_vec, [-1, -2])   # -1.0
d_w = dot(x_vec, [4 * y_vec[0], y_vec[1]])  # 6.0
right_angle = round(math.degrees(math.acos(c_xy)))  # 90

OUT = R / 'public' / 'anim' / 'inner-products'
dims = {}


def scene_dot_vs_cosine():
    sc = Scene(bi('Dot product vs. cosine similarity', '点积与余弦相似度'), h=305)

    # Left: 2D plane showing x=(1,2) and a moving comparison vector v with equal=True
    ax = Axes(sc, 'ax', x=42, y=56, w=170, h=182,
              xlim=(-2.0, 2.8), ylim=(-2.4, 3.6),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_vec[0]), ax.Y(x_vec[1])
    py1, py2 = ax.X(y_vec[0]), ax.Y(y_vec[1])
    p10x, p10y = ax.X(1.6), ax.Y(3.2)  # schematic arrow in direction of 10x=(10,20)
    pnx, pny = ax.X(-1), ax.Y(-2)

    # Axis lines through 0
    sc.line('ax-x0', ax.X(-2.0), oy, ax.X(2.8), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-2.4), ox, ax.Y(3.6), color=DIM, sw=1.1, o=0)

    sc.arrow('vx', ox, oy, px, py, color=BLUE, sw=2.8, o=0)
    sc.text('lx', ax.X(-0.14), py - 4, f'x=({x_vec[0]},{x_vec[1]})', size=13, color=BLUE, weight=700, anchor='end', o=0)

    sc.arrow('vv', ox, oy, py1, py2, color=YELLOW, sw=2.6, o=0)
    sc.text('lv-y', py1 - 4, py2 + 18, f'v=({y_vec[0]},{y_vec[1]})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('lv-x', px + 8, py + 8, f'v=({x_vec[0]},{x_vec[1]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lv-10', 163, 50,
            bi('10x (not to scale)', '10x（未按比例）'),
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)
    sc.text('lv-neg', 88, 231, 'v=−x', size=13, color=YELLOW, weight=600, anchor='start', o=0)

    # Right: readout cards for dot(x, v) and cos(theta)
    sc.rect('c1-bg', 236, 62, 144, 68, fill='#172136', stroke=BLUE, sw=1.4, rx=8, o=0)
    sc.text('c1-h', 308, 82, bi('Dot product', '点积'), size=13, color=GREY, weight=600, o=0)
    sc.text('d-0', 308, 112, f'{d_xy:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('d-5', 308, 112, f'{d_xx:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('d-50', 308, 112, f'{d_10:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('d-neg', 308, 112, f'{d_neg:g}', size=22, color=YELLOW, weight=700, o=0)

    sc.rect('c2-bg', 236, 146, 144, 68, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.text('c2-h', 308, 166, bi('Cosine  cos θ', '余弦  cos θ'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-0', 308, 196, f'{c_xy:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('c-1', 308, 196, f'+{c_xx:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('c-neg', 308, 196, f'{c_neg:g}', size=22, color=YELLOW, weight=700, o=0)

    # Formula bar shown in step 5 ("dividing by both lengths")
    sc.rect('fm-bg', 216, 232, 172, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('fm-t', 302, 232 + 18 + 5, 'cos θ = x·v/(‖x‖‖v‖)', size=13, color=YELLOW, weight=700, o=0)

    # Step 1: orthogonal v = y = (2, -1) -> dot=0, cos=0
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'vx': {'o': 1}, 'lx': {'o': 1},
        'vv': {'o': 1}, 'lv-y': {'o': 1},
        'c1-bg': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1}, 'd-0': {'o': 1},
        'c2-bg': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1}, 'c-0': {'o': 1},
    })
    sc.change(bi(f'Start with x = (1, 2) and perpendicular v = y = (2, -1): both dot product ({d_xy:g}) and cosine ({c_xy:g}) are 0.',
                 f'先看 x = (1, 2) 与垂直的对比向量 v = y = (2, -1)：点积（{d_xy:g}）和余弦（{c_xy:g}）都是 0。'), s1)

    # Step 2: aligned v=(1,2) -> dot=5, cos=+1
    sc.change(bi(f'Align v with x at (1, 2): dot product is {d_xx:g} and cosine jumps to +{c_xx:g}.',
                 f'把 v 转到与 x 同向的 (1, 2)：点积变为 {d_xx:g}，余弦升到 +{c_xx:g}。'), {
        'vv': {'x2': px, 'y2': py, 'stroke': YELLOW},
        'lv-y': {'o': 0}, 'lv-x': {'o': 1},
        'd-0': {'o': 0}, 'd-5': {'o': 1},
        'c-0': {'o': 0}, 'c-1': {'o': 1},
    })

    # Step 3: scale 10x -> dot=50, cos still +1
    sc.change(bi(f'Scale v tenfold to (10, 20): dot product jumps 10× to {d_10:g}, while cosine stays fixed at +{c_10:g}.',
                 f'把 v 放大 10 倍到 (10, 20)：点积涨 10 倍到 {d_10:g}，余弦仍停在 +{c_10:g}。'), {
        'vv': {'x2': p10x, 'y2': p10y, 'stroke': YELLOW},
        'lv-x': {'o': 0}, 'lv-10': {'o': 1},
        'd-5': {'o': 0}, 'd-50': {'o': 1},
        'c1-bg': {'stroke': YELLOW}, 'c2-bg': {'stroke': TEAL}, 'c-1': {'fill': TEAL},
    })

    # Step 4: reverse to -x=(-1,-2) -> dot=-5, cos=-1
    sc.change(bi(f'Flip v to -x = (-1, -2): both signs invert, giving dot = {d_neg:g} and cosine = {c_neg:g}.',
                 f'把 v 反转成 -x = (-1, -2)：两者同时变号，点积为 {d_neg:g}、余弦为 {c_neg:g}。'), {
        'vv': {'x2': pnx, 'y2': pny, 'stroke': YELLOW},
        'lv-10': {'o': 0}, 'lv-neg': {'o': 1},
        'd-50': {'o': 0}, 'd-neg': {'o': 1},
        'c-1': {'o': 0}, 'c-neg': {'o': 1},
        'c1-bg': {'stroke': YELLOW}, 'c2-bg': {'stroke': YELLOW},
    })

    # Step 5: Takeaway — show dividing by both lengths on stage (keep v BLUE, not RED)
    sc.change(bi('Dot product mixes length and angle; dividing by both lengths isolates direction in [-1, 1].',
                 '点积混合了长度和夹角；除以两个长度后，余弦只保留 [-1, 1] 内的方向信息。'), {
        'vv': {'stroke': BLUE}, 'lv-neg': {'fill': BLUE},
        'c1-bg': {'stroke': BLUE}, 'd-neg': {'fill': GREY},
        'c2-bg': {'stroke': YELLOW}, 'c-neg': {'fill': YELLOW},
        'fm-bg': {'o': 1}, 'fm-t': {'o': 1},
    })

    return sc


def scene_weighted_orthogonality():
    sc = Scene(bi('Orthogonality depends on the inner product', '正交与否，取决于所选内积'), h=305)
    ax = Axes(sc, 'ax', x=48, y=50, w=316, h=148,
              xlim=(-0.4, 4.4), ylim=(-1.4, 2.4),
              xticks=[0, 1, 2, 3, 4], yticks=[-1, 0, 1, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(1), ax.Y(2)
    py1, py2 = ax.X(2), ax.Y(-1)
    # Rescaled by sqrt(4)=2 along x1, sqrt(1)=1 along x2
    pxw, pyw = ax.X(2), ax.Y(2)
    pyw1, pyw2 = ax.X(4), ax.Y(-1)

    # Axis lines through 0
    sc.line('ax-x0', ax.X(-0.4), oy, ax.X(4.4), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-1.4), ox, ax.Y(2.4), color=DIM, sw=1.1, o=0)

    # Right-angle marker at origin between (1,2) and (2,-1)
    u1 = (1 / math.sqrt(5) * 0.35, 2 / math.sqrt(5) * 0.35)
    u2 = (2 / math.sqrt(5) * 0.35, -1 / math.sqrt(5) * 0.35)
    ra_pts = [
        (ax.X(u1[0]), ax.Y(u1[1])),
        (ax.X(u1[0] + u2[0]), ax.Y(u1[1] + u2[1])),
        (ax.X(u2[0]), ax.Y(u2[1])),
    ]
    sc.polyline('ra-mark', ra_pts, color=YELLOW, sw=2.2, o=0)

    sc.arrow('vx', ox, oy, px, py, color=YELLOW, sw=2.8, o=0)
    sc.text('lx', px + 8, py - 8, f'x = ({x_vec[0]}, {x_vec[1]})', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.arrow('vy', ox, oy, py1, py2, color=YELLOW, sw=2.8, o=0)
    sc.text('ly', py1 + 8, py2 + 4, f'y = ({y_vec[0]}, {y_vec[1]})', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.text('lx-w', pxw + 8, pyw - 8, "x' = (2, 2)", size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('ly-w', ax.X(3.85), ax.Y(-0.32), "y' = (4, -1)", size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Two-row readout badge (clear of x1 axis label; keeps (1,1) result visible at the end)
    sc.rect('badge', 24, 240, 352, 48, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('b-std', 200, 259,
            bi(f'Weights (1,1): 1·2 + 2·(-1) = {d_xy:g} (90°)',
               f'权重 (1, 1)：1·2 + 2·(-1) = {d_xy:g}（90°）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('b-wgt', 200, 279,
            bi(f'Weights (4,1): 4·2 + 1·(−2) = {d_w:g} ≠ 0',
               f'权重 (4, 1)：4·2 + 1·(−2) = {d_w:g} ≠ 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: standard x=(1,2) and y=(2,-1)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'vx': {'o': 1}, 'lx': {'o': 1}, 'vy': {'o': 1}, 'ly': {'o': 1}})
    sc.change(bi(f'Plot x = ({x_vec[0]}, {x_vec[1]}) and y = ({y_vec[0]}, {y_vec[1]}) in ordinary Euclidean coordinates.',
                 f'在普通欧氏坐标下画出 x = ({x_vec[0]}, {x_vec[1]}) 与 y = ({y_vec[0]}, {y_vec[1]})。'), s1)

    # Step 2: standard dot product = 0 -> right angle (both x and y BLUE)
    sc.change(bi(f'Under weights (1, 1), their dot product is {d_xy:g}—the two vectors meet at 90°.',
                 f'在权重 (1, 1) 的普通点积下，内积为 {d_xy:g}，两向量正好成 90°。'), {
        'vx': {'stroke': BLUE}, 'lx': {'fill': BLUE},
        'vy': {'stroke': BLUE}, 'ly': {'fill': BLUE},
        'ra-mark': {'o': 1}, 'badge': {'o': 1}, 'b-std': {'o': 1},
    })

    # Step 3: give coordinate 1 weight 4 (stretches horizontal scale by √4 = 2)
    sc.change(bi('Give the first coordinate weight 4: in this geometry, horizontal lengths double (×√4 = 2).',
                 '把第一坐标权重改成 4：在这种几何里，水平尺度相当于拉长 √4 = 2 倍。'), {
        'ra-mark': {'o': 0}, 'badge': {'stroke': GREY}, 'b-std': {'fill': GREY, 'o': 0.7},
        'vx': {'x2': pxw, 'y2': pyw, 'stroke': YELLOW},
        'vy': {'x2': pyw1, 'y2': pyw2, 'stroke': YELLOW},
        'lx': {'o': 0}, 'ly': {'o': 0},
        'lx-w': {'o': 1}, 'ly-w': {'o': 1},
    })

    # Step 4: weighted inner product becomes 6 != 0 (keep b-std and ra-mark visible)
    sc.change(bi(f'The angle closes to an acute angle and the weighted inner product becomes {d_w:g}, not 0.',
                 f'夹角收窄成锐角，加权内积变成 {d_w:g} 而不是 0。'), {
        'vx': {'stroke': BLUE}, 'lx-w': {'fill': BLUE},
        'vy': {'stroke': BLUE}, 'ly-w': {'fill': BLUE},
        'b-wgt': {'o': 1},
        'badge': {'stroke': YELLOW},
    })

    return sc


for name, fn in [('dot-vs-cosine', scene_dot_vs_cosine), ('weighted-orthogonality', scene_weighted_orthogonality)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
