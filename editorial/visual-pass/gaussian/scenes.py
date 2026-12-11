import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gaussian')
normal_logpdf = ns['normal_logpdf']
normal_cdf = ns['normal_cdf']
interval = ns['interval']

mu, sig = 10.0, 2.0
var = sig * sig
sig1 = 1.0
lo1, hi1 = mu - sig, mu + sig
lo2, hi2 = mu - 2 * sig, mu + 2 * sig
z_far = 40
p_1sig = interval(lo1, hi1, mu, sig)              # ~0.682689
p_2sig = interval(lo2, hi2, mu, sig)              # ~0.954500
peak_2 = math.exp(normal_logpdf(mu, mu, sig))     # ~0.199471
peak_1 = math.exp(normal_logpdf(mu, mu, sig1))    # ~0.398942
logp_40 = normal_logpdf(z_far)                    # ~-800.919

OUT = R / 'public' / 'anim' / 'gaussian'
dims = {}


def scene_standardize_and_intervals():
    sc = Scene(bi(f'N({mu:g}, {sig:g}²): area gives interval probability',
                  f'N({mu:g}, {sig:g}²)：曲线下面积才是区间概率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=190, h=148,
              xlim=(3.5, 16.5), ylim=(0.0, 0.24),
              xticks=[6, 8, 10, 12, 14], yticks=[0, 0.1, 0.2],
              xlabel='x', ylabel='p(x)', shown=False)

    xs_all = [4.0 + i * 0.2 for i in range(61)]
    ys_all = [math.exp(normal_logpdf(x, mu, sig)) for x in xs_all]

    # Shaded [6, 14] area (±2 sigma)
    xs2 = [lo2 + i * 0.2 for i in range(41)]
    pts2 = [(ax.X(lo2), ax.Y(0))] + ax.pts(xs2, [math.exp(normal_logpdf(x, mu, sig)) for x in xs2]) + [(ax.X(hi2), ax.Y(0))]
    d2 = 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in pts2) + ' Z'
    sc.path('sh2', d2, fill=PURPLE, fill_opacity=0.25, stroke='none', width=0, o=0)

    # Shaded [8, 12] area (±1 sigma)
    xs1 = [lo1 + i * 0.2 for i in range(21)]
    pts1 = [(ax.X(lo1), ax.Y(0))] + ax.pts(xs1, [math.exp(normal_logpdf(x, mu, sig)) for x in xs1]) + [(ax.X(hi1), ax.Y(0))]
    d1 = 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in pts1) + ' Z'
    sc.path('sh1', d1, fill=TEAL, fill_opacity=0.38, stroke='none', width=0, o=0)

    sc.polyline('curve', ax.pts(xs_all, ys_all), color=BLUE, sw=2.4, o=0)
    sc.line('ml', ax.X(mu), ax.Y(0), ax.X(mu), ax.Y(peak_2), color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.text('pk-l', ax.X(mu) + 6, ax.Y(peak_2) - 4, f'≈ {peak_2:.3f}', size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 250, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 72, f'N({mu:g}, {sig:g}²)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, f'μ={mu:g}, σ={sig:g} (σ²={var:g})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 124, f'[{lo1:g},{hi1:g}]: {p_1sig:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 318, 150, f'[{lo2:g},{hi2:g}]: {p_2sig:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 318, 178, f'Z = (X−{mu:g})/{sig:g}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar (matching en and zh)
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Interval prob = area; depends on Gaussian model',
               '区间概率是面积；结果依赖高斯模型假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Curve N(10, 2^2) centered at mu = 10
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1}, 'ml': {'o': 1}, 'pk-l': {'o': 1, 'fill': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For X ~ N({mu:g}, {sig:g}²) (variance σ² = {var:g}, std σ = {sig:g}), the density peaks at μ = {mu:g} with height ≈ {peak_2:.3f}.',
                 f'对 X ~ N({mu:g}, {sig:g}²)（方差 σ² = {var:g}、标准差 σ = {sig:g}），密度在 μ = {mu:g} 处达峰值 ≈ {peak_2:.3f}。'), s1)

    # Step 2: ±1 sigma interval [8, 12] -> 0.6827
    sc.change(bi(f'Shading [{lo1:g}, {hi1:g}] (±1σ) integrates to Φ(1) − Φ(−1) ≈ {p_1sig:.4f}—area, not endpoint height.',
                 f'阴影区间 [{lo1:g}, {hi1:g}]（±1σ）的面积为 Φ(1) − Φ(−1) ≈ {p_1sig:.4f}，概率来自面积而非端点高度。'), {
        'pk-l': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'sh1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ±2 sigma interval [6, 14] -> 0.9545
    sc.change(bi(f'Widening to [{lo2:g}, {hi2:g}] (±2σ) gives Φ(2) − Φ(−2) ≈ {p_2sig:.4f} under the Gaussian model.',
                 f'拓宽到 [{lo2:g}, {hi2:g}]（±2σ）时，高斯模型给出概率 Φ(2) − Φ(−2) ≈ {p_2sig:.4f}。'), {
        'r2': {'fill': TEAL}, 'sh2': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Standardize Z = (X - 10)/2 ~ N(0, 1)
    sc.change(bi(f'Standardizing Z = (X − {mu:g})/{sig:g} reduces any univariate Gaussian interval to standard normal Φ differences.',
                 f'标准化 Z = (X − {mu:g})/{sig:g} 可把任意一维高斯区间化为标准正态累积函数 Φ 之差。'), {
        'r3': {'fill': PURPLE}, 'r4': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Remember σ vs σ² in APIs, and note that {p_1sig:.4f} and {p_2sig:.4f} are Gaussian-model results, not distribution-free rules.',
                 f'注意区分参数 σ 与 σ²，且 {p_1sig:.4f} 与 {p_2sig:.4f} 属于高斯模型推论，并非对任意数据集的普适保证。'), {
        'r4': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_logpdf_and_scale_effect():
    sc = Scene(bi('Smaller σ, higher peak; logs avoid underflow', '缩小 σ 抬高峰值；对数密度避免下溢'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=190, h=148,
              xlim=(4.0, 16.0), ylim=(0.0, 0.45),
              xticks=[6, 8, 10, 12, 14], yticks=[0, 0.2, 0.4],
              xlabel='x', ylabel='p(x)', shown=False)

    xs = [4.0 + i * 0.2 for i in range(61)]
    ys2 = [math.exp(normal_logpdf(x, mu, sig)) for x in xs]
    ys1 = [math.exp(normal_logpdf(x, mu, sig1)) for x in xs]

    sc.polyline('c2', ax.pts(xs, ys2), color=BLUE, sw=2.4, o=0)
    sc.polyline('c1', ax.pts(xs, ys1), color=TEAL, sw=2.4, o=0)
    sc.circle('pk2', ax.X(mu), ax.Y(peak_2), 4.2, fill=BLUE, o=0)
    sc.circle('pk1', ax.X(mu), ax.Y(peak_1), 4.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 72, bi('Same area = 1', '总面积同为 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 100, bi(f'σ={sig:g}: peak {peak_2:.3f}', f'σ={sig:g}：峰值 {peak_2:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 126, bi(f'σ={sig1:g}: peak {peak_1:.3f}', f'σ={sig1:g}：峰值 {peak_1:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 318, 154, bi(f'Far tail z = {z_far}:', f'远尾 z = {z_far}：'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'log p ≈ {logp_40:.0f}', f'对数 ≈ {logp_40:.0f}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Use log-density in tails; require σ > 0',
               '远尾保留对数密度防下溢；须满足 σ > 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: sigma = 2 curve
    s1 = ax.show(1)
    s1.update({'c2': {'o': 1, 'stroke': YELLOW}, 'pk2': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With μ = {mu:g} and σ = {sig:g}, the bell curve peaks at ≈ {peak_2:.3f}, with total area 1.',
                 f'μ = {mu:g}、σ = {sig:g} 时曲线峰值约为 {peak_2:.3f}，曲线下总面积等于 1。'), s1)

    # Step 2: Halving sigma to 1 doubles the peak height while preserving area 1
    sc.change(bi(f'Halving σ from {sig:g} to {sig1:g} doubles the peak to ≈ {peak_1:.3f} so the total area stays exactly 1.',
                 f'把 σ 从 {sig:g} 减半到 {sig1:g}，峰值翻倍至 ≈ {peak_1:.3f}，总面积仍严格保持为 1。'), {
        'c2': {'stroke': BLUE}, 'pk2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'c1': {'o': 1, 'stroke': YELLOW}, 'pk1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Far tail z = 40 -> logpdf < -800 (no unverified exp(-801) number)
    sc.change(bi(f'At z = {z_far}, normal_logpdf({z_far}) ≈ {logp_40:.0f} stays representable, whereas exponentiating directly underflows to 0.',
                 f'在 z = {z_far} 处，normal_logpdf({z_far}) ≈ {logp_40:.0f} 仍可表示，而直接取指数会下溢成 0。'), {
        'c1': {'stroke': TEAL}, 'pk1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'r3': {'o': 1}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Compute log-density before exponentiating for small likelihoods, and always require positive finite σ.',
                 '面对极小似然值时应先算对数密度再按需取指数，并始终校验 σ 有限且为正。'), {
        'r4': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('standardize-and-intervals', scene_standardize_and_intervals),
                 ('logpdf-and-scale-effect', scene_logpdf_and_scale_effect)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
