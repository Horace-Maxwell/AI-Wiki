import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kernel-pca')
kernel_pca = ns['kernel_pca']
project = ns['project']

# Scene 1: offsets [-2, -1, 0, 1, 2] and query [3]
xs = [-2, -1, 0, 1, 2]
model = kernel_pca(xs)
coords = model['coordinates']
q_x = 3
q_coord = project(model, [q_x])[0]
lam1, lam2 = model['eigenvalues']
var1, var2 = model['variances']
tot_var = model['total_variance']
rat1_f = F(round(lam1), round(lam1 + lam2))   # 10/17
rat2_f = F(round(lam2), round(lam1 + lam2))   # 7/17
zero_idx = xs.index(0)
zero_coord = coords[zero_idx]                 # (0.0, -2.0)

# Scene 2: distinct, tied [-2, 0, 0, 2], constant [1, 1, 1]
tied_m = kernel_pca([-2, 0, 0, 2])
const_m = kernel_pca([1, 1, 1])
t_l1, t_l2 = tied_m['eigenvalues']
c_rank = const_m['rank']

OUT = R / 'public' / 'anim' / 'kernel-pca'
dims = {}


def scene_centered_feature_coordinates_and_query():
    sc = Scene(bi('Kernel PCA k(x,z)=(1+xz)²: train & x=3',
                  '核 PCA k(x,z) = (1+xz)²：训练点与新查询 x = 3'), h=308)

    z0x = 0.0 if abs(zero_coord[0]) < 1e-12 else zero_coord[0]
    z0y = 0.0 if abs(zero_coord[1]) < 1e-12 else zero_coord[1]
    qx, qy = q_coord[0], q_coord[1]
    xlim = (-3.8, 5.2) if qx > 0 else (-5.2, 3.8)
    xticks = [-2, 0, 2, 4] if qx > 0 else [-4, -2, 0, 2]

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=xlim, ylim=(-3.6, 8.2),
              xticks=xticks, yticks=[-2, 0, 2, 4, 6, 8],
              xlabel='z₁', ylabel='z₂', shown=False)

    # Smooth parabola connecting training points and query in feature space
    pxs = [x / 10 for x in range(-22, 32)]
    s_sign = 1.0 if qx > 0 else -1.0
    c_pts = [(ax.X(s_sign * (2 ** 0.5) * v), ax.Y(v * v - 2.0)) for v in pxs]
    sc.polyline('parab', c_pts, color=DIM, sw=1.4, dash='4 3', o=0)

    # Training points
    for i, (xv, (z1, z2)) in enumerate(zip(xs, coords)):
        col = RED if xv == 0 else BLUE
        sc.circle(f'pt-{i}', ax.X(z1), ax.Y(z2), r=4.5, fill=col, stroke=col, o=0)

    # Label for x=0 at (0, -2) placed cleanly below the vertex
    sc.text('lbl-0', ax.X(z0x), ax.Y(z0y) + 15,
            'x=0', size=13, color=RED, weight=700, o=0)

    # Query point x=3
    sc.circle('q-pt', ax.X(qx), ax.Y(qy), r=5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    q_dx, q_anc = (-9, 'end') if qx > 0 else (9, 'start')
    sc.text('q-lbl', ax.X(qx) + q_dx, ax.Y(qy) + 4,
            f'x={q_x}', size=13, color=TEAL, weight=700, anchor=q_anc, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Centered Gram K_c', '中心化核矩阵 K_c'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, f'λ = ({lam1:.0f}, {lam2:.0f})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 116, bi(f'Var: {var1:.0f}, {F(round(var2*5),5)} ({rat1_f})',
                               f'方差 {var1:.0f}, {F(round(var2*5),5)}（{rat1_f}）'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 142, f'x=0 → ({z0x:.0f}, {z0y:.0f})'.replace('-', '−'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 166, f'x={q_x} → ({qx:.2f}, {qy:.0f})'.replace('-', '−'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('Uses train mean sq 2', '用训练平方均值 2'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Center in feature space with train mean; 1D → 2D',
               '按训练均值在特征空间中心化；一维输入可映射到二维'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training offsets map to 2D centered feature coordinates
    s1 = ax.show(1)
    s1.update({'parab': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for i in range(5):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'For offsets −2..2 under k(x,z) = (1+xz)², the points lie on a parabola with centered Gram eigenvalues ({lam1:.0f}, {lam2:.0f}), variances ({var1:.0f}, {F(round(var2*5),5)}), ratio {rat1_f}.',
                 f'核 k(x,z)=(1+xz)² 下，−2..2 落在抛物线上，中心化 Gram 特征值 ({lam1:.0f}, {lam2:.0f})，方差 ({var1:.0f}, {F(round(var2*5),5)})，占 {rat1_f}。'), s1)

    # Step 2: Input 0 maps to (0, -2) because mean square is 2
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': WHITE},
          'lbl-0': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i, xv in enumerate(xs):
        s2[f'pt-{i}'] = {'stroke': YELLOW if xv == 0 else BLUE}
    sc.change(bi(f'Even though inputs average to 0, x = 0 maps to ({z0x:.0f}, {z0y:.0f}) because the squared feature has training mean 2.'.replace('-', '−'),
                 f'尽管原始输入均值为 0，但平方特征的训练均值是 2，所以 x = 0 投影到 ({z0x:.0f}, {z0y:.0f})。'.replace('-', '−')), s2)

    # Step 3: Query x=3 projects relative to training mean square
    sc.change(bi(f'Query x = {q_x} centers against the same training mean and lands at ({q_coord[0]:.2f}, {q_coord[1]:.0f}), measuring deviation from training mean square 2.'.replace('-', '−'),
                 f'新点 x = {q_x} 仍按同一训练均值中心化，落到 ({q_coord[0]:.2f}, {q_coord[1]:.0f})，纵坐标衡量相对训练平方均值 2 的偏离。'.replace('-', '−')), {
        'pt-2': {'stroke': RED}, 'lbl-0': {'fill': RED}, 'r3': {'fill': RED},
        'q-pt': {'o': 1, 'fill': YELLOW}, 'q-lbl': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Kernel PCA can expand 1D input into 2D feature coordinates, and every new query must reuse the training feature mean rather than refitting.',
                 '核 PCA 可以把一维输入展开成二维特征坐标；每个新查询都必须沿用训练特征均值，而不能重新拟合。'), {
        'q-pt': {'fill': TEAL}, 'q-lbl': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_eigenvalue_ties_and_zero_rank():
    sc = Scene(bi('Gram λ: distinct, tied & rank 0 cases',
                  '中心化 Gram 特征值：互异、并列与零秩情形'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=184, h=124,
              xlim=(-0.6, 2.6), ylim=(0, 24),
              xticks=[], yticks=[0, 8, 16, 24],
              xlabel='', ylabel=bi('Gram λ', 'Gram 特征值'), shown=False)
    sc.text('xl-t', 138, ax.Y(0) + 36, bi('training set', '训练集'), size=13, color=GREY, o=0)

    cases = [
        (bi('−2..2', '−2..2'), lam1, lam2, BLUE, TEAL),
        (bi('±2,0,0', '±2,0,0'), t_l1, t_l2, PURPLE, PURPLE),
        (bi('1,1,1', '1,1,1'), 0.0, 0.0, RED, RED),
    ]
    for i, (lbl, v1, v2, c1, c2) in enumerate(cases):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        if v1 > 0:
            y1 = ax.Y(v1)
            y2 = ax.Y(v2)
            sc.rect(f'b1-{i}', cx - 20, y1, 18, ax.Y(0) - y1,
                    fill=c1, fill_opacity=0.78, stroke=c1, sw=1.2, rx=2, o=0)
            sc.rect(f'b2-{i}', cx + 2, y2, 18, ax.Y(0) - y2,
                    fill=c2, fill_opacity=0.55, stroke=c2, sw=1.2, rx=2, o=0)
            sc.text(f'l1-{i}', cx - 11, y1 - 6, f'{v1:.0f}', size=13, color=c1, weight=700, o=0)
            sc.text(f'l2-{i}', cx + 11, y2 - 6, f'{v2:.0f}', size=13, color=c2, weight=700, o=0)
        else:
            sc.text(f'l0-{i}', cx, ax.Y(0) - 8, '0', size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Subspace & rank', '子空间与秩规则'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'Distinct: ({lam1:.0f}, {lam2:.0f})', f'互异：({lam1:.0f}, {lam2:.0f})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'Tied: ({t_l1:.0f}, {t_l2:.0f})', f'并列：({t_l1:.0f}, {t_l2:.0f})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 312, 138, bi('2 axes OK; 1 rejected', '两轴允许；单轴拒绝'), size=13, color=PURPLE, o=0)
    sc.text('r4', 312, 166, bi(f'Const: rank {c_rank} → ()', f'恒定：秩 {c_rank} → ()'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 312, 188, bi('λ = 0 gives no axis', '零特征值不给主轴'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Ties allow rotations; zero eigenvalues add no mode',
               '重特征值允许旋转；零特征值不提供正方差轴'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Distinct eigenvalues (20, 14) on [-2, -1, 0, 1, 2]
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b1-0': {'o': 1, 'stroke': YELLOW}, 'b2-0': {'o': 1, 'stroke': YELLOW},
               'l1-0': {'o': 1, 'fill': YELLOW}, 'l2-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'On (−2, −1, 0, 1, 2), distinct Gram eigenvalues ({lam1:.0f}, {lam2:.0f}) separate the first and second directions up to sign.',
                 f'在 (−2, −1, 0, 1, 2) 上，互异的 Gram 特征值 ({lam1:.0f}, {lam2:.0f}) 在允许反号下确定第一和第二主方向。'), s1)

    # Step 2: Tied eigenvalues (16, 16) on [-2, 0, 0, 2]
    sc.change(bi(f'On (−2, 0, 0, 2), both Gram eigenvalues equal {t_l1:.0f}: keeping the full 2D space is valid, but requesting 1 axis is rejected because no leading axis is unique.',
                 f'在 (−2, 0, 0, 2) 上，两个特征值都是 {t_l1:.0f}：保留完整二维空间合法，但只取一根轴会被拒绝，因为第一轴不唯一。'), {
        'b1-0': {'stroke': BLUE}, 'b2-0': {'stroke': TEAL},
        'l1-0': {'fill': BLUE}, 'l2-0': {'fill': TEAL}, 'r1': {'fill': BLUE},
        'b1-1': {'o': 1, 'stroke': YELLOW}, 'b2-1': {'o': 1, 'stroke': YELLOW},
        'l1-1': {'o': 1, 'fill': YELLOW}, 'l2-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Constant data (1, 1, 1) -> rank 0, empty coordinates
    sc.change(bi(f'On constant data (1, 1, 1), centered rank is {c_rank}: zero eigenvalues cannot divide v by √λ and return empty coordinates ().',
                 f'在恒定数据 (1, 1, 1) 上，中心化秩为 {c_rank}：零特征值不能做 v/√λ 归一化，因此返回空坐标 ()。'), {
        'b1-1': {'stroke': PURPLE}, 'b2-1': {'stroke': PURPLE},
        'l1-1': {'fill': PURPLE}, 'l2-1': {'fill': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'l0-2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('When positive eigenvalues tie, compare subspaces or inner products (full tied space retained), not single axes; zero eigenvalues add no training variance.',
                 '正特征值并列且保留整个并列空间时，应比较子空间或坐标内积，而非逐轴对比；零特征值不增加任何训练方差。'), {
        'l0-2': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('centered-feature-coordinates-and-query', scene_centered_feature_coordinates_and_query),
                 ('eigenvalue-ties-and-zero-rank', scene_eigenvalue_ties_and_zero_rank)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
