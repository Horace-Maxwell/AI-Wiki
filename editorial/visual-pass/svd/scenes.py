import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('svd')
svd_two_columns = ns['svd_two_columns']
reconstruct = ns['reconstruct']
A = ns['a']  # [[3., 1.], [1., 3.], [0., 0.]]
u, values, vt = svd_two_columns(A)
s1, s2 = values[0], values[1]         # 4.0, 2.0
v1, v2 = vt[0], vt[1]                 # right singular vectors in R^2
u1 = [u[0][0], u[1][0]]               # first two coords (3rd is 0)
u2 = [u[0][1], u[1][1]]

rank_one = reconstruct(u, values, vt, keep=1)
diff = [[A[i][j] - rank_one[i][j] for j in range(2)] for i in range(3)]
err_f2 = sum(diff[i][j] ** 2 for i in range(3) for j in range(2))  # 4.0

OUT = R / 'public' / 'anim' / 'svd'
dims = {}


def scene_circle_to_ellipse():
    sc = Scene(bi('How a 3-by-2 table turns a circle into an oval',
                  '3×2 数字表把圆变成拉伸后的椭圆'), h=305)

    # Left: Input R^2 (unit circle + v1, v2)
    axL = Axes(sc, 'axL', x=36, y=62, w=126, h=126,
               xlim=(-1.4, 1.4), ylim=(-1.4, 1.4),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    oxL, oyL = axL.X(0), axL.Y(0)
    sc.line('lx0', axL.X(-1.4), oyL, axL.X(1.4), oyL, color=GREY, sw=1.0, o=0)
    sc.line('ly0', oxL, axL.Y(-1.4), oxL, axL.Y(1.4), color=GREY, sw=1.0, o=0)
    sc.text('hl', 99, 46, bi('2D input circle', '二维输入圆'), size=13, color=BLUE, weight=700, o=0)

    # Right: Output plane (y3 = 0 slice of R^3)
    axR = Axes(sc, 'axR', x=224, y=58, w=150, h=150,
               xlim=(-4.2, 4.2), ylim=(-4.2, 4.2),
               xticks=[-4, 0, 4], yticks=[-4, 0, 4],
               xlabel='y₁', ylabel='y₂', equal=True, shown=False)
    oxR, oyR = axR.X(0), axR.Y(0)
    sc.line('rx0', axR.X(-4.2), oyR, axR.X(4.2), oyR, color=GREY, sw=1.0, o=0)
    sc.line('ry0', oxR, axR.Y(-4.2), oxR, axR.Y(4.2), color=GREY, sw=1.0, o=0)
    sc.text('hr', 306, 44, bi('Output oval (y₃=0)', '输出椭圆平面 (y₃=0)'), size=13, color=TEAL, weight=700, o=0)

    sc.arrow('mid-arr', 174, 125, 206, 125, color=GREY, sw=2.0, o=0)
    sc.text('mid-t', 190, 113, 'A', size=13, color=GREY, weight=700, o=0)

    # Unit circle on left, transformed ellipse on right
    thetas = [i * 2 * math.pi / 60 for i in range(61)]
    c_pts = [(axL.X(math.cos(t)), axL.Y(math.sin(t))) for t in thetas]
    e_pts = [(axR.X(A[0][0] * math.cos(t) + A[0][1] * math.sin(t)),
              axR.Y(A[1][0] * math.cos(t) + A[1][1] * math.sin(t))) for t in thetas]
    sc.polyline('ucirc', c_pts, color=YELLOW, sw=2.2, o=0)
    sc.polyline('ellip', e_pts, color=YELLOW, sw=2.4, o=0)

    # Right singular vectors v1, v2 (input -> BLUE)
    sc.arrow('vv1', oxL, oyL, axL.X(v1[0]), axL.Y(v1[1]), color=YELLOW, sw=2.6, o=0)
    sc.text('lv1', axL.X(v1[0]) + 8, axL.Y(v1[1]) - 6, 'v₁', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.arrow('vv2', oxL, oyL, axL.X(v2[0]), axL.Y(v2[1]), color=YELLOW, sw=2.6, o=0)
    sc.text('lv2', axL.X(v2[0]) - 8, axL.Y(v2[1]) - 6, 'v₂', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Scaled left singular vectors s1*u1, s2*u2 (output -> TEAL)
    sc.arrow('su1', oxR, oyR, axR.X(s1 * u1[0]), axR.Y(s1 * u1[1]), color=YELLOW, sw=2.8, o=0)
    sc.text('lsu1', axR.X(2.1), axR.Y(3.75), f'σ₁ = {s1:g}',
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)
    sc.arrow('su2', oxR, oyR, axR.X(s2 * u2[0]), axR.Y(s2 * u2[1]), color=YELLOW, sw=2.8, o=0)
    sc.text('lsu2', axR.X(-2.1), axR.Y(2.6), f'σ₂ = {s2:g}',
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 360, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'Perpendicular inputs stretch to {s1:g} and {s2:g}',
               f'互相垂直的输入方向分别被拉长到 {s1:g} 和 {s2:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Input unit circle
    s1_d = axL.show(1)
    s1_d.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'hl': {'o': 1}, 'ucirc': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('In this made-up example, start with every length-1 input arrow forming a circle on a flat plane, before applying our 3-by-2 table A.',
                 '在这个虚构例子里，先看平面上所有长度为 1 的输入箭头围成的圆，准备套用 3×2 数字表 A。'), s1_d)

    # Step 2: Orthogonal input directions v1, v2
    sc.change(bi('Inside that circle, the decomposition finds two perpendicular input directions, v₁ and v₂.',
                 '在这个圆里，分解会找出两个互相垂直的特殊输入方向 v₁ 和 v₂。'), {
        'ucirc': {'stroke': BLUE, 'o': 0.65},
        'vv1': {'o': 1, 'stroke': YELLOW}, 'lv1': {'o': 1, 'fill': YELLOW},
        'vv2': {'o': 1, 'stroke': YELLOW}, 'lv2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Map into output oval in R^3 (y3=0 plane)
    s3_d = axR.show(1)
    s3_d.update({
        'vv1': {'stroke': BLUE}, 'lv1': {'fill': BLUE},
        'vv2': {'stroke': BLUE}, 'lv2': {'fill': BLUE},
        'rx0': {'o': 1}, 'ry0': {'o': 1}, 'hr': {'o': 1},
        'mid-arr': {'o': 1}, 'mid-t': {'o': 1}, 'ellip': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi('Applying table A sends the circle onto a tilted oval lying flat in three-dimensional output space (where height y₃ = 0).',
                 '套用数字表 A 后，原来的圆在三维输出空间里（高度 y₃ = 0 的平面上）变成一个椭圆。'), s3_d)

    # Step 4: Principal semi-axes of length 4 and 2
    sc.change(bi(f'Our two special arrows land on the oval\'s perpendicular axes, stretched to lengths σ₁ = {s1:g} and σ₂ = {s2:g}.',
                 f'那两个特殊方向恰好变成椭圆互相垂直的两根半轴，长度分别拉到 σ₁ = {s1:g} 和 σ₂ = {s2:g}。'), {
        'ellip': {'stroke': TEAL, 'o': 0.75},
        'su1': {'o': 1, 'stroke': YELLOW}, 'lsu1': {'o': 1, 'fill': YELLOW},
        'su2': {'o': 1, 'stroke': YELLOW}, 'lsu2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example—and for any rectangular table—matched perpendicular axes turn the map into nonnegative stretches.',
                 '就像这个例子一样，任何长方数字表都能配好输入与输出垂直轴，变成纯粹的非负拉伸。'), {
        'su1': {'stroke': TEAL}, 'lsu1': {'fill': TEAL},
        'su2': {'stroke': TEAL}, 'lsu2': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_rank_one_truncation():
    sc = Scene(bi('Compress a table by dropping its small layer',
                  '舍去较小的一层来近似原数字表'), h=305)

    def draw_mat(prefix, x0, y0, title, mat, col):
        ids = []
        sc.text(f'{prefix}-h', x0 + 42, y0 - 10, title, size=13, color=col, weight=700, o=0)
        ids.append(f'{prefix}-h')
        cw, ch = 44, 34
        for i in range(3):
            for j in range(2):
                bid = f'{prefix}-b-{i}-{j}'
                tid = f'{prefix}-t-{i}-{j}'
                sc.rect(bid, x0 + j * cw, y0 + i * ch, cw - 4, ch - 4,
                        fill='#172136', stroke=col, sw=1.3, rx=5, o=0)
                v = mat[i][j]
                txt = f'{v:g}' if abs(v) > 1e-9 else '0'
                sc.text(tid, x0 + j * cw + (cw - 4) / 2, y0 + i * ch + (ch - 4) / 2 + 5,
                        txt, size=14, color=WHITE, weight=600, o=0)
                ids.extend([bid, tid])
        return ids

    ids_A = draw_mat('mA', 18, 86, bi('Table A', '原表 A'), A, BLUE)
    sc.text('eq', 118, 140, '=', size=18, color=GREY, weight=700, o=0)
    ids_A1 = draw_mat('m1', 132, 86, bi(f'Keep (σ₁={s1:g})', f'保留 (σ₁={s1:g})'), rank_one, TEAL)
    sc.text('pl', 234, 140, '+', size=18, color=GREY, weight=700, o=0)
    ids_E = draw_mat('mE', 248, 86, bi(f'Drop (σ₂={s2:g})', f'舍去 (σ₂={s2:g})'), diff, GREY)

    # Dim label on dropped term
    sc.text('drop-lbl', 290, 206, bi('Dropped', '舍去此层'), size=13, color=RED, weight=700, o=0)

    # Bottom error readout bar
    sc.rect('ebar', 16, 232, 368, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('et-1', 200, 232 + 22 + 5,
            bi(f'Max stretch gap = {s2:g}  |  Squared entry gap = {err_f2:g}',
               f'最大拉伸误差 = {s2:g}  |  元素平方误差和 = {err_f2:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full matrix A
    s1_d = {i: {'o': 1} for i in ids_A}
    s1_d['mA-h'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this made-up example, start with our 3-by-2 number table A before splitting it into simpler pieces.',
                 '在这个虚构例子里，先看左边的 3×2 数字表 A，准备把它拆成更简单的两层。'), s1_d)

    # Step 2: Decompose into two simple layers
    s2_d = {'mA-h': {'fill': BLUE}, 'eq': {'o': 1}, 'pl': {'o': 1}}
    for i in ids_A1 + ids_E:
        s2_d[i] = {'o': 1}
    s2_d['m1-h'] = {'o': 1, 'fill': YELLOW}
    s2_d['mE-h'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The decomposition splits A into two simple one-pattern layers: a strong layer (stretch {s1:g}) plus a weaker layer (stretch {s2:g}).',
                 f'分解把原表拆成两层单模式数字表相加：较强的一层（拉伸 {s1:g}）加上较弱的一层（拉伸 {s2:g}）。'), s2_d)

    # Step 3: Keep strong layer, drop the weaker layer
    s3_d = {'drop-lbl': {'o': 1, 'fill': YELLOW}}
    for i in ids_E:
        s3_d[i] = {'o': 0.55}
    for i in range(3):
        for j in range(2):
            s3_d[f'mE-b-{i}-{j}'] = {'o': 0.55, 'stroke': RED}
    s3_d['mE-h'] = {'o': 0.9, 'fill': RED}
    s3_d['m1-h'] = {'fill': YELLOW}
    sc.change(bi(f'Drop the weaker layer (stretch {s2:g}): keeping only the strong layer leaves a simpler table whose top four entries are all 2.',
                 f'舍去较弱的那一层（拉伸 {s2:g}），只留强层，就得到前四个数全为 2 的简化近似表。'), s3_d)

    # Step 4: Exact error norms match σ2 and σ2^2
    sc.change(bi(f'In this small example, the dropped layer tells the exact loss: worst-direction error is {s2:g}, and squared entry errors add up to {err_f2:g}.',
                 f'在这个小例子里，舍去层直接给出误差：最坏方向误差为 {s2:g}，各格误差平方和恰好为 {err_f2:g}。'), {
        'm1-h': {'fill': TEAL}, 'drop-lbl': {'fill': RED},
        'ebar': {'o': 1}, 'et-1': {'o': 1},
    })

    return sc


for name, fn in [('circle-to-ellipse', scene_circle_to_ellipse), ('rank-one-truncation', scene_rank_one_truncation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
