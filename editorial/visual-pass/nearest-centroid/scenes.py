import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nearest-centroid')
fit = ns['fit']
predict = ns['predict']
F = ns['F']
ORANGE = '#ffa657'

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
    sc = Scene(bi('Class centers, midline, and scale flip',
                  '类别均值中心、分界线与尺度翻转'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-3.0, 8.0), ylim=(-2.0, 3.5),
              xticks=[-2, 0, 2, 4, 6, 8], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    sc.line('bnd', ax.X(2.0), ax.Y(-2.0), ax.X(11.5 / 3.0), ax.Y(3.5),
            color=GREY, sw=1.8, dash='4 3', o=0)

    for i, (px, py) in enumerate(X[:2]):
        sc.circle(f'pa-{i}', ax.X(px), ax.Y(py), 4.0, fill=BLUE, fill_opacity=0.65, stroke=BLUE, o=0)
    for i, (px, py) in enumerate(X[2:]):
        sc.circle(f'pb-{i}', ax.X(px), ax.Y(py), 4.0, fill=ORANGE, fill_opacity=0.65, stroke=ORANGE, o=0)

    sc.circle('cA', ax.X(float(cA[0])), ax.Y(float(cA[1])), 6.0, fill=BLUE, stroke=BLUE, sw=1.6, o=0)
    sc.circle('cB', ax.X(float(cB[0])), ax.Y(float(cB[1])), 6.0, fill=ORANGE, stroke=ORANGE, sw=1.6, o=0)

    sc.circle('pq', ax.X(q_pt[0]), ax.Y(q_pt[1]), 5.0, fill=TEAL, o=0)
    sc.circle('pt', ax.X(tie_pt[0]), ax.Y(tie_pt[1]), 4.8, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi(f'A({cA[0]},{cA[1]})  B({cB[0]},{cB[1]})',
                              f'中心 A({cA[0]},{cA[1]}) B({cB[0]},{cB[1]})'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'raw: {d_raw_A} vs {d_raw_B} → {pred_raw_q}',
                              f'原尺度: {d_raw_A} 对 {d_raw_B} → {pred_raw_q}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'x₁ / 10: → {pred_sc_q}', f'x₁ 除 10: → {pred_sc_q}'),
            size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'{float(d_sc_A):.2f} vs {float(d_sc_B):.2f}',
                              f'{float(d_sc_A):.2f} 对 {float(d_sc_B):.2f}'),
            size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'(3, 1) tie → {pred_tie}', f'(3, 1) 平局 → {pred_tie}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('“Closer” depends on units; 1 mean = flat line',
               '“更近”取决于坐标尺度；单中心只画出直线边界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training points and centroids
    s1 = ax.show(1)
    s1.update({
        'pa-0': {'o': 1}, 'pa-1': {'o': 1}, 'pb-0': {'o': 1}, 'pb-1': {'o': 1},
        'cA': {'o': 1, 'stroke': YELLOW}, 'cB': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'In this made-up four-point dataset, class A averages to ({cA[0]}, {cA[1]}) and class B averages to ({cB[0]}, {cB[1]}); only those two centers are kept.',
                 f'在这个四点虚构数据集里，A 类平均中心为 ({cA[0]}, {cA[1]})，B 类平均中心为 ({cB[0]}, {cB[1]})；模型只保存这两个代表点。'), s1)

    # Step 2: Unit-scale boundary and query (2, 0) -> A
    sc.change(bi(f'In the original units, query (2, 0) is at squared distance {d_raw_A} from A and {d_raw_B} from B, so it goes to {pred_raw_q}, on its side of the line.',
                 f'在原始尺度下，查询点 (2, 0) 到两中心的距离平方分别是 {d_raw_A} 和 {d_raw_B}，所以归入 {pred_raw_q} 类。'), {
        'cA': {'stroke': BLUE}, 'cB': {'stroke': ORANGE},
        'bnd': {'o': 1, 'stroke': YELLOW}, 'pq': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Scale (10, 1) flips (2, 0) to B
    sc.change(bi(f'Dividing feature x₁ by 10 shrinks horizontal gaps, changing that query’s squared distances to {float(d_sc_A):.2f} vs {float(d_sc_B):.2f} and flipping it to {pred_sc_q}.',
                 f'把横轴特征 x₁ 除以 10 后，横向差距缩小，同一查询点的距离平方变成 {float(d_sc_A):.2f} 对 {float(d_sc_B):.2f}，结果翻转为 {pred_sc_q}。'), {
        'bnd': {'stroke': GREY}, 'pq': {'fill': ORANGE, 'stroke': YELLOW}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Boundary tie at (3, 1) -> A
    sc.change(bi(f'In raw units, point (3, 1) sits right on the boundary at squared distance {d_tie_A} to both centers, breaking the tie to {pred_tie} by training order.',
                 f'回到原始尺度，点 (3, 1) 恰好落在分界线上（到两中心距离平方皆为 {d_tie_A}），按训练首次出现顺序判归 {pred_tie}。'), {
        'pq': {'stroke': 'none'}, 'r2': {'fill': ORANGE}, 'r3': {'fill': ORANGE},
        'bnd': {'stroke': YELLOW}, 'pt': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope
    sc.change(bi('In this small example, “closest” requires chosen feature scales, and storing one center per class can only draw flat straight boundaries.',
                 '在这个小例子里，“最近”只有在选定特征尺度后才有意义，且每类只存一个中心只能画出平直分界线。'), {
        'bnd': {'stroke': GREY}, 'pt': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_coincident_centers_and_outlier():
    sc = Scene(bi('When one class average misleads',
                  '单个类别均值失灵的三种边界情形'), h=308)

    rows = [
        ('r0', 48, ORANGE,
         bi('Shared center at 0', '两类中心重合于 0'),
         bi(f'outer (−2, 2) & inner (−1, 1) → mean {sep_centers[0][0]}',
            f'外侧 (−2, 2) 与内侧 (−1, 1) 均值皆为 {sep_centers[0][0]}'),
         bi(f'all 4 → {sep_preds[0]}', f'全判 {sep_preds[0]}')),
        ('r1', 106, PURPLE,
         bi('One extreme outlier', '单个极端离群点'),
         bi(f'A (0, 2, 100) mean {out_cA} vs B (9, 11) mean {out_cB}',
            f'A (0, 2, 100) 均值 {out_cA} 对 B (9, 11) 均值 {out_cB}'),
         bi(f'query 1 → {out_pred}', f'查询 1 → {out_pred}')),
        ('r2', 164, BLUE,
         bi('Exact boundary tie', '分界线精确平局'),
         bi(f'query (3, 1): dist² = {d_tie_A} to A and {d_tie_B} to B',
            f'查询 (3, 1)：到 A 与 B 距离平方皆为 {d_tie_A}'),
         bi(f'order → {pred_tie}', f'按序 → {pred_tie}')),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 30, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-v', 370, y0 + 20, stat, size=13, color=col, weight=700, anchor='end', o=0)
        sc.text(f'{key}-s', 30, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)

    sc.rect('bar', 16, 228, 368, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Means shrink class spread, not mistake count',
               '均值只最小化类内平方距离，不保证最少分类错误'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('Nested symmetry or outliers break a 1-mean rule',
               '对称嵌套分布或离群点都会让单均值代表失灵'),
            size=13, color=GREY, o=0)

    # Step 1: Coincident centers
    sc.change(bi(f'Made-up stress tests: outer points −2 and 2, inner points −1 and 1, both average to zero. All four points tie and get {sep_preds[0]}.',
                 f'虚构的压力测试：外侧点 −2 和 2、内侧点 −1 和 1，均值都是零。四个点全部平局，都判为 {sep_preds[0]}。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Outlier pulls A mean from 1 to 34
    sc.change(bi(f'Adding one outlier at 100 drags class A’s center from 1 out to {out_cA} while B stays at {out_cB}, so query point one now goes to {out_pred}.',
                 f'给 A 类塞进一个离群值 100，会把它的中心从 1 拽到 {out_cA}（B 中心仍在 {out_cB}），结果查询点一改判给了 {out_pred}。'), {
        'r0-box': {'stroke': ORANGE}, 'r0-v': {'fill': ORANGE},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact boundary tie
    sc.change(bi(f'At boundary point (3, 1), exact arithmetic gives equal squared distances ({d_tie_A} vs {d_tie_B}), so the first-seen label {pred_tie} wins by convention.',
                 f'在分界点 (3, 1) 处，精确分数算出两类距离平方同为 {d_tie_A} 对 {d_tie_B}，只能按训练首次出现的约定判给 {pred_tie}。'), {
        'r1-box': {'stroke': PURPLE}, 'r1-v': {'fill': PURPLE},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In these built cases, a class average minimizes squared distance inside the class, not mistakes; nesting or outliers can break it.',
                 '在这些构造例子里，均值只最小化类内平方距离，不保证分类错误最少；嵌套对称和离群点都会让它失灵。'), {
        'r2-box': {'stroke': BLUE}, 'r2-v': {'fill': BLUE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('centroids-boundary-and-scaling', scene_centroids_boundary_and_scaling),
                 ('coincident-centers-and-outlier', scene_coincident_centers_and_outlier)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
