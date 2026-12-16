import json, math, sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bootstrap')
F = ns['F']
mean = ns['mean']
exact_resamples = ns['exact_resamples']
sampled_means = ns['sampled_means']
quantile = ns['quantile']

x_data = ns['x']                                        # (1, 2, 6)
x_str = '[' + ', '.join(str(v) for v in x_data) + ']'
n_obs = len(x_data)                                     # 3
theta = ns['theta']                                     # 3
values = ns['values']                                   # 27 sorted Fraction means
n_res = len(values)                                     # 27
var_boot = ns['variance']                               # 14/9
s2_over_n = sum((v - theta) ** 2 for v in x_data) / (n_obs * (n_obs - 1))  # 7/3
pct_iv = ns['percentile']                               # (1, 6)
bas_iv = ns['basic']                                    # (0, 5)
mc_var = ns['mc_variance']                              # float ~1.55

counts_m = Counter(values)
uniq_m = sorted(counts_m.keys())
probs_m = [F(counts_m[v], n_res) for v in uniq_m]

maxima = ns['maxima']                                   # 27 sorted Fraction maxima
obs_max = max(x_data)                                   # 6
counts_max = Counter(maxima)
uniq_max = sorted(counts_max.keys())                    # [1, 2, 6]
probs_max = [F(counts_max[v], n_res) for v in uniq_max] # [1/27, 7/27, 19/27]
atom_max = probs_max[-1]                                # 19/27
lim_atom = 1.0 - math.exp(-1.0)                         # ~0.6321

OUT = R / 'public' / 'anim' / 'bootstrap'
dims = {}


def scene_exact_27_resamples_and_intervals():
    sc = Scene(bi(f'All {n_res} resamples of {x_str}',
                  f'{x_str} 的 {n_res} 种重采样'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=192, h=146,
              xlim=(-0.45, 6.6), ylim=(0.0, 0.34),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 0.1, 0.2, 0.3],
              xlabel=bi('resample mean m*', '重采样均值 m*'), ylabel='P*(m*)', shown=False)

    for i, (mv, pv) in enumerate(zip(uniq_m, probs_m)):
        cx = ax.X(float(mv))
        yt = ax.Y(float(pv))
        sc.rect(f'b-{i}', cx - 4.5, yt, 9, ax.Y(0) - yt,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=1.5, o=0)

    # Center vertical dashed line at M = 3
    sc.line('vm', ax.X(float(theta)), ax.Y(0), ax.X(float(theta)), ax.Y(0.24),
            color=TEAL, sw=1.5, dash='3 2', o=0)

    # Interval brackets well above the 6/27 (0.222) bar: percentile [1, 6] and basic [0, 5]
    sc.line('iv-p', ax.X(float(pct_iv[0])), ax.Y(0.305), ax.X(float(pct_iv[1])), ax.Y(0.305),
            color=TEAL, sw=2.6, o=0)
    sc.text('iv-pl', ax.X(float(pct_iv[1])), ax.Y(0.305) - 5, bi('percentile', '百分位区间'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.line('iv-b', ax.X(float(bas_iv[0])), ax.Y(0.255), ax.X(float(bas_iv[1])), ax.Y(0.255),
            color=PURPLE, sw=2.6, o=0)
    sc.text('iv-bl', ax.X(float(bas_iv[0])), ax.Y(0.255) - 5, bi('basic', '基本区间'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 246, 50, 144, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi(f'All {n_res} resamples', f'穷举全部 {n_res} 种'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'mean E*[m*] = {theta}', f'均值 E*[m*] = {theta}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'spread Var* = {var_boot}', f'方差 Var* = {var_boot}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'percentile [{pct_iv[0]}, {pct_iv[1]}]', f'百分位 [{pct_iv[0]}, {pct_iv[1]}]'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'basic [{bas_iv[0]}, {bas_iv[1]}]', f'基本区间 [{bas_iv[0]}, {bas_iv[1]}]'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('More draws B cut simulation noise, not sample gap',
               '多抽 B 次只减模拟噪声，不消除样本与总体差距'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Enumerate all 3^3 = 27 ordered resamples, center at M = 3
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'vm': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(len(uniq_m)):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this small sample {x_str}, drawing three values with replacement (bootstrap resampling) in all {n_res} ways centers m* at three.',
                 f'在这个小样本 {x_str} 中，有放回重抽三个数（自助重采样）共有 {n_res} 种结果，重采样均值 m* 的中心恰为三。'), s1)

    # Step 2: Conditional variance 14/9 vs S^2/n = 7/3
    s2 = {'vm': {'stroke': TEAL}, 'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(len(uniq_m)):
        s2[f'b-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'The exact spread (variance) across resamples is {var_boot} (about {float(var_boot):.3f}), or two-thirds of the usual formula S²/n = {s2_over_n}.',
                 f'重采样均值的精确方差为 {var_boot}（约 {float(var_boot):.3f}），是常见样本均值方差公式 S²/n = {s2_over_n} 的三分之二。'), s2)

    # Step 3: Nominal 95% percentile [1, 6] vs reflected basic [0, 5]
    sc.change(bi(f'Two common ways to build a nominal ninety-five-percent range disagree: percentile gives [{pct_iv[0]}, {pct_iv[1]}], reflected basic gives [{bas_iv[0]}, {bas_iv[1]}].',
                 f'两种常见的名义百分之九十五区间做法并不一致：直接取分位数的百分位区间为 [{pct_iv[0]}, {pct_iv[1]}]，对称反射的基本区间为 [{bas_iv[0]}, {bas_iv[1]}]。'), {
        'r2': {'fill': RED},
        'iv-p': {'o': 1}, 'iv-pl': {'o': 1},
        'iv-b': {'o': 1}, 'iv-bl': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Bootstrap is an approximation (two error sources)
    sc.change(bi('Drawing more random resamples B only estimates this three-point distribution more closely; it cannot add new data from the population.',
                 '增加随机重采样次数 B 只会更精确地逼近这三个样本点上的分布，并不能补充总体中的新观测信息。'), {
        'r3': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_maximum_failure():
    sc = Scene(bi('Resampling cannot pass its biggest value',
                  '重采样看不到比最大值更大的值'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=192, h=146,
              xlim=(0.0, 7.6), ylim=(0.0, 0.85),
              xticks=[0, 2, 4, 6], yticks=[0, 0.25, 0.5, 0.75],
              xlabel=bi('resampled max M*', '重采样最大值 M*'), ylabel='P*(M*)', shown=False)

    # Bars for resampled maxima at 1, 2, 6
    for i, (mv, pv) in enumerate(zip(uniq_max, probs_max)):
        cx = ax.X(float(mv))
        yt = ax.Y(float(pv))
        col = RED if mv == obs_max else BLUE
        sc.rect(f'b-{i}', cx - 10, yt, 20, ax.Y(0) - yt,
                fill=col, fill_opacity=0.72, stroke=col, sw=1.4, rx=2, o=0)
        if mv == obs_max:
            sc.text(f'bl-{i}', cx - 14, yt + 14, f'{pv}', size=13, color=col, weight=700, anchor='end', o=0)
        else:
            sc.text(f'bl-{i}', cx, yt - 6, f'{pv}', size=13, color=col, weight=700, o=0)

    # Boundary wall at M = 6 and true theta > M to the right
    sc.line('wall', ax.X(float(obs_max)), ax.Y(0), ax.X(float(obs_max)), ax.Y(0.83),
            color=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.circle('d-th', ax.X(7.1), ax.Y(0.06), 4.8, fill=TEAL, o=0)
    sc.text('l-th', ax.X(7.1), ax.Y(0.16), 'θ>M', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 144, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi('Resampled max M*', '重采样最大值 M*'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, f'M* ≤ M = {obs_max}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 124, f'P*(M* = M) = {atom_max}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'large n: ≈ {lim_atom:.3f}', f'大样本: ≈ {lim_atom:.3f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 318, 178, bi('never reaches θ > M', '永不到达 θ > M'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Resampled max never passes M, missing boundary θ',
               '重采样最大值永不超过观测值 M，必漏掉真实上界 θ'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Under Uniform[0, theta], observed max M = 6 lies strictly below theta
    s1 = ax.show(1)
    s1.update({'wall': {'o': 1}, 'd-th': {'o': 1, 'fill': YELLOW}, 'l-th': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Suppose the sample came from a uniform draw on 0 to θ. The largest value M = {obs_max} is below θ, and no resampled maximum is above {obs_max}.',
                 f'假设这组样本取自 0 到上界 θ 的连续均匀分布：观测最大值 M = {obs_max} 必严格小于 θ，且每次重采样都有 M* ≤ {obs_max}。'), s1)

    # Step 2: Resampled maxima put 19/27 atom right at M = 6
    sc.change(bi(f'Across all {n_res} resamples, {atom_max} land right on M* = {obs_max}, leaving zero probability anywhere above M where true θ sits.',
                 f'在全部 {n_res} 种重采样中，高达 {atom_max} 的结果恰好停在 M* = {obs_max}，而真实 θ 所在的 M 右侧概率为零。'), {
        'd-th': {'fill': TEAL}, 'l-th': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-0': {'o': 1}, 'bl-0': {'o': 1}, 'b-1': {'o': 1}, 'bl-1': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Even as n -> inf, point mass converges to 1 - e^-1 ≈ 0.632
    sc.change(bi(f'Even as sample size n grows without bound, the pileup at M* = M approaches 1 − e⁻¹ ≈ {lim_atom:.3f} instead of smoothing out.',
                 f'即便样本量 n 不断增大，停在 M* = M 处的概率仍趋向 1 − e⁻¹ ≈ {lim_atom:.3f}，不会像真实误差那样平滑散开。'), {
        'r2': {'fill': RED},
        'b-2': {'stroke': YELLOW}, 'bl-2': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Because resampled maxima never exceed M, percentile ranges built from M* miss θ every time; drawing more resamples B cannot fix this.',
                 '由于重采样最大值永不超过 M，由 M* 构造的百分位区间总会漏掉真实上界 θ；增加重采样次数 B 也无法修复。'), {
        'b-2': {'stroke': RED}, 'bl-2': {'fill': RED},
        'r3': {'fill': PURPLE}, 'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('exact-27-resamples-and-intervals', scene_exact_27_resamples_and_intervals),
                 ('uniform-maximum-failure', scene_uniform_maximum_failure)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
