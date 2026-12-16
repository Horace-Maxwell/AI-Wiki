import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('quadratic-discriminant')
fit_qda = ns['fit_qda']
classify = ns['classify']

corners = ((-1, -1), (-1, 1), (1, -1), (1, 1))
records = tuple(('A', u, v) for u, v in corners) + tuple(('B', 2 * u, 2 * v) for u, v in corners)
model = fit_qda(records)
weighted = fit_qda(records, prior_weights={'A': 1, 'B': 8})

det_a, det_b = model[0]['determinant'], model[1]['determinant']
ans_0 = classify(model, (0, 0))
ans_1 = classify(model, (1, 0))
ans_2 = classify(model, (2, 0))
ans_w0 = classify(weighted, (0, 0))

r_bnd = math.sqrt((8.0 / 3.0) * math.log(4.0))
q_a1, q_b1 = ans_1['squared_distances']
dist_pen_a = -float(q_a1) / 2.0
dist_pen_b = -float(q_b1) / 2.0
vol_pen_a = -0.5 * math.log(float(det_a))
vol_pen_b = -0.5 * math.log(float(det_b))
diff_1 = float(ans_1['scores'][1] - ans_1['scores'][0])
p_a0 = float(ans_0['probabilities'][0])
p_a1 = float(ans_1['probabilities'][0])
p_b1 = float(ans_1['probabilities'][1])
p_b2 = float(ans_2['probabilities'][1])
prior_b_w = weighted[1]['prior']

OUT = R / 'public' / 'anim' / 'quadratic-discriminant'
dims = {}


def circle_pts(ax, radius, n=72):
    return [(ax.X(radius * math.cos(2 * math.pi * i / n)),
             ax.Y(radius * math.sin(2 * math.pi * i / n))) for i in range(n + 1)]


def scene_circular_boundary_and_prior_vanishing():
    sc = Scene(bi('Same center, different spreads: a circle cut',
                  '中心相同、宽窄不同时，分界线会围成一圈'), h=308)

    # Exact equal aspect ratio: 150 / 5.6 = 26.79 px/unit
    ax = Axes(sc, 'ax', x=42, y=50, w=150, h=150,
              xlim=(-2.5, 3.1), ylim=(-2.8, 2.8),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # Circular boundary r = sqrt(8/3 * log 4) ~ 1.923
    sc.polyline('bnd', circle_pts(ax, r_bnd), color=PURPLE, sw=2.1, dash='5 3', o=0)

    # Training corners: A at (±1, ±1), B at (±2, ±2)
    for idx, (u, v) in enumerate(corners):
        sc.circle(f'pa-{idx}', ax.X(u), ax.Y(v), r=4.0, fill=BLUE, stroke=BLUE, o=0)
        sc.circle(f'pb-{idx}', ax.X(2 * u), ax.Y(2 * v), r=4.0, fill=TEAL, stroke=TEAL, o=0)

    # Query points along x1 axis: (0,0), (1,0), (2,0)
    sc.circle('q0', ax.X(0), ax.Y(0), r=4.2, fill=YELLOW, stroke=WHITE, sw=1.1, o=0)
    sc.circle('q1', ax.X(1), ax.Y(0), r=4.4, fill=YELLOW, stroke=WHITE, sw=1.1, o=0)
    sc.circle('q2', ax.X(2), ax.Y(0), r=4.4, fill=RED, stroke=WHITE, sw=1.1, o=0)
    sc.line('q2-ld', ax.X(2.14), ax.Y(0), ax.X(2.38), ax.Y(0), color=RED, sw=1.2, o=0)
    sc.text('q2-lbl', ax.X(2.44), ax.Y(0) + 4, 'B', size=13, color=RED, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 210, 50, 178, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 299, 70, bi(f'Spread size: A={det_a}, B={det_b}', f'铺开程度: A={det_a}, B={det_b}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 299, 95, bi(f'circle r* = {r_bnd:.3f}', f'分界半径 r* = {r_bnd:.3f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 299, 120, f'(0,0) → {ans_0["label"]} ({p_a0:.3f})',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 299, 144, f'(1,0) → {ans_1["label"]} ({p_a1:.3f})',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 299, 168, f'(2,0) → {ans_2["label"]} ({p_b2:.3f})',
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 299, 190, bi(f'B share {prior_b_w}: {ans_w0["label"]} everywhere', f'B占 {prior_b_w}: 处处选 {ans_w0["label"]}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Outer B surrounds A; high B odds erase the ring',
               '外圈 B 包住内圈 A；B 的先验太重时分界圆会消失'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Concentric classes A (±1,±1) and B (±2,±2) with same mean (0,0)
    s1 = ax.show(1)
    for idx in range(4):
        s1[f'pa-{idx}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pb-{idx}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('In this made-up example, tight group A at (±1, ±1) and wide group B at (±2, ±2) share the same center, zero.',
                 '在这个虚构例子里，紧凑的 A 组 (±1, ±1) 与宽散的 B 组 (±2, ±2) 中心都在原点。'), s1)

    # Step 2: Circular boundary r* ~ 1.923
    s2 = {'ch': {'fill': GREY}, 'bnd': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW}}
    for idx in range(4):
        s2[f'pa-{idx}'] = {'stroke': BLUE}
        s2[f'pb-{idx}'] = {'stroke': TEAL}
    sc.change(bi(f'With equal starting odds, their scores tie on a circle of radius {r_bnd:.3f}: tight A wins inside, while wide B owns everything outside.',
                 f'两边初始权重相等时，分界线是半径约 {r_bnd:.3f} 的圆：紧凑的 A 赢在圆内，宽散的 B 包揽圆外。'), s2)

    # Step 3: Query points (0,0), (1,0), (2,0)
    sc.change(bi(f'Inner points pick A ({p_a0:.3f} at the center, {p_a1:.3f} one unit right); out at two units right, outside the circle, B wins ({p_b2:.3f}).',
                 f'圆内判给 A（原点处 {p_a0:.3f}，往右一格 {p_a1:.3f}）；走到圆外往右两格处，B 反超胜出（{p_b2:.3f}）。'), {
        'bnd': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'q0': {'o': 1}, 'q1': {'o': 1}, 'q2': {'o': 1},
        'q2-ld': {'o': 1, 'stroke': YELLOW}, 'q2-lbl': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Prior ratio > 4 removes the boundary
    sc.change(bi(f'If B starts 8 times as common as A (share {prior_b_w}), {ans_w0["label"]} wins even at the center—shifting starting odds can erase a boundary.',
                 f'若 B 的初始比重是 A 的 8 倍（占 {prior_b_w}），连原点也会选 {ans_w0["label"]}：改变先验比重足以让分界线彻底消失。'), {
        'bnd': {'stroke': DIM, 'o': 0.35},
        'q0': {'fill': YELLOW, 'stroke': WHITE}, 'q1': {'fill': BLUE, 'stroke': WHITE},
        'q2-ld': {'stroke': RED}, 'q2-lbl': {'fill': RED},
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_distance_vs_volume_term():
    sc = Scene(bi('Why a wider group pays a spread penalty',
                  '为什么铺得太宽的组要扣一道“摊薄分”'), h=308)

    ax = Axes(sc, 'ax', x=52, y=58, w=328, h=132,
              xlim=(-0.6, 2.6), ylim=(-2.05, 0.25),
              xticks=[], yticks=[-2.0, -1.5, -1.0, -0.5, 0.0],
              xlabel='',
              ylabel=bi('log score', '对数得分'), shown=False)
    sc.text('xl-t', 216, ax.Y(-2.05) + 35, bi('score parts at (1, 0)', '(1, 0) 处的得分拆解'), size=13, color=GREY, o=0)

    # Zero line
    y0 = ax.Y(0.0)
    sc.line('zline', ax.X(-0.55), y0, ax.X(2.55), y0, color=GREY, sw=1.1, o=0)

    comps = [
        (bi('distance drag', '距离扣分'), dist_pen_a, dist_pen_b, f'−{abs(dist_pen_a):.2f}', f'−{abs(dist_pen_b):.3f}'),
        (bi('spread drag', '摊薄扣分'), vol_pen_a, vol_pen_b, '0', f'−{abs(vol_pen_b):.2f}'),
        (bi('total score', '合计总分'), dist_pen_a + vol_pen_a, dist_pen_b + vol_pen_b,
         f'−{abs(dist_pen_a + vol_pen_a):.2f}', f'−{abs(dist_pen_b + vol_pen_b):.2f}'),
    ]

    for i, (lbl, va, vb, ta, tb) in enumerate(comps):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(-2.05), cx, ax.Y(-2.05) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-2.05) + 17, lbl, size=13, color=GREY, o=0)

        ya = ax.Y(va)
        ha = max(2.0, ya - y0)
        sc.rect(f'ba-{i}', cx - 29, y0, 20, ha,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'la-{i}', cx - 19, y0 + ha + 14, ta, size=13, color=BLUE, weight=700, o=0)

        yb = ax.Y(vb)
        hb = max(2.0, yb - y0)
        sc.rect(f'bb-{i}', cx + 9, y0, 20, hb,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lb-{i}', cx + 19, y0 + hb + 14, tb, size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 112, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 126, 50, bi('Tight A (spread 1)', '紧凑 A (铺开 1)'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 240, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 254, 50, bi('Wide B (spread 16)', '宽散 B (铺开 16)'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'B − A = −{abs(diff_1):.3f} → A wins ({p_a1:.3f} vs {p_b1:.3f})',
               f'B − A = −{abs(diff_1):.3f} → A 胜出（{p_a1:.3f} 对 {p_b1:.3f}）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Distance alone would pick wide B despite thinner height',
               '只看相对距离会错选宽散的 B，忽略密度已被摊薄'),
            size=13, color=GREY, o=0)

    # Step 1: Scaled distances favor B (1/4 vs 1)
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'zline': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
               'ba-0': {'o': 1, 'stroke': YELLOW}, 'la-0': {'o': 1, 'fill': YELLOW},
               'bb-0': {'o': 1, 'stroke': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'At (1, 0), measuring distance in each group’s own spread makes wide B look closer than tight A: drag −{abs(dist_pen_b):.3f} vs −{abs(dist_pen_a):.2f}.',
                 f'在 (1, 0) 处，按各自宽度量距离时，宽散的 B 反而显得更近：距离扣分仅 −{abs(dist_pen_b):.3f}，A 扣 −{abs(dist_pen_a):.2f}。'), s1)

    # Step 2: Volume penalty
    sc.change(bi(f'Spreading probability over a spread size of {det_b} instead of {det_a} thins B’s height, adding spread penalty −{abs(vol_pen_b):.2f} while A pays 0.',
                 f'总概率相同时，铺开程度 {det_b}（A 为 {det_a}）会把密度高度摊薄：B 多扣 −{abs(vol_pen_b):.2f}，A 扣 0。'), {
        'ba-0': {'stroke': BLUE}, 'la-0': {'fill': BLUE}, 'bb-0': {'stroke': TEAL}, 'lb-0': {'fill': TEAL},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'la-1': {'o': 1, 'fill': YELLOW},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Total log score -> A wins
    sc.change(bi(f'Adding both parts leaves B behind A by {abs(diff_1):.3f}, so tight A wins with fitted-model chance {p_a1:.3f} against {p_b1:.3f}.',
                 f'两项加总后 B 比 A 低 {abs(diff_1):.3f}，因此紧凑的 A 以模型概率 {p_a1:.3f} 对 {p_b1:.3f} 胜出。'), {
        'ba-1': {'stroke': BLUE}, 'la-1': {'fill': BLUE}, 'bb-1': {'stroke': TEAL}, 'lb-1': {'fill': TEAL},
        'ba-2': {'o': 1, 'stroke': YELLOW}, 'la-2': {'o': 1, 'fill': YELLOW},
        'bb-2': {'o': 1, 'stroke': YELLOW}, 'lb-2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Leaving out the spread penalty unfairly favors wide groups—and this {p_a1:.3f} chance describes the fitted formula, not a new-data test.',
                 f'漏掉摊薄扣分会偏袒宽散组；而这里的 {p_a1:.3f} 只是当前拟合公式给出的概率，并非新数据实测结果。'), {
        'ba-2': {'stroke': BLUE}, 'la-2': {'fill': BLUE}, 'bb-2': {'stroke': TEAL}, 'lb-2': {'fill': TEAL},
        'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('circular-boundary-and-prior-vanishing', scene_circular_boundary_and_prior_vanishing),
                 ('distance-vs-volume-term', scene_distance_vs_volume_term)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
