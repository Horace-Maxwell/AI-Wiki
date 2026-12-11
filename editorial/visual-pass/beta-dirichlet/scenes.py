import json, math, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('beta-dirichlet')
beta_logpdf = ns['beta_logpdf']
dirichlet_moments = ns['dirichlet_moments']

# Exact / computed values from article functions
b22_peak = math.exp(beta_logpdf(0.5, 2, 2))                     # 1.5
b11_val = math.exp(beta_logpdf(0.5, 1, 1))                      # 1.0
# Exact integral of 6x(1-x) = [3x^2 - 2x^3] from 1/4 to 3/4
lo_q, hi_q = Fraction(1, 4), Fraction(3, 4)
def beta22_cdf(x):
    return 3 * x**2 - 2 * x**3
p_mid_frac = beta22_cdf(hi_q) - beta22_cdf(lo_q)                # 11/16
p_mid_f = float(p_mid_frac)                                     # 0.6875

alpha_lo = (2, 3, 5)
alpha_hi = (20, 30, 50)
a0_lo = sum(alpha_lo)                                           # 10
a0_hi = sum(alpha_hi)                                           # 100
mean_lo, cov_lo = dirichlet_moments(alpha_lo)                   # [0.2, 0.3, 0.5]
mean_hi, cov_hi = dirichlet_moments(alpha_hi)                   # [0.2, 0.3, 0.5]
var0_lo = cov_lo[0][0]                                          # 0.16 / 11
var0_hi = cov_hi[0][0]                                          # 0.16 / 101
cov01_lo = cov_lo[0][1]                                         # -0.06 / 11
shrink_frac = Fraction(a0_lo + 1, a0_hi + 1)                    # 11/101

OUT = R / 'public' / 'anim' / 'beta-dirichlet'
dims = {}


def scene_beta_shapes_and_density():
    sc = Scene(bi('Beta shapes: density > 1, area is probability', 'Beta 形状：密度可大于 1，面积才是概率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=322, h=150,
              xlim=(0.0, 1.0), ylim=(0.0, 2.5),
              xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 0.5, 1, 1.5, 2],
              xlabel='x', ylabel='f(x)', shown=False)

    # Beta(1,1) horizontal line at y = 1
    sc.line('b11', ax.X(0), ax.Y(b11_val), ax.X(1), ax.Y(b11_val), color=GREY, sw=2.0, dash='5 3', o=0)
    sc.text('b11-l', ax.X(0.50), ax.Y(b11_val) - 4, 'Beta(1,1)', size=13, color=GREY, weight=700, o=0)

    # Beta(2,2) curve + shaded area on [0.25, 0.75]
    xs22 = [0.005 + 0.99 * i / 80 for i in range(81)]
    pts22 = [(ax.X(x), ax.Y(math.exp(beta_logpdf(x, 2, 2)))) for x in xs22]
    d22 = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts22)
    sc.path('b22', d22, fill='none', stroke=BLUE, sw=2.4, o=0)
    sc.circle('pk', ax.X(0.5), ax.Y(b22_peak), 4.5, fill=YELLOW, o=0)
    sc.text('pk-l', ax.X(0.5), ax.Y(b22_peak) - 10, f'Beta(2,2): f(0.5) = {b22_peak:g}',
            size=13, color=BLUE, weight=700, o=0)

    # Shaded region [0.25, 0.75] under Beta(2,2)
    xs_sub = [float(lo_q) + float(hi_q - lo_q) * i / 40 for i in range(41)]
    poly_pts = [(ax.X(float(lo_q)), ax.Y(0))] + \
               [(ax.X(x), ax.Y(math.exp(beta_logpdf(x, 2, 2)))) for x in xs_sub] + \
               [(ax.X(float(hi_q)), ax.Y(0))]
    d_area = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in poly_pts) + ' Z'
    sc.path('area', d_area, fill=TEAL, fill_opacity=0.35, stroke=TEAL, sw=1.4, o=0)
    sc.text('area-l', ax.X(0.5), ax.Y(0.30), bi(f'area = {p_mid_frac}', f'面积 = {p_mid_frac}'),
            size=13, color=TEAL, weight=700, o=0)

    # Beta(0.5, 0.5) U-shape clipped to y <= 2.45
    xs05 = [0.02 + 0.96 * i / 80 for i in range(81)]
    pts05 = [(ax.X(x), ax.Y(min(2.45, math.exp(beta_logpdf(x, 0.5, 0.5))))) for x in xs05]
    d05 = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts05)
    sc.path('b05', d05, fill='none', stroke=PURPLE, sw=2.2, o=0)
    sc.text('b05-l', ax.X(0.18), ax.Y(2.15), 'Beta(0.5,0.5)', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('a, b > 0: density integrates to 1; draws lie in (0, 1) a.s.',
               'a, b > 0：密度积分为 1；抽样几乎必然落在 (0, 1) 内'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Beta(1,1) uniform
    s1 = ax.show(1)
    s1.update({'b11': {'o': 1, 'stroke': YELLOW}, 'b11-l': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Beta(1, 1) is uniform on (0, 1) with constant density {b11_val:g}.',
                 f'Beta(1, 1) 是 (0, 1) 上的均匀分布，密度恒等于 {b11_val:g}。'), s1)

    # Step 2: Beta(2,2) peaks at 1.5
    sc.change(bi(f'Beta(2, 2) peaks at x = 0.5 with density {b22_peak:g} > 1—valid because density is not a probability.',
                 f'Beta(2, 2) 在 x = 0.5 处密度达 {b22_peak:g} > 1：这完全合法，因为密度不是概率。'), {
        'b11': {'stroke': GREY}, 'b11-l': {'fill': GREY},
        'b22': {'o': 1, 'stroke': YELLOW}, 'pk': {'o': 1}, 'pk-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Interval [1/4, 3/4] has area 11/16
    sc.change(bi(f'Integrating Beta(2, 2) over [{lo_q}, {hi_q}] gives exact probability {p_mid_frac} ({p_mid_f:.4f}), not {b22_peak:g}.',
                 f'对 Beta(2, 2) 在 [{lo_q}, {hi_q}] 上积分得精确概率 {p_mid_frac}（{p_mid_f:.4f}），而不是中点密度 {b22_peak:g}。'), {
        'b22': {'stroke': BLUE}, 'pk': {'fill': BLUE}, 'pk-l': {'fill': BLUE},
        'area': {'o': 1}, 'area-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Beta(0.5, 0.5) diverges at endpoints
    sc.change(bi('When a, b < 1, Beta(0.5, 0.5) diverges near 0 and 1, yet stays integrable with zero mass at the endpoints.',
                 '当 a, b < 1 时，Beta(0.5, 0.5) 在 0 和 1 附近发散，但仍可积，且两端点本身概率为零。'), {
        'area-l': {'fill': TEAL},
        'b05': {'o': 1, 'stroke': YELLOW}, 'b05-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Positive shapes a, b > 0 keep endpoint singularities integrable; Beta has no atoms, so draws lie in (0, 1) almost surely.',
                 '正形状参数 a, b > 0 保证端点奇异性仍可积；Beta 无原子概率，抽样几乎必然落在 (0, 1) 内。'), {
        'b05': {'stroke': PURPLE}, 'b05-l': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_concentration_vs_mean():
    sc = Scene(bi('Fixed mean μ: larger α₀ shrinks variance', '均值比例 μ 固定时，总浓度 α₀ 越大方差越小'), h=308)

    # Top strip: shared mean proportions bar chart
    sc.text('mh', 200, 52,
            bi(f'Shared mean μ = ({mean_lo[0]:g}, {mean_lo[1]:g}, {mean_lo[2]:g})',
               f'共享均值比例 μ = ({mean_lo[0]:g}, {mean_lo[1]:g}, {mean_lo[2]:g})'),
            size=13, color=WHITE, weight=700, o=0)

    bar_x0, bar_w = 40, 320
    seg_colors = [BLUE, TEAL, PURPLE]
    cur_x = bar_x0
    for i, m in enumerate(mean_lo):
        sw_i = bar_w * m
        sc.rect(f'seg-{i}', cur_x, 62, sw_i, 28, fill=seg_colors[i], fill_opacity=0.45,
                stroke=seg_colors[i], sw=1.4, rx=4, o=0)
        sc.text(f'segl-{i}', cur_x + sw_i / 2, 81, f'μ_{i+1}={m:g}',
                size=13, color=WHITE, weight=700, o=0)
        cur_x += sw_i

    # Two comparison cards: alpha=(2,3,5) vs alpha=(20,30,50)
    sc.rect('c1', 18, 112, 174, 118, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('c1a', 105, 134, f'α = {alpha_lo}', size=13, color=BLUE, weight=700, o=0)
    sc.text('c1b', 105, 156, f'α_0 = {a0_lo}', size=13, color=GREY, o=0)
    sc.text('c1c', 105, 180, f'Var(X_1) = {var0_lo:.4f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1d', 105, 202, f'Cov(X_1,X_2) = {cov01_lo:.4f}', size=13, color=RED, weight=700, o=0)
    sc.text('c1e', 105, 222, f'0.16 / {a0_lo + 1}', size=13, color=GREY, o=0)

    sc.rect('c2', 208, 112, 174, 118, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c2a', 295, 134, f'α = {alpha_hi}', size=13, color=TEAL, weight=700, o=0)
    sc.text('c2b', 295, 156, f'α_0 = {a0_hi}', size=13, color=GREY, o=0)
    sc.text('c2c', 295, 180, f'Var(X_1) = {var0_hi:.4f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('c2d', 295, 202, bi(f'×{shrink_frac} of Var', f'方差缩为 {shrink_frac}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('c2e', 295, 222, f'0.16 / {a0_hi + 1}', size=13, color=GREY, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Fixed μ: Var ∝ 1/(α_0+1); distinct pairs have Cov < 0',
               '固定 μ 时 Var ∝ 1/(α_0+1)；不同分量协方差恒为负'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Shared mean proportions
    s1 = {'mh': {'o': 1}}
    for i in range(3):
        s1[f'seg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'segl-{i}'] = {'o': 1}
    sc.change(bi(f'Both Dirichlet{alpha_lo} and Dirichlet{alpha_hi} share the same mean vector μ = ({mean_lo[0]:g}, {mean_lo[1]:g}, {mean_lo[2]:g}).',
                 f'Dirichlet{alpha_lo} 与 Dirichlet{alpha_hi} 具有完全相同的均值比例 μ = ({mean_lo[0]:g}, {mean_lo[1]:g}, {mean_lo[2]:g})。'), s1)

    # Step 2: Lower concentration (2,3,5)
    s2 = {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1},
        'c1c': {'o': 1, 'fill': YELLOW}, 'c1e': {'o': 1},
    }
    for i in range(3):
        s2[f'seg-{i}'] = {'stroke': seg_colors[i]}
    sc.change(bi(f'With α_0 = {a0_lo}, Dirichlet{alpha_lo} has Var(X_1) = 0.16/{a0_lo+1} ≈ {var0_lo:.4f}.',
                 f'当 α_0 = {a0_lo} 时，Dirichlet{alpha_lo} 的首分量方差为 0.16/{a0_lo+1} ≈ {var0_lo:.4f}。'), s2)

    # Step 3: Higher concentration (20,30,50)
    sc.change(bi(f'Scaling all shapes ×10 to α_0 = {a0_hi} keeps μ fixed and shrinks Var(X_1) to 0.16/{a0_hi+1} ≈ {var0_hi:.4f} ({shrink_frac} as large).',
                 f'把所有形状参数同乘 10（α_0 = {a0_hi}）时，μ 不变，Var(X_1) 缩至 0.16/{a0_hi+1} ≈ {var0_hi:.4f}（原来的 {shrink_frac}）。'), {
        'c1': {'stroke': BLUE}, 'c1c': {'fill': WHITE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1},
        'c2c': {'o': 1, 'fill': YELLOW}, 'c2d': {'o': 1, 'fill': YELLOW}, 'c2e': {'o': 1},
    })

    # Step 4: Negative pairwise covariance
    sc.change(bi(f'In a Dirichlet, distinct pairs have negative covariance, −μᵢμⱼ/(α₀+1): Cov(X_1, X_2) = {cov01_lo:.4f} for {alpha_lo}.',
                 f'在 Dirichlet 分布中，不同分量协方差为 −μᵢμⱼ/(α₀+1)，恒为负：在 {alpha_lo} 下 Cov(X_1, X_2) = {cov01_lo:.4f}。'), {
        'c2': {'stroke': TEAL}, 'c2c': {'fill': WHITE}, 'c2d': {'fill': TEAL},
        'c1': {'stroke': RED}, 'c1d': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Larger α_0 concentrates draws around μ only when proportions are held fixed; changing one α_i also shifts μ.',
                 '只有在比例固定时，提高 α_0 才只是收紧波动；单独增大某一个 α_i 还会同时改变均值 μ。'), {
        'c1': {'stroke': BLUE}, 'c1d': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('beta-shapes-and-density', scene_beta_shapes_and_density),
                 ('concentration-vs-mean', scene_concentration_vs_mean)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
