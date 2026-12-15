import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robust-regression')
fit = ns['fit']
least_squares = ns['least_squares']
score = ns['score']
prepare = ns['prepare']

# Scene 1: location (0, 1, 1, 2, 100) and flat (-10, 10)
loc100 = tuple((1, y) for y in (0, 1, 1, 2, 100))
loc10k = tuple((1, y) for y in (0, 1, 1, 2, 10000))
m100 = fit(loc100)
m10k = fit(loc10k)
ols100 = least_squares(loc100)
ols10k = least_squares(loc10k)
beta_loc = m100['coefficient']  # 4/3

flat_rows = ((1, -10), (1, 10))
m_flat = fit(flat_rows)
f_lo, f_hi = m_flat['minimizers']
f_mid = m_flat['coefficient']

# Scene 2: high-leverage ((1, 1), (2, 2), (100, 1000))
lev_rows = ((1, 1), (2, 2), (100, 1000))
m_lev = fit(lev_rows)
ols_lev = least_squares(lev_rows)
beta_lev = m_lev['coefficient']  # 99997/10000
c1_lev = 1 * max(F(-1), min(F(1), 1 * beta_lev - 1))
c2_lev = 2 * max(F(-1), min(F(1), 2 * beta_lev - 2))
r3_lev = 100 * beta_lev - 1000
c3_lev = 100 * max(F(-1), min(F(1), r3_lev))

OUT = R / 'public' / 'anim' / 'robust-regression'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_huber_score_knots_and_flat_interval():
    sc = Scene(bi('Huber score G(β): unique root vs flat interval',
                  'Huber 得分 G(β)：唯一零点与平坦最小化区间'), h=308)

    ax = Axes(sc, 'ax', x=44, y=52, w=174, h=136,
              xlim=(-10.5, 10.5), ylim=(-5.5, 4.5),
              xticks=[-10, -5, 0, 5, 10], yticks=[-4, -2, 0, 2, 4],
              xlabel='β', ylabel='G(β)', shown=False)

    # Zero line
    sc.line('zline', ax.X(-10.5), ax.Y(0), ax.X(10.5), ax.Y(0), color=DIM, sw=1.3, dash='4 3', o=0)

    # Piecewise-linear G(beta) for (0, 1, 1, 2, 100), c=1 on [-10, 10]
    data100 = prepare(loc100)
    bxs = [F(-10), F(-1), F(0), F(1), F(2), F(3), F(10)]
    gys = [float(score(data100, b, F(1))) for b in bxs]
    sc.polyline('g-loc', ax.pts([float(b) for b in bxs], gys), color=BLUE, sw=2.3, o=0)

    # Unique zero at beta = 4/3
    sc.circle('root', ax.X(float(beta_loc)), ax.Y(0), r=4.8, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.text('root-l', ax.X(float(beta_loc)) + 8, ax.Y(0) + 16, f'β={beta_loc}',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Full flat zero interval [-9, 9] for (-10, 10)
    sc.line('g-flat', ax.X(float(f_lo)), ax.Y(0), ax.X(float(f_hi)), ax.Y(0), color=PURPLE, sw=3.2, o=0)
    sc.circle('f-lo', ax.X(float(f_lo)), ax.Y(0), r=4.0, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('f-hi', ax.X(float(f_hi)), ax.Y(0), r=4.0, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.text('flat-l', ax.X(-9.6), ax.Y(1.8), bi(f'flat [{sminus(f_lo)},{f_hi}]', f'平区间 [{sminus(f_lo)},{f_hi}]'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 224, 48, 170, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('Exact knot solver', '精确折点求解'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, f'G({beta_loc}) = {m100["score"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 309, 116, bi(f'100→10000: {m10k["coefficient"]}', f'100→10000 仍 {m10k["coefficient"]}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 309, 138, bi(f'OLS {ols100}→{ols10k}', f'均值 {ols100}→{ols10k}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 309, 164, bi(f'−10,10: [{sminus(f_lo)}, {f_hi}]', f'−10,10: [{sminus(f_lo)}, {f_hi}]'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 309, 186, bi(f'Midpoint = {f_mid}', f'返回中点 {f_mid}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('G(β) is piecewise linear; report flat intervals too',
               'G(β) 分段线性；多解时须报告整个平区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Piecewise-linear G(beta) crosses zero at 4/3
    s1 = ax.show(1)
    s1.update({'zline': {'o': 1}, 'g-loc': {'o': 1, 'stroke': YELLOW},
               'root': {'o': 1, 'fill': YELLOW}, 'root-l': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On (0, 1, 1, 2, 100) with c = 1, the piecewise-linear score G(β) crosses zero at exact β = {beta_loc} (G = {m100["score"]}).',
                 f'在 (0, 1, 1, 2, 100)、c = 1 下，分段线性得分 G(β) 在精确值 β = {beta_loc} 处过零（G = {m100["score"]}）。'), s1)

    # Step 2: Replacing 100 by 10000 keeps exact 4/3
    sc.change(bi(f'Replacing 100 with 10000 leaves its clipped score at −1, so the zero crossing stays β = {m10k["coefficient"]} while OLS jumps from {ols100} to {ols10k}.',
                 f'把 100 换成 10000 后其截断得分仍是 −1，过零点保持 β = {m10k["coefficient"]}，而最小二乘从 {ols100} 跳到 {ols10k}。'), {
        'g-loc': {'stroke': BLUE}, 'root': {'fill': TEAL}, 'root-l': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'r2': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Flat interval [-9, 9] on (-10, 10)
    sc.change(bi(f'On (−10, 10) with c = 1, G(β) = 0 across the entire interval [{sminus(f_lo)}, {f_hi}]; the solver returns that full interval and midpoint {f_mid}.',
                 f'在 (−10, 10)、c = 1 上，G(β) 在整个区间 [{sminus(f_lo)}, {f_hi}] 恒为零；求解器返回完整区间及中点 {f_mid}。'), {
        'r2': {'fill': BLUE}, 'r5': {'fill': RED},
        'g-flat': {'o': 1, 'stroke': YELLOW}, 'f-lo': {'o': 1, 'fill': YELLOW}, 'f-hi': {'o': 1, 'fill': YELLOW},
        'flat-l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Evaluating G(β) at exact rational knots finds the full minimizing interval without iterative tolerances or hiding nonuniqueness.',
                 '在精确有理折点上计算 G(β) 无需迭代容差，也能把非唯一最小化区间完整呈现出来。'), {
        'g-flat': {'stroke': PURPLE}, 'f-lo': {'fill': PURPLE}, 'f-hi': {'fill': PURPLE}, 'flat-l': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_response_outlier_vs_high_leverage():
    sc = Scene(bi('Clipped residual vs high-leverage slope',
                  '截断残差防护 vs 高杠杆点拉偏斜率'), h=318)

    ax = Axes(sc, 'ax', x=44, y=54, w=164, h=124,
              xlim=(-0.6, 2.6), ylim=(0, 12.0),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel='', ylabel=bi('estimate β', '估计值 β'), shown=False)
    sc.text('xl-t', 126, ax.Y(0) + 46, bi('regime', '场景'), size=13, color=GREY, o=0)

    # Intended slope / level reference = 1
    sc.line('ref1', ax.X(-0.5), ax.Y(1), ax.X(2.5), ax.Y(1), color=DIM, sw=1.2, dash='4 3', o=0)

    bars = [
        (bi('loc', '位置'), float(beta_loc), f'{beta_loc}', TEAL, 16),
        (bi('lev OLS', '杠杆OLS'), float(ols_lev), f'≈{float(ols_lev):.2f}', BLUE, 30),
        (bi('lev Hub', '杠杆Hub'), float(beta_lev), f'≈{float(beta_lev):.2f}', RED, 16),
    ]
    for i, (lbl, val, txt, col, yoff) in enumerate(bars):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card (widened for Lev Huber: 99997/10000 margin)
    sc.rect('card', 214, 48, 180, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 304, 68, bi('Score balance aᵢψ(rᵢ)', '得分平衡 aᵢψ(rᵢ)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 304, 94, bi(f'Loc Huber: {beta_loc}', f'位置 Huber: {beta_loc}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 304, 118, bi(f'Lev OLS: {ols_lev}', f'杠杆 OLS: {ols_lev}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 304, 142, bi(f'Lev Huber: {beta_lev}', f'杠杆 Hub: {beta_lev}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 304, 166, f'{c1_lev}+{c2_lev}+100({sminus(float(r3_lev))})=0', size=13, color=RED, o=0)
    sc.text('r5', 304, 188, bi('ψ bounded, aᵢ is not', 'ψ 有界，但 aᵢ 无界'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Residual robustness ≠ immunity to high-leverage x',
               '对残差稳健 ≠ 抵抗高杠杆预测变量污染'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Location Huber stays at 4/3 near 1
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'ref1': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'For location data (aᵢ = 1), every observation contributes at most c = 1, keeping Huber at {beta_loc} near the bulk of readings.',
                 f'在位置估计（aᵢ = 1）中，每条观测对得分贡献至多为 c = 1，使 Huber 稳定在 {beta_loc} 附近。'), s1)

    # Step 2: High-leverage ((1,1), (2,2), (100,1000)) pulls OLS to 6667/667
    sc.change(bi(f'On ((1, 1), (2, 2), (100, 1000)), OLS abandons the slope-1 pair and jumps to {ols_lev} (≈ {float(ols_lev):.2f}).',
                 f'在 ((1, 1), (2, 2), (100, 1000)) 上，最小二乘偏离斜率 1 的两点，跳升至 {ols_lev}（约 {float(ols_lev):.2f}）。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Huber also jumps to 99997/10000 because a_i = 100 multiplies psi
    sc.change(bi(f'Huber also moves to {beta_lev} (≈ {float(beta_lev):.4f}): clipped terms {c1_lev} + {c2_lev} cancel 100 × ({sminus(float(r3_lev))}) = {sminus(c3_lev)} exactly.',
                 f'Huber 同样被拉到 {beta_lev}（约 {float(beta_lev):.4f}）：截断项 {c1_lev} + {c2_lev} 与 100×({sminus(float(r3_lev))}) = {sminus(c3_lev)} 恰好抵消。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Clipping ψ bounds residual scores, not predictor leverage aᵢ; a tiny residual at an influential point does not prove it is reliable.',
                 '截断 ψ 仅限制残差得分，不限制高杠杆乘子 aᵢ；有影响力的点残差很小，并不证明它可靠。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('huber-score-knots-and-flat-interval', scene_huber_score_knots_and_flat_interval),
                 ('response-outlier-vs-high-leverage', scene_response_outlier_vs_high_leverage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
