import json, math, sys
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
    sc = Scene(bi('Dot product vs. direction-only cosine',
                  '点积既看长度又看方向，余弦只看方向'), h=305)

    ax = Axes(sc, 'ax', x=42, y=56, w=164, h=182,
              xlim=(-2.0, 2.8), ylim=(-2.4, 3.6),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_vec[0]), ax.Y(x_vec[1])
    py1, py2 = ax.X(y_vec[0]), ax.Y(y_vec[1])
    p10x, p10y = ax.X(1.6), ax.Y(3.2)
    pnx, pny = ax.X(-1), ax.Y(-2)

    sc.line('ax-x0', ax.X(-2.0), oy, ax.X(2.8), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-2.4), ox, ax.Y(3.6), color=DIM, sw=1.1, o=0)

    sc.arrow('vx', ox, oy, px, py, color=BLUE, sw=2.8, o=0)
    sc.text('lx', ax.X(-0.14), py - 4, f'x=({x_vec[0]},{x_vec[1]})', size=13, color=BLUE, weight=700, anchor='end', o=0)

    sc.arrow('vv', ox, oy, py1, py2, color=YELLOW, sw=2.6, o=0)
    sc.text('lv-y', py1 - 4, py2 + 18, f'v=({y_vec[0]},{y_vec[1]})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('lv-x', px + 8, py + 8, f'v=({x_vec[0]},{x_vec[1]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lv-10', 160, 50,
            bi('10× x (off scale)', '10 倍 x（示意）'),
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)
    sc.text('lv-neg', 90, 200, 'v=−x', size=13, color=YELLOW, weight=600, anchor='end', o=0)

    # Right: readout cards for dot(x, v) and cosine
    sc.rect('c1-bg', 236, 62, 148, 68, fill='#172136', stroke=BLUE, sw=1.4, rx=8, o=0)
    sc.text('c1-h', 310, 82, bi('Dot product', '点积（含长度）'), size=13, color=GREY, weight=600, o=0)
    sc.text('d-0', 310, 112, f'{d_xy:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('d-5', 310, 112, f'{d_xx:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('d-50', 310, 112, f'{d_10:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('d-neg', 310, 112, f'{d_neg:g}', size=22, color=YELLOW, weight=700, o=0)

    sc.rect('c2-bg', 236, 146, 148, 68, fill='#172136', stroke=TEAL, sw=1.4, rx=8, o=0)
    sc.text('c2-h', 310, 166, bi('Cosine (direction)', '余弦（纯方向）'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-0', 310, 196, f'{c_xy:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('c-1', 310, 196, f'+{c_xx:g}', size=22, color=YELLOW, weight=700, o=0)
    sc.text('c-neg', 310, 196, f'{c_neg:g}', size=22, color=YELLOW, weight=700, o=0)

    # Takeaway bar shown in step 5
    sc.rect('fm-bg', 206, 232, 182, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('fm-t', 297, 232 + 18 + 5,
            bi('dot ÷ both arrow lengths', '点积 ÷ 两个箭头的长度'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: orthogonal v = y = (2, -1) -> dot=0, cos=0
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'vx': {'o': 1}, 'lx': {'o': 1},
        'vv': {'o': 1, 'stroke': YELLOW}, 'lv-y': {'o': 1, 'fill': YELLOW},
        'c1-bg': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1}, 'd-0': {'o': 1, 'fill': YELLOW},
        'c2-bg': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1}, 'c-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this made-up pair, x = (1, 2) and v = (2, −1) meet at a right angle, so their dot product and cosine are both zero.',
                 '在这组虚构箭头里，x = (1, 2) 与 v = (2, −1) 成直角，因此它们的点积和余弦都是零。'), s1)

    # Step 2: aligned v=(1,2) -> dot=5, cos=+1
    sc.change(bi(f'Turn v to point the same way as x, at (1, 2): the dot product becomes {d_xx:g}, and the cosine reaches +{c_xx:g}.',
                 f'把 v 转到与 x 完全同向的 (1, 2)：点积变为 {d_xx:g}，余弦升到 +{c_xx:g}。'), {
        'vv': {'x2': px, 'y2': py, 'stroke': YELLOW},
        'lv-y': {'o': 0}, 'lv-x': {'o': 1, 'fill': YELLOW},
        'd-0': {'o': 0}, 'd-5': {'o': 1, 'fill': YELLOW},
        'c-0': {'o': 0}, 'c-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: scale 10x -> dot=50, cos still +1
    sc.change(bi(f'Stretch v tenfold to (10, 20): the dot product jumps to {d_10:g}, while the cosine stays at +{c_10:g} because direction did not change.',
                 f'把 v 拉长到 (10, 20)：点积涨到 {d_10:g}，而因为方向没变，余弦依然停在 +{c_10:g}。'), {
        'vv': {'x2': p10x, 'y2': p10y, 'stroke': YELLOW},
        'lv-x': {'o': 0}, 'lv-10': {'o': 1, 'fill': YELLOW},
        'd-5': {'o': 0}, 'd-50': {'o': 1, 'fill': YELLOW},
        'c1-bg': {'stroke': YELLOW}, 'c2-bg': {'stroke': TEAL}, 'c-1': {'fill': TEAL},
    })

    # Step 4: reverse to -x=(-1,-2) -> dot=-5, cos=-1
    sc.change(bi(f'Flip v to the opposite direction (−1, −2): both flip sign, giving dot product {d_neg:g} and cosine {c_neg:g}.',
                 f'把 v 倒转到相反方向 (−1, −2)：两者同时变号，点积为 {d_neg:g}，余弦为 {c_neg:g}。'), {
        'vv': {'x2': pnx, 'y2': pny, 'stroke': YELLOW},
        'lv-10': {'o': 0}, 'lv-neg': {'o': 1, 'fill': YELLOW},
        'd-50': {'o': 0}, 'd-neg': {'o': 1, 'fill': YELLOW},
        'c-1': {'o': 0}, 'c-neg': {'o': 1, 'fill': YELLOW},
        'c1-bg': {'stroke': YELLOW}, 'c2-bg': {'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, the dot product blends length with angle; dividing by both arrow lengths leaves direction between −1 and +1.',
                 '在这个小例子里，点积把长度和夹角混在一起；除以两个箭头长度后，余弦只在 −1 到 +1 间比较方向。'), {
        'vv': {'stroke': BLUE}, 'lv-neg': {'fill': BLUE},
        'c1-bg': {'stroke': BLUE}, 'd-neg': {'fill': WHITE},
        'c2-bg': {'stroke': TEAL}, 'c-neg': {'fill': TEAL},
        'fm-bg': {'o': 1}, 'fm-t': {'o': 1},
    })

    return sc


def scene_weighted_orthogonality():
    sc = Scene(bi('Stretching an axis changes what meets at 90°',
                  '拉长一条坐标轴，原本的直角就不再垂直'), h=305)
    ax = Axes(sc, 'ax', x=48, y=50, w=316, h=148,
              xlim=(-0.4, 4.4), ylim=(-1.4, 2.4),
              xticks=[0, 1, 2, 3, 4], yticks=[-1, 0, 1, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(1), ax.Y(2)
    py1, py2 = ax.X(2), ax.Y(-1)
    pxw, pyw = ax.X(2), ax.Y(2)
    pyw1, pyw2 = ax.X(4), ax.Y(-1)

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

    sc.arrow('vx', ox, oy, px, py, color=BLUE, sw=2.8, o=0)
    sc.text('lx', px + 8, py - 8, f'x = ({x_vec[0]}, {x_vec[1]})', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.arrow('vy', ox, oy, py1, py2, color=TEAL, sw=2.8, o=0)
    sc.text('ly', py1 + 8, py2 + 4, f'y = ({y_vec[0]}, {y_vec[1]})', size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.text('lx-w', pxw + 8, pyw - 8, "x' = (2, 2)", size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('ly-w', ax.X(3.85), ax.Y(-0.32), "y' = (4, −1)", size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Two-row readout badge
    sc.rect('badge', 20, 240, 360, 48, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('b-std', 200, 259,
            bi(f'Equal axes (1, 1): product = {d_xy:g} (90°)',
               f'等权轴 (1, 1)：内积 = {d_xy:g}（成 90°）'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('b-wgt', 200, 279,
            bi(f'Axis weights (4, 1): product = {d_w:g} (not 90°)',
               f'加权轴 (4, 1)：内积 = {d_w:g}（不再成 90°）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: standard x=(1,2) and y=(2,-1)
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'vx': {'o': 1, 'stroke': YELLOW}, 'lx': {'o': 1, 'fill': YELLOW},
        'vy': {'o': 1, 'stroke': YELLOW}, 'ly': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up pair, plot arrows x = ({x_vec[0]}, {x_vec[1]}) and y = ({y_vec[0]}, {y_vec[1]}) on an ordinary square grid.',
                 f'在这组虚构例子里，先在普通方格坐标下画出箭头 x = ({x_vec[0]}, {x_vec[1]}) 与 y = ({y_vec[0]}, {y_vec[1]})。'), s1)

    # Step 2: standard dot product = 0 -> right angle
    sc.change(bi(f'With equal axis weights (1, 1), multiplying matching coordinates and adding gives {d_xy:g}—the arrows meet at 90°.',
                 f'在两轴等权重 (1, 1) 下，对应坐标相乘再相加得 {d_xy:g}，两个箭头正好成 90° 直角。'), {
        'vx': {'stroke': BLUE}, 'lx': {'fill': BLUE},
        'vy': {'stroke': PURPLE}, 'ly': {'fill': PURPLE},
        'ra-mark': {'o': 1, 'stroke': YELLOW},
        'badge': {'o': 1, 'stroke': YELLOW}, 'b-std': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: give coordinate 1 weight 4 (stretches horizontal scale by 2)
    sc.change(bi('Now give the horizontal axis weight 4 instead of 1: horizontal distances stretch to twice their old width.',
                 '现在把横轴权重从 1 改成 4：在新的几何尺度下，横向距离相当于拉长到原来的 2 倍。'), {
        'ra-mark': {'o': 0}, 'badge': {'stroke': GREY}, 'b-std': {'fill': GREY},
        'vx': {'x2': pxw, 'y2': pyw, 'stroke': YELLOW},
        'vy': {'x2': pyw1, 'y2': pyw2, 'stroke': YELLOW},
        'lx': {'o': 0}, 'ly': {'o': 0},
        'lx-w': {'o': 1, 'fill': YELLOW}, 'ly-w': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'In this small example, stretching one axis closes the angle and makes the weighted product {d_w:g}: "perpendicular" depends on axis weights.',
                 f'在这个小例子里，拉长横轴让夹角变尖、加权内积变成 {d_w:g}：是否“垂直”取决于所选的坐标尺度。'), {
        'vx': {'stroke': BLUE}, 'lx-w': {'fill': BLUE},
        'vy': {'stroke': PURPLE}, 'ly-w': {'fill': PURPLE},
        'b-wgt': {'o': 1},
        'badge': {'stroke': YELLOW},
    })

    return sc


for name, fn in [('dot-vs-cosine', scene_dot_vs_cosine), ('weighted-orthogonality', scene_weighted_orthogonality)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
