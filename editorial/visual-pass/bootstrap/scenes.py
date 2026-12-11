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
    sc = Scene(bi(f'Exact {n_res} resamples of {x_str}: intervals',
                  f'{x_str} 的全部 {n_res} 次精确重采样：均值与区间'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.45, 6.6), ylim=(0.0, 0.34),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 0.1, 0.2, 0.3],
              xlabel='m*', ylabel='P*(m*)', shown=False)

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
    sc.text('iv-pl', ax.X(float(pct_iv[1])), ax.Y(0.305) - 5, bi('percentile', '百分位'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.line('iv-b', ax.X(float(bas_iv[0])), ax.Y(0.255), ax.X(float(bas_iv[1])), ax.Y(0.255),
            color=PURPLE, sw=2.6, o=0)
    sc.text('iv-bl', ax.X(float(bas_iv[0])), ax.Y(0.255) - 5, bi('basic', '基本'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'Exact {n_res} draws', f'精确穷举 {n_res} 种'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'E*[m*] = {theta}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 320, 124, f'Var* = {var_boot}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'pct: [{pct_iv[0]}, {pct_iv[1]}]', f'百分位: [{pct_iv[0]}, {pct_iv[1]}]'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, bi(f'basic: [{bas_iv[0]}, {bas_iv[1]}]', f'基本: [{bas_iv[0]}, {bas_iv[1]}]'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Larger B shrinks MC error, not F_n − F approx',
               '增大 B 只减小模拟误差，不消除经验分布近似误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Enumerate all 3^3 = 27 ordered resamples, center at M = 3
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'vm': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(len(uniq_m)):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Enumerating all {n_obs}³ = {n_res} ordered resamples with replacement from {x_str} gives the resample mean m* a conditional mean E*[m*] = {theta}.',
                 f'穷举 {x_str} 有放回抽取的全部 {n_obs}³ = {n_res} 种有序重采样，重采样均值 m* 的条件均值为 E*[m*] = {theta}。'), s1)

    # Step 2: Conditional variance 14/9 vs S^2/n = 7/3
    s2 = {'vm': {'stroke': TEAL}, 'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(len(uniq_m)):
        s2[f'b-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'Exact conditional variance is {var_boot} (≈ {float(var_boot):.3f}), differing from S²/n = {s2_over_n} by factor (n−1)/n.',
                 f'精确条件方差为 {var_boot}（约 {float(var_boot):.3f}），与 S²/n = {s2_over_n} 相差因子 (n−1)/n。'), s2)

    # Step 3: Nominal 95% percentile [1, 6] vs reflected basic [0, 5]
    sc.change(bi(f'Nominal 95% percentile [{pct_iv[0]}, {pct_iv[1]}] and basic [{bas_iv[0]}, {bas_iv[1]}] disagree; neither guarantees exact 95% coverage.',
                 f'名义 95% 百分位区间 [{pct_iv[0]}, {pct_iv[1]}] 与基本区间 [{bas_iv[0]}, {bas_iv[1]}] 并不一致，也都不保证精确 95% 覆盖率。'), {
        'r2': {'fill': RED},
        'iv-p': {'o': 1}, 'iv-pl': {'o': 1},
        'iv-b': {'o': 1}, 'iv-bl': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Bootstrap is an approximation (two error sources)
    sc.change(bi('Increasing Monte Carlo replicates B approximates the bootstrap distribution under F_n more precisely—it does not add new population data.',
                 '增加模拟次数 B 只会更精确地近似 F_n 下的自助分布，不会带来新的总体观测信息。'), {
        'r3': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_maximum_failure():
    sc = Scene(bi(f'If Uniform[0, θ]: {atom_max} atom at M={obs_max}',
                  f'若为 Uniform[0, θ]：{atom_max} 聚集于 M={obs_max}'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(0.0, 7.6), ylim=(0.0, 0.85),
              xticks=[0, 2, 4, 6], yticks=[0, 0.25, 0.5, 0.75],
              xlabel='M*', ylabel='P*(M*)', shown=False)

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
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('Sample max M', '样本最大值 M'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'M* ≤ M = {obs_max}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, f'P*(M*=M)={atom_max}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 320, 150, f'n→∞: ≈{lim_atom:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 320, 178, bi('misses θ > M', '必漏掉 θ > M'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Bootstrap approximates; fails at boundary max',
               '普通 Bootstrap 只是近似，在均匀分布上界处失效'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Under Uniform[0, theta], observed max M = 6 lies strictly below theta
    s1 = ax.show(1)
    s1.update({'wall': {'o': 1}, 'd-th': {'o': 1, 'fill': YELLOW}, 'l-th': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'If these were continuous Uniform[0, θ] draws, the observed maximum M = {obs_max} lies strictly below θ with probability 1, and every resample has M* ≤ {obs_max}.',
                 f'若这些数据来自连续 Uniform[0, θ] 抽样，观测最大值 M = {obs_max} 以概率 1 严格小于 θ，而每次普通重采样都满足 M* ≤ {obs_max}。'), s1)

    # Step 2: Resampled maxima put 19/27 atom right at M = 6
    sc.change(bi(f'Across the {n_res} resamples of {x_str}, {atom_max} hit M* = {obs_max} exactly, leaving zero mass above M.',
                 f'在 {x_str} 的 {n_res} 种重采样中，高达 {atom_max} 恰好取到 M* = {obs_max}，M 右侧概率为零。'), {
        'd-th': {'fill': TEAL}, 'l-th': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-0': {'o': 1}, 'bl-0': {'o': 1}, 'b-1': {'o': 1}, 'bl-1': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Even as n -> inf, point mass converges to 1 - e^-1 ≈ 0.632
    sc.change(bi(f'As n grows, Pr*(M* = M) = 1 − (1 − 1/n)ⁿ → 1 − e⁻¹ ≈ {lim_atom:.3f}: a persistent atom at M* = M, unlike the continuous limit.',
                 f'n 趋于无穷时，Pr*(M* = M) = 1 − (1 − 1/n)ⁿ → 1 − e⁻¹ ≈ {lim_atom:.3f}，M* = M 处始终保留点质量，不同于连续极限。'), {
        'r2': {'fill': RED},
        'b-2': {'stroke': YELLOW}, 'bl-2': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Percentile intervals built from M* never exceed M and miss θ with probability 1; more replicates B cannot fix this.',
                 '由 M* 构造的百分位区间上端永不超过 M，以概率 1 漏掉 θ；单纯增大重采样次数 B 无法修复这一失效。'), {
        'b-2': {'stroke': RED}, 'bl-2': {'fill': RED},
        'r3': {'fill': PURPLE}, 'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('exact-27-resamples-and-intervals', scene_exact_27_resamples_and_intervals),
                 ('uniform-maximum-failure', scene_uniform_maximum_failure)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
