import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('central-limit-theorem')
F = ns['F']
compare_binomial_cdf = ns['compare_binomial_cdf']

# Exact article cases
n1, p1, k1 = 100, F(1, 2), 60
ex1, ap1 = compare_binomial_cdf(n1, p1, k1)
ex1_f = float(ex1)                                          # 0.982400
err1 = abs(ex1_f - ap1)                                     # 0.000264
b1 = k1 + 0.5                                               # 60.5

n2, p2, k2 = 30, F(1, 100), 0
ex2, ap2 = compare_binomial_cdf(n2, p2, k2)
ex2_f = float(ex2)                                          # 0.739700
err2 = abs(ex2_f - ap2)                                     # 0.096514
b2 = k2 + 0.5                                               # 0.5

# Standard normal PDF helper for shape illustration
def std_pdf(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)

n_scale_a, n_scale_b = 10, 100
sd_a = 1.0 / math.sqrt(n_scale_a)
sd_b = 1.0 / math.sqrt(n_scale_b)

OUT = R / 'public' / 'anim' / 'central-limit-theorem'
dims = {}


def scene_clt_sqrt_n_scaling():
    sc = Scene(bi('Unscaled Mₙ collapses; √n scaling → Φ(z)', '不缩放的 Mₙ 坍缩；√n 缩放显现标准正态 Φ(z)'), h=308)

    # Left axes: Unscaled (M_n - μ)/σ shrinks as 1/√n
    ax1 = Axes(sc, 'ax1', x=42, y=74, w=146, h=120,
               xlim=(-1.2, 1.2), ylim=(0, 4.4),
               xticks=[-1, 0, 1], yticks=[0, 2, 4],
               xlabel='(M_n−μ)/σ', ylabel=' ', shown=False)
    sc.text('h1', 115, 45, bi('≈ N(0, 1/n), illustrative', '≈ N(0, 1/n) 示意'), size=13, color=BLUE, weight=700, o=0)

    xs1 = [-1.15 + 2.3 * i / 70 for i in range(71)]
    pts_n10 = [(ax1.X(x), ax1.Y(std_pdf(x / sd_a) / sd_a)) for x in xs1]
    pts_n100 = [(ax1.X(x), ax1.Y(std_pdf(x / sd_b) / sd_b)) for x in xs1]
    d_n10 = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_n10)
    d_n100 = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_n100)
    sc.path('c-n10', d_n10, fill='none', stroke=BLUE, sw=2.2, o=0)
    sc.path('c-n100', d_n100, fill='none', stroke=TEAL, sw=2.2, o=0)
    sc.text('l-n10', ax1.X(0.68), ax1.Y(1.1), f'n={n_scale_a}', size=13, color=BLUE, weight=700, o=0)
    sc.text('l-n100', ax1.X(0.55), ax1.Y(3.6), f'n={n_scale_b}', size=13, color=TEAL, weight=700, o=0)

    # Right axes: Rescaled Z_n = √n(M_n - μ)/σ -> standard normal CDF Φ(z)
    ax2 = Axes(sc, 'ax2', x=232, y=74, w=146, h=120,
               xlim=(-3.2, 3.2), ylim=(0, 1.1),
               xticks=[-2, 0, 2], yticks=[0, 0.5, 1],
               xlabel='z', ylabel='Φ(z)', shown=False)
    sc.text('h2', 304, 45, bi('Rescaled Z_n: CDF → Φ(z)', '缩放后 Z_n：CDF → Φ(z)'), size=13, color=PURPLE, weight=700, o=0)

    xs2 = [-3.1 + 6.2 * i / 70 for i in range(71)]
    pts_cdf = [(ax2.X(z), ax2.Y(0.5 * math.erfc(-z / math.sqrt(2)))) for z in xs2]
    d_cdf = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_cdf)
    sc.path('c-cdf', d_cdf, fill='none', stroke=PURPLE, sw=2.4, o=0)
    sc.line('c-mid', ax2.X(0), ax2.Y(0), ax2.X(0), ax2.Y(0.5), color=DIM, sw=1.2, dash='4 3', o=0)
    sc.circle('c-pt', ax2.X(0), ax2.Y(0.5), 4.2, fill=YELLOW, o=0)
    sc.text('c-lbl', ax2.X(1.3), ax2.Y(0.28), 'Φ(0)=0.5', size=13, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('i.i.d., 0 < σ² < ∞: Pr(Z_n ≤ z) → Φ(z) (CDF limit)',
               'i.i.d. 且 0 < σ² < ∞：Pr(Z_n ≤ z) → Φ(z)（分布收敛）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 10 unscaled
    s1 = ax1.show(1)
    s1.update({'h1': {'o': 1, 'fill': YELLOW}, 'c-n10': {'o': 1, 'stroke': YELLOW}, 'l-n10': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For i.i.d. observations with 0 < σ² < ∞, the sample mean M_n fluctuates with standard deviation σ/√n (n = {n_scale_a}).',
                 f'对独立同分布且 0 < σ² < ∞ 的观测，样本均值 M_n 的标准差为 σ/√n（先看 n = {n_scale_a}）。'), s1)

    # Step 2: n = 100 shrinks spread
    sc.change(bi(f'At n = {n_scale_b}, the spread shrinks by √({n_scale_b}/{n_scale_a})—without rescaling, M_n collapses toward the constant μ.',
                 f'到 n = {n_scale_b} 时波动宽度缩小为 1/√({n_scale_b}/{n_scale_a})——如果不缩放，M_n 会直接坍缩到常数 μ。'), {
        'h1': {'fill': BLUE}, 'c-n10': {'stroke': BLUE}, 'l-n10': {'fill': BLUE},
        'c-n100': {'o': 1, 'stroke': YELLOW}, 'l-n100': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rescale by √n / σ -> Z_n CDF approaches Φ(z)
    s3 = ax2.show(1)
    s3.update({
        'c-n100': {'stroke': TEAL}, 'l-n100': {'fill': TEAL},
        'h2': {'o': 1, 'fill': YELLOW}, 'c-cdf': {'o': 1, 'stroke': YELLOW},
        'c-mid': {'o': 1}, 'c-pt': {'o': 1}, 'c-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Multiplying by √n/σ forms Z_n = √n(M_n − μ)/σ with unit variance; its CDF Pr(Z_n ≤ z) converges to Φ(z).',
                 '乘以 √n/σ 得到单位方差的 Z_n = √n(M_n − μ)/σ，其累积分布 Pr(Z_n ≤ z) 趋近标准正态 Φ(z)。'), s3)

    # Step 4: Takeaway
    sc.change(bi('CLT is a CDF limit for rescaled sums under i.i.d. and 0 < σ² < ∞; individual observations do not become normal.',
                 '中心极限定理描述 i.i.d. 且 0 < σ² < ∞ 时标准化和的 CDF 极限，并不说明单次观测变成正态。'), {
        'h2': {'fill': PURPLE}, 'c-cdf': {'stroke': PURPLE}, 'c-lbl': {'fill': PURPLE}, 'c-pt': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exact_vs_normal_approx():
    sc = Scene(bi('Binomial CDF vs. continuity-corrected normal', '精确二项 CDF vs. 连续性校正正态近似'), h=308)

    # Case 1 card: n=100, p=0.5, K <= 60
    sc.rect('c1', 18, 52, 364, 84, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c1h', 30, 74, bi(f'n={n1}, p={float(p1):g}, K ≤ {k1} (boundary {b1:g})',
                              f'n={n1}, p={float(p1):g}, K ≤ {k1}（边界 {b1:g}）'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('c1e-l', 30, 98, bi('Exact', '精确值'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('c1e-b', 96, 86, 200 * ex1_f, 14, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=3, o=0)
    sc.text('c1e-v', 304, 98, f'{ex1_f:.4f}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.text('c1a-l', 30, 122, bi('Normal', '正态近似'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('c1a-b', 96, 110, 200 * ap1, 14, fill=BLUE, fill_opacity=0.6, stroke=BLUE, sw=1.2, rx=3, o=0)
    sc.text('c1a-v', 304, 122, f'{ap1:.4f}', size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Case 2 card: n=30, p=0.01, K = 0
    sc.rect('c2', 18, 148, 364, 86, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('c2h', 30, 170, bi(f'n={n2}, p={float(p2):g}, K = {k2} (boundary {b2:g})',
                              f'n={n2}, p={float(p2):g}, K = {k2}（边界 {b2:g}）'),
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('c2e-l', 30, 194, bi('Exact', '精确值'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('c2e-b', 96, 182, 200 * ex2_f, 14, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=3, o=0)
    sc.text('c2e-v', 304, 194, f'{ex2_f:.4f}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.text('c2a-l', 30, 218, bi('Normal', '正态近似'), size=13, color=GREY, anchor='start', o=0)
    sc.rect('c2a-b', 96, 206, 200 * ap2, 14, fill=RED, fill_opacity=0.6, stroke=RED, sw=1.2, rx=3, o=0)
    sc.text('c2a-v', 304, 218, f'{ap2:.4f}', size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi(f'|err|: {err1:.4f} vs. {err2:.4f} (“n={n2}” is no theorem)',
               f'绝对误差：{err1:.4f} vs. {err2:.4f}（“n={n2}”不是定理）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Symmetric case exact
    sc.change(bi(f'For n = {n1}, p = {float(p1):g}, exact binomial enumeration gives Pr(K ≤ {k1}) ≈ {ex1_f:.4f}.',
                 f'当 n = {n1}、p = {float(p1):g} 时，精确二项分布给出 Pr(K ≤ {k1}) ≈ {ex1_f:.4f}。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1h': {'o': 1},
        'c1e-l': {'o': 1}, 'c1e-b': {'o': 1, 'stroke': YELLOW}, 'c1e-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Symmetric case normal approximation
    sc.change(bi(f'With continuity boundary {b1:g}, the normal approximation gives {ap1:.4f} (error {err1:.4f})—close, yet still approximate.',
                 f'取连续性边界 {b1:g} 时，正态近似给出 {ap1:.4f}（误差 {err1:.4f}）：很接近，但仍是近似。'), {
        'c1e-b': {'stroke': TEAL}, 'c1e-v': {'fill': TEAL},
        'c1a-l': {'o': 1}, 'c1a-b': {'o': 1, 'stroke': YELLOW}, 'c1a-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Skewed rare-event case exact vs normal
    sc.change(bi(f'For n = {n2}, p = {float(p2):g}, exact Pr(K = {k2}) ≈ {ex2_f:.4f}, whereas the corrected normal gives {ap2:.4f} (error {err2:.4f}).',
                 f'当 n = {n2}、p = {float(p2):g} 时，精确 Pr(K = {k2}) ≈ {ex2_f:.4f}，校正正态近似却只得 {ap2:.4f}（误差 {err2:.4f}）。'), {
        'c1': {'stroke': TEAL}, 'c1a-b': {'stroke': BLUE}, 'c1a-v': {'fill': BLUE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2h': {'o': 1},
        'c2e-l': {'o': 1}, 'c2e-b': {'o': 1}, 'c2e-v': {'o': 1},
        'c2a-l': {'o': 1}, 'c2a-b': {'o': 1, 'stroke': YELLOW}, 'c2a-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Both cases satisfy i.i.d. and finite variance; finite-sample skewness means asymptotic validity does not guarantee accuracy at n = 30.',
                 '两个例子都满足独立同分布与有限方差；有限样本高度偏斜时，渐近成立并不保证 n = 30 时近似准确。'), {
        'c2': {'stroke': RED}, 'c2a-b': {'stroke': RED}, 'c2a-v': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('clt-sqrt-n-scaling', scene_clt_sqrt_n_scaling),
                 ('exact-vs-normal-approx', scene_exact_vs_normal_approx)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
