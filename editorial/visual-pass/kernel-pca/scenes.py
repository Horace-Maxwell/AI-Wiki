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
    sc = Scene(bi('Turning 1D offsets into 2D curved features',
                  '把一维偏差展开成二维曲线特征坐标'), h=308)

    z0x = 0.0 if abs(zero_coord[0]) < 1e-12 else zero_coord[0]
    z0y = 0.0 if abs(zero_coord[1]) < 1e-12 else zero_coord[1]
    qx, qy = q_coord[0], q_coord[1]
    xlim = (-3.8, 5.2) if qx > 0 else (-5.2, 3.8)
    xticks = [-2, 0, 2, 4] if qx > 0 else [-4, -2, 0, 2]

    ax = Axes(sc, 'ax', x=46, y=52, w=178, h=136,
              xlim=xlim, ylim=(-3.6, 8.2),
              xticks=xticks, yticks=[-2, 0, 2, 4, 6, 8],
              xlabel=bi('axis 1', '第一主轴'), ylabel=bi('axis 2', '第二主轴'), shown=False)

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
            'x = 0', size=13, color=RED, weight=700, o=0)

    # Query point x=3
    sc.circle('q-pt', ax.X(qx), ax.Y(qy), r=5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    q_dx, q_anc = (-9, 'end') if qx > 0 else (9, 'start')
    sc.text('q-lbl', ax.X(qx) + q_dx, ax.Y(qy) + 4,
            f'x = {q_x}', size=13, color=TEAL, weight=700, anchor=q_anc, o=0)

    # Right summary card
    sc.rect('card', 234, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi('5 offsets (−2 to 2)', '5 个偏差 (−2 到 2)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 94, bi(f'spreads: {var1:.0f}, {F(round(var2*5),5)}', f'主轴方差: {var1:.0f}, {F(round(var2*5),5)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 116, bi(f'axis 1 share: {rat1_f}', f'第一轴占比: {rat1_f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 310, 142, f'x = 0 → ({z0x:.0f}, {z0y:.0f})'.replace('-', '−'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 310, 166, f'x = {q_x} → ({qx:.2f}, {qy:.0f})'.replace('-', '−'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 310, 188, bi('train x² avg is 2', '沿用训练平方均值 2'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('New points center against the training feature average',
               '新样本必须沿用训练特征均值中心化，不能重算均值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training offsets map to 2D centered feature coordinates
    s1 = ax.show(1)
    s1.update({'parab': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for i in range(5):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up 5-offset set (−2 to 2), a polynomial kernel maps one-number inputs onto a parabola, with first-axis variance share {rat1_f}.',
                 f'在 −2 到 2 的 5 个虚构偏差点上，二次核把一维输入映到抛物线上，第一主轴占总方差的 {rat1_f}。'), s1)

    # Step 2: Input 0 maps to (0, -2) because mean square is 2
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': WHITE},
          'lbl-0': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i, xv in enumerate(xs):
        s2[f'pt-{i}'] = {'stroke': YELLOW if xv == 0 else BLUE}
    sc.change(bi(f'Although the five inputs average to zero, their squares average to 2—so centering in feature space places x = 0 at ({z0x:.0f}, {z0y:.0f}).'.replace('-', '−'),
                 f'尽管五个原始输入的均值是零，但它们平方的均值是 2，因此在特征空间中心化后 x = 0 落在 ({z0x:.0f}, {z0y:.0f})。'.replace('-', '−')), s2)

    # Step 3: Query x=3 projects relative to training mean square
    sc.change(bi(f'A new reading x = {q_x} subtracts that same training average of 2, landing at ({q_coord[0]:.2f}, {q_coord[1]:.0f}) on the curve.'.replace('-', '−'),
                 f'新读数 x = {q_x} 仍减去同一个训练平方均值 2，投影到曲线上的 ({q_coord[0]:.2f}, {q_coord[1]:.0f})。'.replace('-', '−')), {
        'pt-2': {'stroke': RED}, 'lbl-0': {'fill': RED}, 'r3': {'fill': RED},
        'q-pt': {'o': 1, 'fill': YELLOW}, 'q-lbl': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, kernel PCA maps one input into two curved coordinates, and new points must reuse the training feature average.',
                 '在这个小例子里，核 PCA 把单个输入展开成两个特征坐标；投影新点时必须沿用训练特征均值，不能重算。'), {
        'q-pt': {'fill': TEAL}, 'q-lbl': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_eigenvalue_ties_and_zero_rank():
    sc = Scene(bi('When principal axes tie or disappear',
                  '当主轴得分并列，或者完全消失时'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=124,
              xlim=(-0.6, 2.6), ylim=(0, 24),
              xticks=[], yticks=[0, 8, 16, 24],
              xlabel='', ylabel=bi('axis score λ', '主轴得分 λ'), shown=False)
    sc.text('xl-t', 135, ax.Y(0) + 36, bi('training set', '训练集'), size=13, color=GREY, o=0)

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
    sc.rect('card', 234, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi('Three input sets', '三组训练输入'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 94, bi(f'distinct: ({lam1:.0f}, {lam2:.0f})', f'高低分明: ({lam1:.0f}, {lam2:.0f})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 118, bi(f'tied: ({t_l1:.0f}, {t_l2:.0f})', f'两轴并列: ({t_l1:.0f}, {t_l2:.0f})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 310, 138, bi('keep 2; 1 not unique', '可留两轴；单轴不唯一'), size=13, color=PURPLE, o=0)
    sc.text('r4', 310, 166, bi(f'all same: rank {c_rank}', f'数值全同: 秩为 {c_rank}'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 310, 188, bi('0 score → no axes', '零得分不产生主轴'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Tied scores allow any 2D rotation; zero gives no axis',
               '得分并列时平面内任意旋转都等价；零得分不给主轴'),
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
    sc.change(bi(f'On our made-up five-point set (−2 to 2), unequal scores {lam1:.0f} and {lam2:.0f} pick out a clear first and second axis (up to sign).',
                 f'在 −2 到 2 的五点虚构集上，不等的特征值 {lam1:.0f} 与 {lam2:.0f} 能定出明确的第一、第二主轴（正负号可翻）。'), s1)

    # Step 2: Tied eigenvalues (16, 16) on [-2, 0, 0, 2]
    sc.change(bi(f'With inputs ±2 and two zeros, both scores tie at {t_l1:.0f}: keeping the full 2-axis plane works, but picking 1 top axis is not unique.',
                 f'换成 ±2 加两个零点后，两轴得分并列为 {t_l1:.0f}：保留整个二维平面没问题，但单取第一轴没有唯一答案。'), {
        'b1-0': {'stroke': BLUE}, 'b2-0': {'stroke': TEAL},
        'l1-0': {'fill': BLUE}, 'l2-0': {'fill': TEAL}, 'r1': {'fill': BLUE},
        'b1-1': {'o': 1, 'stroke': YELLOW}, 'b2-1': {'o': 1, 'stroke': YELLOW},
        'l1-1': {'o': 1, 'fill': YELLOW}, 'l2-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Constant data (1, 1, 1) -> rank 0, empty coordinates
    sc.change(bi(f'When every input is 1, centering leaves zero spread (rank {c_rank}), so no unit axis exists and the output has zero coordinates.',
                 f'当输入全为 1 时，中心化后没有任何起伏（秩为 {c_rank}），不存在主轴，因此输出为空坐标。'), {
        'b1-1': {'stroke': PURPLE}, 'b2-1': {'stroke': PURPLE},
        'l1-1': {'fill': PURPLE}, 'l2-1': {'fill': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'l0-2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, tied axes can rotate freely inside their shared plane, while zero eigenvalues add no variation at all.',
                 '在这个小例子里，并列主轴可以在共享平面内自由旋转，而零特征值不提供任何有效变化方向。'), {
        'l0-2': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('centered-feature-coordinates-and-query', scene_centered_feature_coordinates_and_query),
                 ('eigenvalue-ties-and-zero-rank', scene_eigenvalue_ties_and_zero_rank)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
