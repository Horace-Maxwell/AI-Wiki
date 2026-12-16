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
    sc = Scene(bi('Bell-curve area gives interval chances',
                  '钟形曲线下方的面积才是区间概率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=190, h=148,
              xlim=(3.5, 16.5), ylim=(0.0, 0.24),
              xticks=[6, 8, 10, 12, 14], yticks=[0, 0.1, 0.2],
              xlabel=bi('value', '数值'), ylabel=bi('density', '密度'), shown=False)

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
    sc.rect('card', 248, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 72, bi(f'Center {mu:g}, spread {sig:g}', f'中心 {mu:g}，标准差 {sig:g}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'variance = {var:g}', f'方差 = {var:g}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'[{lo1:g}, {hi1:g}]: {p_1sig:.4f}', f'[{lo1:g}, {hi1:g}]：{p_1sig:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'[{lo2:g}, {hi2:g}]: {p_2sig:.4f}', f'[{lo2:g}, {hi2:g}]：{p_2sig:.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'scaled: (x−{mu:g})/{sig:g}', f'标准化：(x−{mu:g})/{sig:g}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 370, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 248 + 19 + 5,
            bi('Chance is area under the curve, assuming a bell model',
               '区间概率是曲线下面积，且依赖高斯模型假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Curve N(10, 2^2) centered at mu = 10
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'ml': {'o': 1}, 'pk-l': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up example: a Gaussian bell curve centered at {mu:g} with spread (standard deviation) {sig:g} (variance {var:g}) peaks near {peak_2:.3f}.',
                 f'虚构例子：中心在 {mu:g}、标准差为 {sig:g}（方差 {var:g}）的高斯钟形曲线，峰值高度约为 {peak_2:.3f}。'), s1)

    # Step 2: ±1 sigma interval [8, 12] -> 0.6827
    sc.change(bi(f'Landing within one spread of the center ({lo1:g} to {hi1:g}) has chance {p_1sig:.4f} — the shaded area, not the curve’s height.',
                 f'落在中心两侧一倍标准差内（{lo1:g} 到 {hi1:g}）的概率约为 {p_1sig:.4f}——看的是阴影面积而非曲线高度。'), {
        'curve': {'stroke': BLUE}, 'pk-l': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'sh1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ±2 sigma interval [6, 14] -> 0.9545
    sc.change(bi(f'Widening to two spreads from the center ({lo2:g} to {hi2:g}) covers {p_2sig:.4f} of the area under this Gaussian model.',
                 f'把范围扩到中心两侧两倍标准差（{lo2:g} 到 {hi2:g}），在该高斯模型下面积占到约 {p_2sig:.4f}。'), {
        'r2': {'fill': TEAL}, 'sh2': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Standardize Z = (X - 10)/2
    sc.change(bi(f'Subtracting center {mu:g} and dividing by spread {sig:g} converts any bell-curve interval onto the standard 0-centered bell curve.',
                 f'减去中心 {mu:g} 再除以标准差 {sig:g}（标准化），就能把任意高斯区间换算到中心为 0 的标准曲线上。'), {
        'r3': {'fill': PURPLE}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Do not mix up spread and variance, and remember {p_1sig:.4f} and {p_2sig:.4f} hold for Gaussian models — not every dataset.',
                 f'别把标准差和方差弄混；也要记住 {p_1sig:.4f} 与 {p_2sig:.4f} 来自高斯假设，不是所有数据都满足。'), {
        'r4': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_logpdf_and_scale_effect():
    sc = Scene(bi('Halving spread doubles the peak height',
                  '标准差减半使峰值翻倍，远尾用对数防下溢'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=190, h=148,
              xlim=(4.0, 16.0), ylim=(0.0, 0.45),
              xticks=[6, 8, 10, 12, 14], yticks=[0, 0.2, 0.4],
              xlabel=bi('value', '数值'), ylabel=bi('density', '密度'), shown=False)

    xs = [4.0 + i * 0.2 for i in range(61)]
    ys2 = [math.exp(normal_logpdf(x, mu, sig)) for x in xs]
    ys1 = [math.exp(normal_logpdf(x, mu, sig1)) for x in xs]

    sc.polyline('c2', ax.pts(xs, ys2), color=BLUE, sw=2.4, o=0)
    sc.polyline('c1', ax.pts(xs, ys1), color=TEAL, sw=2.4, o=0)
    sc.circle('pk2', ax.X(mu), ax.Y(peak_2), 4.2, fill=BLUE, o=0)
    sc.circle('pk1', ax.X(mu), ax.Y(peak_1), 4.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 144, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 72, bi('Total area = 1', '曲线总面积 = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 100, bi(f'spread {sig:g}: {peak_2:.3f}', f'标准差 {sig:g}：峰值 {peak_2:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 126, bi(f'spread {sig1:g}: {peak_1:.3f}', f'标准差 {sig1:g}：峰值 {peak_1:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 318, 154, bi(f'At {z_far} spreads out:', f'距中心 {z_far} 倍标准差：'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'log density ≈ {logp_40:.0f}', f'对数密度 ≈ {logp_40:.0f}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 370, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 248 + 19 + 5,
            bi('Keep log-density in far tails; spread must be > 0',
               '远尾保留对数密度防下溢；标准差必须大于 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: sigma = 2 curve
    s1 = ax.show(1)
    s1.update({'c2': {'o': 1, 'stroke': YELLOW}, 'pk2': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Centered at {mu:g} with spread {sig:g}, the blue bell curve peaks near {peak_2:.3f} and encloses total area 1.',
                 f'中心在 {mu:g}、标准差为 {sig:g} 时，蓝色曲线的峰值约为 {peak_2:.3f}，下方总面积为 1。'), s1)

    # Step 2: Halving sigma to 1 doubles the peak height while preserving area 1
    sc.change(bi(f'Halving the spread from {sig:g} to {sig1:g} squeezes the bell inward and doubles its peak to {peak_1:.3f} so total area stays 1.',
                 f'把标准差从 {sig:g} 减半到 {sig1:g}，曲线向中心收拢、峰值翻倍到 {peak_1:.3f}，总面积依然保持 1。'), {
        'c2': {'stroke': BLUE}, 'pk2': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'c1': {'o': 1, 'stroke': YELLOW}, 'pk1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Far tail z = 40
    sc.change(bi(f'Far out at {z_far} spreads from center, the log-density is about {logp_40:.0f} — easy to store, while raw density rounds to 0.',
                 f'在远离中心 {z_far} 倍标准差处，对数密度约为 {logp_40:.0f}，可正常保存；若直接算密度则会下溢成 0。'), {
        'c1': {'stroke': TEAL}, 'pk1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Work in log-density first so tiny tail values do not vanish to zero, and always require a positive spread.',
                 '计算极小的概率密度时，应先用对数密度计算，以免下溢归零，并始终确保标准差为正数。'), {
        'r3': {'fill': GREY}, 'r4': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('standardize-and-intervals', scene_standardize_and_intervals),
                 ('logpdf-and-scale-effect', scene_logpdf_and_scale_effect)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
