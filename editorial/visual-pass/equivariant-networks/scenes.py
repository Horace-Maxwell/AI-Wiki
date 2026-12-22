import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('equivariant-networks')
layer = ns['layer']
x, h = ns['example']()
y, _ = layer(x, h)

angle = 0.7
q = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
x_rot = x @ q.T
y_rot_act, _ = layer(x_rot, h)
y_rot_exp = y @ q.T
err_rot = float(np.max(np.abs(y_rot_act - y_rot_exp)))   # ~1e-16

x_sc = 2.0 * x
y_sc_act, _ = layer(x_sc, h)
y_sc_exp = 2.0 * y
err_sc = float(np.max(np.abs(y_sc_act - y_sc_exp)))      # 0.187485997

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'equivariant-networks'
dims = {}


def scene_rotate_vs_scale():
    sc = Scene(bi('Turning carries through, resizing does not',
                  '旋转能照样传到输出，缩放却不行'), h=296)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('triangle in, moved triangle out',
                                '输入三角形 → 输出三角形'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Equal-aspect axes on left (x=36..222, y=46..222)
    ax = Axes(sc, 'ax', x=36, y=46, w=186, h=176,
              xlim=(-1.8, 2.6), ylim=(-0.6, 4.4),
              xticks=[-1, 0, 1, 2], yticks=[0, 2, 4],
              equal=True, shown=False)

    # Triangle polylines (closed: 0->1->2->0)
    def tri(pts):
        return ax.pts([pts[0, 0], pts[1, 0], pts[2, 0], pts[0, 0]],
                      [pts[0, 1], pts[1, 1], pts[2, 1], pts[0, 1]])

    # Expected (transformed output) triangle in dashed teal, actual layer output in solid
    sc.polyline('tri-in', tri(x), color=BLUE, sw=1.8, dash='3 3', o=0)
    sc.polyline('tri-exp', tri(y), color=TEAL, sw=2.4, dash='4 3', o=0)
    sc.polyline('tri-act', tri(y), color=YELLOW, sw=2.6, o=0)

    for i in range(3):
        sc.circle(f'pt-{i}', ax.X(y[i, 0]), ax.Y(y[i, 1]), 4.5, fill=YELLOW, o=0)

    # Right summary card (x=242..384)
    sc.rect('card', 242, 48, 142, 188, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-h', 313, 76, bi('test', '检验'), size=13, fill=GREY, weight=700, o=0)
    sc.text('c-m', 313, 108, bi('original', '原始输入'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-e', 313, 146, bi('max diff: 0.00', '最大差：0.00'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('c-s', 313, 182, bi('start', '起点'), size=13, fill=GREY, weight=700, o=0)
    sc.text('c-l', 313, 218, bi('teal dashes: ideal', '青色虚线：理想'), size=13, fill=TEAL, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 256, 364, 28, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 275, bi('Turning keeps distances; resizing changes them',
                                 '旋转不改变点间距离，缩放会改变'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Original triangle input -> output y
    s1 = ax.show(1)
    s1.update({
        'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
        'tri-in': {'o': 1}, 'tri-act': {'o': 1},
        'card': {'o': 1, 'stroke': YELLOW},
        'c-h': {'o': 1}, 'c-m': {'o': 1, 'fill': YELLOW}, 'c-e': {'o': 1}, 'c-s': {'o': 1}, 'c-l': {'o': 1},
    })
    for i in range(3):
        s1[f'pt-{i}'] = {'o': 1}
    sc.change(bi('A network layer takes a triangle (dashed blue) and moves its points (solid), based partly on their distances.',
                 '网络的一层接收一个三角形（蓝色虚线），移动它的各点（实线）；移动多少部分取决于点间距离。'), s1)

    # Step 2: Rotate input by 0.7 rad -> actual output lands right on rotated output (diff = 0.000)
    s2 = {
        'htxt': {'text': bi('turn input 0.7 rad → output matches ✓', '输入旋转 0.7 弧度 → 输出吻合 ✓'), 'fill': YELLOW},
        'tri-in': {'points': pts_str(tri(x_rot))},
        'tri-exp': {'o': 1, 'points': pts_str(tri(y_rot_exp))},
        'tri-act': {'points': pts_str(tri(y_rot_act)), 'stroke': YELLOW},
        'c-m': {'text': bi('rotate 0.7 rad', '旋转 0.7 弧度'), 'fill': YELLOW},
        'c-e': {'text': bi(f'diff: {err_rot:.2f}', f'误差：{err_rot:.2f}'), 'fill': YELLOW},
        'c-s': {'text': bi('turns too ✓', '同步旋转 ✓'), 'fill': TEAL},
    }
    for i in range(3):
        s2[f'pt-{i}'] = {'cx': ax.X(y_rot_act[i, 0]), 'cy': ax.Y(y_rot_act[i, 1]), 'fill': YELLOW}
    sc.change(bi('Turn the input first, by 0.7 radians. The distances stay the same, and the output turns the same way.',
                 '先把输入旋转 0.7 弧度。点间距离不变，输出也跟着同样旋转。'), s2)

    # Step 3: Double scale (2x) -> squared distances quadruple -> actual misses 2*y by 0.19!
    s3 = {
        'htxt': {'text': bi('double input → 0.19 off the ideal ✗', '输入放大 2 倍 → 偏离理想 0.19 ✗'), 'fill': YELLOW},
        'tri-in': {'points': pts_str(tri(x_sc))},
        'tri-exp': {'points': pts_str(tri(y_sc_exp))},
        'tri-act': {'points': pts_str(tri(y_sc_act)), 'stroke': RED},
        'card': {'stroke': RED},
        'c-m': {'text': bi('scale ×2', '坐标缩放 ×2'), 'fill': YELLOW},
        'c-e': {'text': bi(f'diff: {err_sc:.2f}', f'误差：{err_sc:.2f}'), 'fill': YELLOW},
        'c-s': {'text': bi('not doubled ✗', '没有照样放大 ✗'), 'fill': RED},
    }
    for i in range(3):
        s3[f'pt-{i}'] = {'cx': ax.X(y_sc_act[i, 0]), 'cy': ax.Y(y_sc_act[i, 1]), 'fill': RED}
    sc.change(bi('Now double the input instead. The distances grow, so the output misses “twice the old output” by 0.19.',
                 '换成把输入放大 2 倍。距离变大，输出与“原输出的 2 倍”相差 0.19。'), s3)

    # Step 4: Takeaway
    sc.change(bi('So this layer is built so that turns and shifts carry through to the output (equivariance). Resizing need not.',
                 '所以这一层的结构保证旋转和平移会照样传到输出（叫“等变”），缩放则不保证。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'c-m': {'fill': WHITE}, 'c-e': {'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['rotate-vs-scale'] = scene_rotate_vs_scale().write(OUT, 'rotate-vs-scale')
print(json.dumps(dims))
