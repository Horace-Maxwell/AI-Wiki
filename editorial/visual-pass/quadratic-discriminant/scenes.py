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
dist_adv = (q_a1 - q_b1) / 2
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
    sc = Scene(bi('Circular QDA boundary from equal centers',
                  '相同中心下的圆形 QDA 边界与先验消界'), h=308)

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
    sc.line('q2-ld', ax.X(2.05), ax.Y(-0.08), ax.X(2.22), ax.Y(-0.24), color=RED, sw=1.2, o=0)
    sc.text('q2-lbl', ax.X(2.26), ax.Y(-0.36), bi('> r*', '圆外'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 212, 50, 174, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 299, 70, f'|Σ_A|={det_a}, |Σ_B|={det_b}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 299, 95, f'r* = {r_bnd:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 299, 120, f'(0,0)→{ans_0["label"]} ({p_a0:.3f})',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 299, 144, f'(1,0)→{ans_1["label"]} ({p_a1:.3f})',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 299, 168, f'(2,0)→{ans_2["label"]} ({p_b2:.3f})',
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 299, 190, bi(f'prior B {prior_b_w}: {ans_w0["label"]} everywhere', f'B先验{prior_b_w}: 处处选{ans_w0["label"]}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('B exterior is non-convex; π_B/π_A > 4 removes circle',
               '外部 B 区域非凸；先验比 π_B/π_A > 4 会消除边界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Concentric classes A (±1,±1) and B (±2,±2) with same mean (0,0)
    s1 = ax.show(1)
    for idx in range(4):
        s1[f'pa-{idx}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pb-{idx}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'A at (±1, ±1) and B at (±2, ±2) share mean (0, 0), with ML covariances I (|Σ| = {det_a}) and 4I (|Σ| = {det_b}).',
                 f'A 位于 (±1, ±1)、B 位于 (±2, ±2)，均值均为 (0, 0)，ML 协方差分别为 I（|Σ| = {det_a}）与 4I（|Σ| = {det_b}）。'), s1)

    # Step 2: Circular boundary r* ~ 1.923
    s2 = {'ch': {'fill': GREY}, 'bnd': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW}}
    for idx in range(4):
        s2[f'pa-{idx}'] = {'stroke': BLUE}
        s2[f'pb-{idx}'] = {'stroke': TEAL}
    sc.change(bi(f'Equal priors yield a circular boundary at r* = √((8/3) log 4) ≈ {r_bnd:.3f}: A owns the inner disk and B owns the non-convex exterior.',
                 f'等先验给出半径 r* = √((8/3) log 4) ≈ {r_bnd:.3f} 的圆形边界：A 占内部圆盘，B 占非凸外部区域。'), s2)

    # Step 3: Query points (0,0), (1,0), (2,0)
    sc.change(bi(f'At (0, 0) and (1, 0), A wins ({p_a0:.3f} and {p_a1:.3f}); outside the circle at (2, 0), B wins ({p_b2:.3f}).',
                 f'(0, 0) 与 (1, 0) 判给 A（{p_a0:.3f} 与 {p_a1:.3f}）；圆外 (2, 0) 判给 B（{p_b2:.3f}）。'), {
        'bnd': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'q0': {'o': 1}, 'q1': {'o': 1}, 'q2': {'o': 1},
        'q2-ld': {'o': 1, 'stroke': YELLOW}, 'q2-lbl': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Prior ratio > 4 removes the boundary
    sc.change(bi(f'Raising prior weights to A:1, B:8 makes {ans_w0["label"]} win even at (0, 0) and everywhere: a prior change can eliminate the boundary.',
                 f'把先验权重改为 A:1、B:8 后，连原点 (0, 0) 也选 {ans_w0["label"]}，处处胜出：先验变化可以消除边界。'), {
        'bnd': {'stroke': DIM, 'o': 0.35},
        'q0': {'fill': YELLOW, 'stroke': WHITE}, 'q1': {'fill': BLUE, 'stroke': WHITE},
        'q2-ld': {'stroke': RED}, 'q2-lbl': {'fill': RED},
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_distance_vs_volume_term():
    sc = Scene(bi('At (1, 0): distance term vs volume term',
                  '(1, 0) 处拆解：距离项与对数体积项'), h=308)

    ax = Axes(sc, 'ax', x=52, y=58, w=328, h=132,
              xlim=(-0.6, 2.6), ylim=(-2.05, 0.25),
              xticks=[], yticks=[-2.0, -1.5, -1.0, -0.5, 0.0],
              xlabel='',
              ylabel=bi('log-score', '对数分数'), shown=False)
    sc.text('xl-t', 216, ax.Y(-2.05) + 35, bi('score component at (1, 0)', '(1, 0) 处分数分量'), size=13, color=GREY, o=0)

    # Zero line
    y0 = ax.Y(0.0)
    sc.line('zline', ax.X(-0.55), y0, ax.X(2.55), y0, color=GREY, sw=1.1, o=0)

    comps = [
        (bi('−½ dist²', '−½ 距离²'), dist_pen_a, dist_pen_b, f'−{abs(dist_pen_a):.2f}', f'−{abs(dist_pen_b):.3f}'),
        (bi('−½ log|Σ|', '−½ 体积项'), vol_pen_a, vol_pen_b, '0', f'−{abs(vol_pen_b):.2f}'),
        (bi('Total g', '总分 g'), dist_pen_a + vol_pen_a, dist_pen_b + vol_pen_b,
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

    sc.rect('lg1', 120, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 136, 50, bi('Class A (|Σ|=1)', 'A 类 (|Σ|=1)'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 240, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 256, 50, bi('Class B (|Σ|=16)', 'B 类 (|Σ|=16)'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'g_B − g_A = −{abs(diff_1):.3f} → A wins ({p_a1:.3f} vs {p_b1:.3f})',
               f'g_B − g_A = −{abs(diff_1):.3f} → A 胜出（{p_a1:.3f} 对 {p_b1:.3f}）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Distance alone would pick wide B despite lower density',
               '只看距离会选更宽的 B，尽管它的归一化密度更低'),
            size=13, color=GREY, o=0)

    # Step 1: Squared Mahalanobis distances favor B (1/4 vs 1)
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'zline': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
               'ba-0': {'o': 1, 'stroke': YELLOW}, 'la-0': {'o': 1, 'fill': YELLOW},
               'bb-0': {'o': 1, 'stroke': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'At (1, 0), squared Mahalanobis distances are {q_a1} for A and {q_b1} for B, giving B a distance advantage of +{dist_adv}.',
                 f'在 (1, 0) 处，A 的马氏距离平方为 {q_a1}、B 为 {q_b1}，单看距离 B 占 +{dist_adv} 的优势。'), s1)

    # Step 2: Volume determinant penalty -1/2 log|Sigma|
    sc.change(bi(f'Normalizing each Gaussian density adds −½ log|Σ|: 0 for A (|Σ| = {det_a}), but −log 4 ≈ −{abs(vol_pen_b):.2f} for wide B (|Σ| = {det_b}).',
                 f'按体积归一化密度加上 −½ log|Σ|：A 为 0（|Σ| = {det_a}），更宽的 B 则是 −log 4 ≈ −{abs(vol_pen_b):.2f}（|Σ| = {det_b}）。'), {
        'ba-0': {'stroke': BLUE}, 'la-0': {'fill': BLUE}, 'bb-0': {'stroke': TEAL}, 'lb-0': {'fill': TEAL},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'la-1': {'o': 1, 'fill': YELLOW},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Total log score -> A wins
    sc.change(bi(f'Summing both terms gives g_B − g_A ≈ −{abs(diff_1):.3f} < 0, so A wins with model posterior {p_a1:.6f} vs {p_b1:.6f}.',
                 f'两项相加得 g_B − g_A ≈ −{abs(diff_1):.3f} < 0，因此 A 胜出，模型后验为 {p_a1:.6f} 对 {p_b1:.6f}。'), {
        'ba-1': {'stroke': BLUE}, 'la-1': {'fill': BLUE}, 'bb-1': {'stroke': TEAL}, 'lb-1': {'fill': TEAL},
        'ba-2': {'o': 1, 'stroke': YELLOW}, 'la-2': {'o': 1, 'fill': YELLOW},
        'bb-2': {'o': 1, 'stroke': YELLOW}, 'lb-2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Ignoring the volume term gives the wide class an unfair advantage; this {p_a1:.6f} posterior belongs to the fitted model, not a held-out test.',
                 f'忽略体积项会让宽类别占便宜；{p_a1:.6f} 后验属于这个拟合模型，而非留出集性能估计。'), {
        'ba-2': {'stroke': BLUE}, 'la-2': {'fill': BLUE}, 'bb-2': {'stroke': TEAL}, 'lb-2': {'fill': TEAL},
        'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('circular-boundary-and-prior-vanishing', scene_circular_boundary_and_prior_vanishing),
                 ('distance-vs-volume-term', scene_distance_vs_volume_term)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
