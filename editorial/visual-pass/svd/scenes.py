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
    sc = Scene(bi('SVD maps the unit circle to an ellipse', 'SVD 把输入单位圆映射为输出椭圆'), h=305)

    # Left: Input R^2 (unit circle + v1, v2)
    axL = Axes(sc, 'axL', x=36, y=62, w=126, h=126,
               xlim=(-1.4, 1.4), ylim=(-1.4, 1.4),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    oxL, oyL = axL.X(0), axL.Y(0)
    sc.line('lx0', axL.X(-1.4), oyL, axL.X(1.4), oyL, color=GREY, sw=1.0, o=0)
    sc.line('ly0', oxL, axL.Y(-1.4), oxL, axL.Y(1.4), color=GREY, sw=1.0, o=0)
    sc.text('hl', 99, 46, bi('Input R²', '输入 R²'), size=13, color=BLUE, weight=700, o=0)

    # Right: Output plane (y3 = 0 slice of R^3)
    axR = Axes(sc, 'axR', x=224, y=58, w=150, h=150,
               xlim=(-4.2, 4.2), ylim=(-4.2, 4.2),
               xticks=[-4, 0, 4], yticks=[-4, 0, 4],
               xlabel='y₁', ylabel='y₂', equal=True, shown=False)
    oxR, oyR = axR.X(0), axR.Y(0)
    sc.line('rx0', axR.X(-4.2), oyR, axR.X(4.2), oyR, color=GREY, sw=1.0, o=0)
    sc.line('ry0', oxR, axR.Y(-4.2), oxR, axR.Y(4.2), color=GREY, sw=1.0, o=0)
    sc.text('hr', 306, 44, bi('Output plane (y₃=0)', '输出平面 (y₃=0)'), size=13, color=TEAL, weight=700, o=0)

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
    sc.text('lsu1', axR.X(2.2), axR.Y(3.75), f'‖σ₁u₁‖={s1:g}',
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)
    sc.arrow('su2', oxR, oyR, axR.X(s2 * u2[0]), axR.Y(s2 * u2[1]), color=YELLOW, sw=2.8, o=0)
    sc.text('lsu2', axR.X(-2.1), axR.Y(2.6), f'‖σ₂u₂‖={s2:g}',
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 22, 248, 356, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'Av₁ = {s1:g}u₁,   Av₂ = {s2:g}u₂   (perpendicular axes)',
               f'Av₁ = {s1:g}u₁，Av₂ = {s2:g}u₂（主轴互相垂直）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Input unit circle
    s1_d = axL.show(1)
    s1_d.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'hl': {'o': 1}, 'ucirc': {'o': 1}})
    sc.change(bi('Start with the unit circle of inputs in R² before applying the 3×2 matrix A.',
                 '先看输入空间 R² 中的单位圆，准备施加 3×2 矩阵 A。'), s1_d)

    # Step 2: Orthogonal input directions v1, v2
    sc.change(bi('SVD picks perpendicular unit input directions v₁ and v₂ (right singular vectors).',
                 'SVD 在输入空间选出互相垂直的单位方向 v₁、v₂（右奇异向量）。'), {
        'ucirc': {'stroke': BLUE, 'o': 0.65},
        'vv1': {'o': 1}, 'lv1': {'o': 1}, 'vv2': {'o': 1}, 'lv2': {'o': 1},
    })

    # Step 3: Map into output ellipse in R^3 (y3=0 plane)
    s3_d = axR.show(1)
    s3_d.update({
        'vv1': {'stroke': BLUE}, 'lv1': {'fill': BLUE},
        'vv2': {'stroke': BLUE}, 'lv2': {'fill': BLUE},
        'rx0': {'o': 1}, 'ry0': {'o': 1}, 'hr': {'o': 1},
        'mid-arr': {'o': 1}, 'mid-t': {'o': 1}, 'ellip': {'o': 1},
    })
    sc.change(bi('A maps the unit circle to an ellipse lying in the y₃ = 0 plane of output space R³.',
                 'A 把单位圆映射到输出空间 R³ 的 y₃ = 0 平面上，形成一个椭圆。'), s3_d)

    # Step 4: Principal semi-axes s1*u1 and s2*u2
    sc.change(bi(f'The ellipse semi-axes are perpendicular: σ₁u₁ of length {s1:g} and σ₂u₂ of length {s2:g}.',
                 f'椭圆的两条主半轴互相垂直：σ₁u₁ 长度为 {s1:g}，σ₂u₂ 长度为 {s2:g}。'), {
        'ellip': {'stroke': TEAL, 'o': 0.75},
        'su1': {'o': 1}, 'lsu1': {'o': 1}, 'su2': {'o': 1}, 'lsu2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Singular values σ₁ = {s1:g} and σ₂ = {s2:g} measure the principal stretches; u₁, u₂ place them in R³.',
                 f'奇异值 σ₁ = {s1:g}、σ₂ = {s2:g} 衡量主拉伸倍数，u₁、u₂ 决定它们在 R³ 中的位置。'), {
        'su1': {'stroke': TEAL}, 'lsu1': {'fill': TEAL},
        'su2': {'stroke': TEAL}, 'lsu2': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_rank_one_truncation():
    sc = Scene(bi('Rank-1 truncation drops the smallest σ', '秩 1 近似舍去最小的奇异值项'), h=305)

    def draw_mat(prefix, x0, y0, title, mat, col):
        ids = []
        sc.text(f'{prefix}-h', x0 + 44, y0 - 10, title, size=13, color=col, weight=700, o=0)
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

    ids_A = draw_mat('mA', 18, 86, bi('A (rank 2)', 'A（秩 2）'), A, BLUE)
    sc.text('eq', 118, 140, '=', size=18, color=GREY, weight=700, o=0)
    ids_A1 = draw_mat('m1', 132, 86, f'σ₁u₁v₁ᵀ (σ₁={s1:g})', rank_one, TEAL)
    sc.text('pl', 234, 140, '+', size=18, color=GREY, weight=700, o=0)
    ids_E = draw_mat('mE', 248, 86, f'σ₂u₂v₂ᵀ (σ₂={s2:g})', diff, GREY)

    # Strike / dim label on dropped term
    sc.text('drop-lbl', 292, 206, bi('Dropped', '舍去此项'), size=13, color=RED, weight=700, o=0)

    # Bottom error readout bar
    sc.rect('ebar', 16, 232, 368, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('et-1', 200, 232 + 22 + 5,
            bi(f'‖A−A₁‖₂ = σ₂ = {s2:g}  |  Frobenius error² = {err_f2:g}',
               f'谱误差 ‖A−A₁‖₂ = σ₂ = {s2:g}  |  Frobenius 误差² = {err_f2:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full matrix A
    s1_d = {i: {'o': 1} for i in ids_A}
    s1_d['mA-h'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Start with the 3×2 matrix A = [[3, 1], [1, 3], [0, 0]] of rank 2.',
                 '先看秩为 2 的 3×2 矩阵 A = [[3, 1], [1, 3], [0, 0]]。'), s1_d)

    # Step 2: Decompose into two rank-1 layers
    s2_d = {'mA-h': {'fill': BLUE}, 'eq': {'o': 1}, 'pl': {'o': 1}}
    for i in ids_A1 + ids_E:
        s2_d[i] = {'o': 1}
    sc.change(bi(f'SVD splits A into two rank-1 layers: σ₁u₁v₁ᵀ (σ₁ = {s1:g}) plus σ₂u₂v₂ᵀ (σ₂ = {s2:g}).',
                 f'SVD 把 A 拆成两个秩 1 矩阵之和：σ₁u₁v₁ᵀ（σ₁ = {s1:g}）加上 σ₂u₂v₂ᵀ（σ₂ = {s2:g}）。'), s2_d)

    # Step 3: Keep rank-1 A1, drop the smaller σ2 layer
    s3_d = {'drop-lbl': {'o': 1}}
    for i in ids_E:
        s3_d[i] = {'o': 0.55}
    for i in range(3):
        for j in range(2):
            s3_d[f'mE-b-{i}-{j}'] = {'o': 0.55, 'stroke': RED}
    s3_d['mE-h'] = {'o': 0.9, 'fill': RED}
    s3_d['m1-h'] = {'fill': YELLOW}
    sc.change(bi(f'Drop the smaller layer (σ₂ = {s2:g}): the best rank-1 approximation (in spectral norm) A₁ has top four entries equal to 2.',
                 f'舍去较小的那一层（σ₂ = {s2:g}）：谱范数下最优秩 1 近似 A₁ 的前四个元素全为 2。'), s3_d)

    # Step 4: Exact error norms match σ2 and σ2^2
    sc.change(bi(f'The dropped layer is exactly the error: spectral error equals σ₂ = {s2:g} and squared Frobenius error equals σ₂² = {err_f2:g}.',
                 f'被舍去的那一层恰好就是误差：谱范数误差等于 σ₂ = {s2:g}，Frobenius 平方误差等于 σ₂² = {err_f2:g}。'), {
        'm1-h': {'fill': TEAL},
        'ebar': {'o': 1}, 'et-1': {'o': 1},
    })

    return sc


for name, fn in [('circle-to-ellipse', scene_circle_to_ellipse), ('rank-one-truncation', scene_rank_one_truncation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
