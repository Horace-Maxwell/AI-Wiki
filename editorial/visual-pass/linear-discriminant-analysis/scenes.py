import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('linear-discriminant-analysis')
fit_lda = ns['fit_lda']
predict = ns['predict']

spread = ((2, 1), (-2, -1), (0, 1), (0, -1))
X = spread + tuple((x + 2, y) for x, y in spread)
y = ('A',) * 4 + ('B',) * 4
query = (1.5, 1.0)

equal = fit_lda(X, y)
freq_b = fit_lda(X, y, prior_weights={'A': 1, 'B': 4})
ridged = fit_lda(X, y, ridge=0.5)

res_eq = predict(equal, (query,))[0]
res_fb = predict(freq_b, (query,))[0]
res_rg = predict(ridged, (query,))[0]

# Boundary x2 = x1 - 1 + log(pi_B / pi_A) / 2
shift_fb = math.log(freq_b['priors'][1] / freq_b['priors'][0]) / 2.0
sig = equal['covariance']
l00 = math.sqrt(sig[0][0])
l10 = sig[1][0] / l00
l11 = math.sqrt(sig[1][1] - l10 * l10)

OUT = R / 'public' / 'anim' / 'linear-discriminant-analysis'
dims = {}


def ellipse_pts(ax, cx, cy, r=1.0, n=64):
    pts = []
    for i in range(n + 1):
        th = 2 * math.pi * i / n
        u, v = r * math.cos(th), r * math.sin(th)
        px = cx + l00 * u
        py = cy + l10 * u + l11 * v
        pts.append((ax.X(px), ax.Y(py)))
    return pts


def scene_shared_covariance_and_prior_shift():
    sc = Scene(bi('Shared covariance and prior-shifted boundary',
                  '共同协方差与先验平移的直线边界'), h=308)

    # Exact equal aspect ratio: 182 / 7.0 = 26 px/unit, 130 / 5.0 = 26 px/unit
    ax = Axes(sc, 'ax', x=46, y=58, w=182, h=130,
              xlim=(-2.5, 4.5), ylim=(-2.5, 2.5),
              xticks=[-2, 0, 2, 4], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # 1-sigma shared-covariance ellipses
    sc.polyline('ell-a', ellipse_pts(ax, 0.0, 0.0, 1.0), color=BLUE, sw=1.5, dash='3 2', o=0)
    sc.polyline('ell-b', ellipse_pts(ax, 2.0, 0.0, 1.0), color=TEAL, sw=1.5, dash='3 2', o=0)

    # Training points (hollow rings for B so overlapping A/B points both show)
    for idx, ((x1, x2), lab) in enumerate(zip(X, y)):
        if lab == 'A':
            sc.circle(f'pt-{idx}', ax.X(x1), ax.Y(x2), r=3.5, fill=BLUE, stroke=BLUE, o=0)
        else:
            sc.circle(f'pt-{idx}', ax.X(x1), ax.Y(x2), r=5.4, fill='none', stroke=TEAL, sw=1.8, o=0)

    # Class labels in clear space
    sc.text('la', ax.X(-1.8), ax.Y(1.75), 'A', size=13, color=BLUE, weight=700, o=0)
    sc.text('lb', ax.X(3.7), ax.Y(-1.75), 'B', size=13, color=TEAL, weight=700, o=0)

    # Equal-prior boundary: x2 = x1 - 1, clipped to xlim/ylim
    sc.line('bnd-eq', ax.X(-1.3), ax.Y(-2.3), ax.X(3.3), ax.Y(2.3),
            color=WHITE, sw=2.0, dash='5 3', o=0)

    # Shifted-prior boundary (B prior 0.8): x2 = x1 - 1 + log(4)/2
    sc.line('bnd-fb', ax.X(-2.0), ax.Y(-2.0 - 1.0 + shift_fb),
            ax.X(2.6), ax.Y(2.6 - 1.0 + shift_fb),
            color=RED, sw=2.0, dash='5 3', o=0)

    # Query point (1.5, 1)
    sc.circle('qry', ax.X(query[0]), ax.Y(query[1]), r=4.8, fill=YELLOW, stroke=WHITE, sw=1.2, o=0)
    sc.text('q-side', ax.X(1.5), ax.Y(1.85), '→ B', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 52, 148, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 72, bi(f'Query ({query[0]:g}, {query[1]:g})', f'查询 ({query[0]:g}, {query[1]:g})'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 98, bi('Equal priors:', '等先验：'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 312, 119, f'{res_eq["label"]} ({res_eq["probabilities"][0]:.3f})',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 147, bi('B prior 0.8:', 'B 先验 0.8：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 168, f'{res_fb["label"]} ({res_fb["probabilities"][1]:.3f})',
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Same Σ cancels quadratic term; priors shift the line',
               '共同 Σ 消去二次项；先验只平移直线边界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Shared-covariance clouds for A and B
    s1 = ax.show(1)
    for idx in range(len(X)):
        s1[f'pt-{idx}'] = {'o': 1}
    s1.update({'ell-a': {'o': 1, 'stroke': YELLOW}, 'ell-b': {'o': 1, 'stroke': YELLOW},
               'la': {'o': 1}, 'lb': {'o': 1}})
    sc.change(bi('Classes A at (0, 0) and B at (2, 0) share the same tilted ML covariance ((2, 1), (1, 1)), so features correlate within each class.',
                 'A 类中心 (0, 0) 与 B 类中心 (2, 0) 共享倾斜的 ML 协方差 ((2, 1), (1, 1))，类内两特征正相关。'), s1)

    # Step 2: Equal-prior straight boundary classifies (1.5, 1) as A
    sc.change(bi(f'With equal priors, the linear boundary 2x₁ − 2x₂ − 2 = 0 places ({query[0]:g}, {query[1]:g}) on A’s side (P(A) ≈ {res_eq["probabilities"][0]:.3f}).',
                 f'等先验时直线边界 2x₁ − 2x₂ − 2 = 0 把 ({query[0]:g}, {query[1]:g}) 判给 A（P(A) ≈ {res_eq["probabilities"][0]:.3f}）。'), {
        'ell-a': {'stroke': BLUE}, 'ell-b': {'stroke': TEAL},
        'bnd-eq': {'o': 1, 'stroke': YELLOW}, 'qry': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Shifting B prior to 0.8 moves boundary parallel; B wins
    sc.change(bi(f'Raising B’s prior to {freq_b["priors"][1]:g} adds log 4 and shifts the boundary parallel: ({query[0]:g}, {query[1]:g}) flips to B (P(B) ≈ {res_fb["probabilities"][1]:.3f}).',
                 f'把 B 先验提到 {freq_b["priors"][1]:g} 会加上 log 4 并平行移动边界：({query[0]:g}, {query[1]:g}) 改判为 B（P(B) ≈ {res_fb["probabilities"][1]:.3f}）。'), {
        'bnd-eq': {'stroke': WHITE}, 'r2': {'fill': BLUE},
        'bnd-fb': {'o': 1, 'stroke': YELLOW}, 'q-side': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Neither new data nor a new covariance was needed to move the boundary; this is a fitted Gaussian model, not a measured result from a sorting system.',
                 '移动边界既不需要新样本也不改变协方差；这是在检查拟合概率模型，不是分拣设备的实测结果。'), {
        'bnd-fb': {'stroke': RED}, 'qry': {'fill': TEAL, 'stroke': WHITE}, 'q-side': {'fill': TEAL},
        'r3': {'fill': RED}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_lda_priors_ridge_and_fisher():
    sc = Scene(bi(f'Posteriors at ({query[0]:g}, {query[1]:g}): priors and ridge',
                  f'({query[0]:g}, {query[1]:g}) 处后验：先验与岭项'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.0),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel='',
              ylabel=bi('posterior', '后验概率'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('model setting', '模型设定'), size=13, color=GREY, o=0)

    settings = [
        (bi('Equal (γ=0)', '等先验 γ=0'), res_eq['probabilities']),
        (bi('B=0.8 (γ=0)', 'B先验0.8 γ=0'), res_fb['probabilities']),
        (bi('Equal (γ=0.5)', '等先验 γ=0.5'), res_rg['probabilities']),
    ]

    for i, (lbl, (pa, pb)) in enumerate(settings):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)

        ya = ax.Y(pa)
        sc.rect(f'ba-{i}', cx - 32, ya, 20, ax.Y(0) - ya,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'la-{i}', cx - 22, ya - 6, f'{pa:.3f}', size=13, color=BLUE, weight=700, o=0)

        yb = ax.Y(pb)
        sc.rect(f'bb-{i}', cx + 12, yb, 20, ax.Y(0) - yb,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lb-{i}', cx + 22, yb - 6, f'{pb:.3f}', size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 124, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 140, 50, 'P(A|x)', size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 224, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 240, 50, 'P(B|x)', size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Fisher w* ∝ S_W⁻¹Δμ gives a direction, not priors/cut',
               'Fisher 方向 w* ∝ S_W⁻¹Δμ 只给方向，不给先验与阈值'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Ridge γI alters the model; S_W/n vs S_W/(n−K) differ',
               '岭项 γI 会改变模型；S_W/n 与 S_W/(n−K) 不可互换'),
            size=13, color=GREY, o=0)

    # Step 1: Equal priors (gamma = 0)
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
               'ba-0': {'o': 1, 'stroke': YELLOW}, 'la-0': {'o': 1, 'fill': YELLOW},
               'bb-0': {'o': 1, 'stroke': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'With equal priors and γ = 0, A wins at ({query[0]:g}, {query[1]:g}) with ({res_eq["probabilities"][0]:.3f}, {res_eq["probabilities"][1]:.3f}).',
                 f'等先验且 γ = 0 时，({query[0]:g}, {query[1]:g}) 处 A 胜出，后验为 ({res_eq["probabilities"][0]:.3f}, {res_eq["probabilities"][1]:.3f})。'), s1)

    # Step 2: Prior weights A:1, B:4
    sc.change(bi(f'Changing prior weights to A:1, B:4 flips the winner to B ({res_fb["probabilities"][0]:.3f}, {res_fb["probabilities"][1]:.3f}) without changing Σ.',
                 f'将先验权重改为 A:1、B:4 后不改协方差，胜者翻转为 B（{res_fb["probabilities"][0]:.3f}, {res_fb["probabilities"][1]:.3f}）。'), {
        'ba-0': {'stroke': BLUE}, 'la-0': {'fill': BLUE}, 'bb-0': {'stroke': TEAL}, 'lb-0': {'fill': TEAL},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'la-1': {'o': 1, 'fill': YELLOW},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Additive ridge gamma = 0.5 changes the fitted covariance and posteriors
    sc.change(bi(f'Adding diagonal ridge γ = 0.5 changes the covariance to ((2.5, 1), (1, 1.5)) and shifts equal-prior posteriors to ({res_rg["probabilities"][0]:.3f}, {res_rg["probabilities"][1]:.3f}).',
                 f'加上对角岭项 γ = 0.5 把协方差改为 ((2.5, 1), (1, 1.5))，等先验后验变为 ({res_rg["probabilities"][0]:.3f}, {res_rg["probabilities"][1]:.3f})。'), {
        'ba-1': {'stroke': BLUE}, 'la-1': {'fill': BLUE}, 'bb-1': {'stroke': TEAL}, 'lb-1': {'fill': TEAL},
        'ba-2': {'o': 1, 'stroke': YELLOW}, 'la-2': {'o': 1, 'fill': YELLOW},
        'bb-2': {'o': 1, 'stroke': YELLOW}, 'lb-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway on Fisher projection & denominator convention
    sc.change(bi('Fisher’s criterion supplies only a direction up to scale; posteriors and cuts depend on priors, ridge γI, and the covariance denominator.',
                 'Fisher 准则只确定到尺度的方向；后验概率与切分位置还依赖先验、岭项 γI 及协方差分母约定。'), {
        'ba-2': {'stroke': BLUE}, 'la-2': {'fill': BLUE}, 'bb-2': {'stroke': TEAL}, 'lb-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('shared-covariance-and-prior-shift', scene_shared_covariance_and_prior_shift),
                 ('lda-priors-ridge-and-fisher', scene_lda_priors_ridge_and_fisher)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
