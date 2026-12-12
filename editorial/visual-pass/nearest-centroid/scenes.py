import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nearest-centroid')
fit = ns['fit']
predict = ns['predict']
F = ns['F']

X = ((-2, 2), (2, 2), (5, -1), (7, 1))
y = ('A', 'A', 'B', 'B')
raw = fit(X, y)
scaled = fit(X, y, (10, 1))
cA, cB = raw[1]                                             # (0, 2), (6, 0)

def sq_dist(pt, center, scales):
    return sum(((F(x) - c) / s) ** 2 for x, c, s in zip(pt, center, scales))

q_pt = (2, 0)
tie_pt = (3, 1)
d_raw_A = sq_dist(q_pt, cA, raw[2])                         # 8
d_raw_B = sq_dist(q_pt, cB, raw[2])                         # 16
pred_raw_q = predict(raw, (q_pt,))[0]                       # 'A'

d_sc_A = sq_dist(q_pt, cA, scaled[2])                       # 101/25 = 4.04
d_sc_B = sq_dist(q_pt, cB, scaled[2])                       # 4/25 = 0.16
pred_sc_q = predict(scaled, (q_pt,))[0]                     # 'B'

d_tie_A = sq_dist(tie_pt, cA, raw[2])                       # 10
d_tie_B = sq_dist(tie_pt, cB, raw[2])                       # 10
pred_tie = predict(raw, (tie_pt,))[0]                       # 'A'

separate = fit(((-2,), (2,), (-1,), (1,)), ('outer', 'outer', 'inner', 'inner'))
sep_centers = separate[1]                                   # ((0,), (0,))
sep_preds = predict(separate, ((-2,), (-1,), (1,), (2,)))

outlier = fit(((0,), (2,), (100,), (9,), (11,)), ('A', 'A', 'A', 'B', 'B'))
out_cA, out_cB = outlier[1][0][0], outlier[1][1][0]         # 34, 10
out_pred = predict(outlier, ((1,),))[0]                     # 'B'

OUT = R / 'public' / 'anim' / 'nearest-centroid'
dims = {}


def scene_centroids_boundary_and_scaling():
    sc = Scene(bi('Centroids, boundary 3x₁ − x₂ = 8 & scale',
                  '类别质心、边界 3x₁ − x₂ = 8 与尺度翻转'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-3.0, 8.0), ylim=(-2.0, 3.5),
              xticks=[-2, 0, 2, 4, 6, 8], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # Boundary 3x1 - x2 = 8 -> x2 = 3x1 - 8, clipped to y in [-2, 3.5]: x1 in [2, 11.5/3]
    sc.line('bnd', ax.X(2.0), ax.Y(-2.0), ax.X(11.5 / 3.0), ax.Y(3.5),
            color=GREY, sw=1.8, dash='4 3', o=0)

    # Training points
    for i, (px, py) in enumerate(X[:2]):
        sc.circle(f'pa-{i}', ax.X(px), ax.Y(py), 4.0, fill=BLUE, fill_opacity=0.65, stroke=BLUE, o=0)
    for i, (px, py) in enumerate(X[2:]):
        sc.circle(f'pb-{i}', ax.X(px), ax.Y(py), 4.0, fill=RED, fill_opacity=0.65, stroke=RED, o=0)

    # Centroids (larger hollow/ring style)
    sc.circle('cA', ax.X(float(cA[0])), ax.Y(float(cA[1])), 6.0, fill=BLUE, stroke=YELLOW, sw=1.6, o=0)
    sc.circle('cB', ax.X(float(cB[0])), ax.Y(float(cB[1])), 6.0, fill=RED, stroke=YELLOW, sw=1.6, o=0)

    # Query (2, 0) and boundary tie (3, 1)
    sc.circle('pq', ax.X(q_pt[0]), ax.Y(q_pt[1]), 5.0, fill=TEAL, o=0)
    sc.circle('pt', ax.X(tie_pt[0]), ax.Y(tie_pt[1]), 4.8, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'μA=({cA[0]},{cA[1]}) μB=({cB[0]},{cB[1]})', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'raw: {d_raw_A} vs {d_raw_B} → {pred_raw_q}', f'原始: {d_raw_A} 对 {d_raw_B} → {pred_raw_q}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, f's=(10,1): → {pred_sc_q}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'{float(d_sc_A):.2f} vs {float(d_sc_B):.2f}', f'{float(d_sc_A):.2f} 对 {float(d_sc_B):.2f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'(3,1) tie → {pred_tie}', f'(3,1) 平局 → {pred_tie}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('“Closest” needs scales; means give linear bounds',
               '“最近”取决于特征尺度；质心比较只产生线性边界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training points and centroids
    s1 = ax.show(1)
    s1.update({
        'pa-0': {'o': 1}, 'pa-1': {'o': 1}, 'pb-0': {'o': 1}, 'pb-1': {'o': 1},
        'cA': {'o': 1, 'stroke': YELLOW}, 'cB': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'Class A averages to ({cA[0]}, {cA[1]}) and class B averages to ({cB[0]}, {cB[1]}); only these two reference points are stored.',
                 f'A 类平均为 ({cA[0]}, {cA[1]})，B 类平均为 ({cB[0]}, {cB[1]})；分类器只保存这两个参考点。'), s1)

    # Step 2: Unit-scale boundary 3x1 - x2 = 8 and query (2, 0) -> A
    sc.change(bi(f'Under unit scales, the boundary is 3x₁ − x₂ = 8. Query (2, 0) has squared distances {d_raw_A} vs {d_raw_B}, so it chooses {pred_raw_q}.',
                 f'单位尺度下边界为 3x₁ − x₂ = 8；查询 (2, 0) 到两质心的距离平方为 {d_raw_A} 对 {d_raw_B}，分给 {pred_raw_q}。'), {
        'cA': {'stroke': BLUE}, 'cB': {'stroke': RED},
        'bnd': {'o': 1, 'stroke': YELLOW}, 'pq': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Scale (10, 1) flips (2, 0) to B (RED)
    sc.change(bi(f'Dividing x₁ by 10 changes (2, 0) squared distances to {float(d_sc_A):.2f} vs {float(d_sc_B):.2f}, flipping it from {pred_raw_q} to {pred_sc_q}.',
                 f'x₁ 除以 10 后，(2, 0) 到两质心的距离平方变为 {float(d_sc_A):.2f} 对 {float(d_sc_B):.2f}，从 {pred_raw_q} 翻为 {pred_sc_q}。'), {
        'bnd': {'stroke': GREY}, 'pq': {'fill': RED, 'stroke': YELLOW}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Boundary tie at (3, 1) -> A
    sc.change(bi(f'On unit scale, (3, 1) lies on the boundary 3x₁ − x₂ = 8 ({d_tie_A} = {d_tie_B}) and breaks the tie to {pred_tie}.',
                 f'单位尺度下，(3, 1) 落在边界 3x₁ − x₂ = 8 上（{d_tie_A} = {d_tie_B}），按平局规则归 {pred_tie}。'), {
        'pq': {'stroke': 'none'}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'bnd': {'stroke': YELLOW}, 'pt': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('“Closest” only becomes meaningful after specifying features and scales; pairwise half-spaces cannot capture curved or disconnected classes.',
                 '“最近”要在特征和尺度确定后才有含义；两两半空间交集无法刻画弯曲或断开的类别结构。'), {
        'bnd': {'stroke': GREY}, 'pt': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_coincident_centers_and_outlier():
    sc = Scene(bi('Fraction edge cases: ties, centers, outliers',
                  '精确分数实现的边界情形：重合中心与离群点'), h=308)

    rows = [
        ('r0', 48, RED,
         bi('Coincident centers', '重合中心'),
         bi(f'outer {{−2, 2}} & inner {{−1, 1}} → μ={sep_centers[0][0]}', f'outer {{−2, 2}} 与 inner {{−1, 1}} → 均值 {sep_centers[0][0]}'),
         bi(f'all 4 → {sep_preds[0]}', f'全判 {sep_preds[0]}')),
        ('r1', 106, PURPLE,
         bi('Single outlier in A', 'A 类单个离群点'),
         bi(f'A(0,2,100) μ={out_cA} vs B(9,11) μ={out_cB}', f'A(0,2,100) 均值 {out_cA} 对 B(9,11) 均值 {out_cB}'),
         bi(f'x=1 → {out_pred}', f'x=1 → {out_pred}')),
        ('r2', 164, BLUE,
         bi('Exact boundary tie', '边界精确平局'),
         bi(f'(3,1) on 3x₁−x₂=8: d²={d_tie_A} vs {d_tie_B}', f'(3,1) 在 3x₁−x₂=8 上：d²={d_tie_A} 对 {d_tie_B}'),
         bi(f'first → {pred_tie}', f'先出现 → {pred_tie}')),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 32, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-s', 32, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'{key}-v', 368, y0 + 29, stat, size=13, color=col, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 228, 368, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Means minimize squared error, not proven fewest errors',
               '均值最小化类内平方重建误差，不保证最少分类错误'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('Symmetric data or outliers break a single-mean summary',
               '对称嵌套结构或离群点都会破坏单均值概括'),
            size=13, color=GREY, o=0)

    # Step 1: Coincident centers
    sc.change(bi(f'With outer {{−2, 2}} and inner {{−1, 1}}, both classes average to {sep_centers[0][0]}, so every point ties and gets {sep_preds[0]}.',
                 f'outer {{−2, 2}} 与 inner {{−1, 1}} 的均值都是 {sep_centers[0][0]}，处处平局，4 个点全判为 {sep_preds[0]}。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Outlier pulls A mean from 1 to 34
    sc.change(bi(f'Adding outlier 100 to A (0, 2, 100) pulls its mean from 1 to {out_cA} while B stays at {out_cB}, so query 1 receives {out_pred}.',
                 f'给 A 类（0, 2）加入离群点 100，均值从 1 被拉到 {out_cA}，而 B 均值仍为 {out_cB}，查询点 1 反而判为 {out_pred}。'), {
        'r0-box': {'stroke': RED}, 'r0-v': {'fill': RED},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact boundary tie on 3x1 - x2 = 8
    sc.change(bi(f'On the unit-scale boundary 3x₁ − x₂ = 8, query (3, 1) has exact equal squared distances ({d_tie_A} = {d_tie_B}) and picks {pred_tie} by first appearance.',
                 f'在单位尺度边界 3x₁ − x₂ = 8 上，(3, 1) 距离平方精确相等（{d_tie_A} = {d_tie_B}），按训练首次出现选 {pred_tie}。'), {
        'r1-box': {'stroke': PURPLE}, 'r1-v': {'fill': PURPLE},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A mean minimizes within-class squared reconstruction error; that does not prove the classifier makes the fewest classification mistakes.',
                 '均值使类内平方重建误差最小；这并不证明分类错误最少。'), {
        'r2-box': {'stroke': BLUE}, 'r2-v': {'fill': BLUE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('centroids-boundary-and-scaling', scene_centroids_boundary_and_scaling),
                 ('coincident-centers-and-outlier', scene_coincident_centers_and_outlier)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
