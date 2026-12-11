import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bernoulli-binomial')
F = ns['F']
binomial_pmf = ns['binomial_pmf']
count_pmf = ns['count_pmf']
ordered_probability = ns['ordered_probability']

n_trials = 4
p_fail = F(1, 4)
mass = ns['mass']                                    # [81, 108, 54, 12, 1] / 256
denom = 256
mass_nums = [int(m * denom) for m in mass]
mass_en = ', '.join(str(v) for v in mass_nums)
mass_zh = '、'.join(str(v) for v in mass_nums)
p_seq = ordered_probability([1, 1, 0, 0], p_fail)    # 9/256
p_k2 = mass[2]                                       # 54/256
p_k2_str = f'{int(p_k2 * denom)}/{denom}'
n_ways = math.comb(n_trials, 2)                      # 6
exp_k = sum(k * p for k, p in enumerate(mass))       # 1
var_k = sum((k - exp_k) ** 2 * p for k, p in enumerate(mass))  # 3/4

pb_probs = [F(1, 10), F(9, 10)]
n_pb = len(pb_probs)                                 # 2
p_avg = sum(pb_probs) / n_pb                         # 1/2
pb_mass = count_pmf(pb_probs)                        # [9/100, 82/100, 9/100]
pb_strs = [f'{int(m * 100)}/100' for m in pb_mass]
pb_en = ', '.join(pb_strs)
pb_zh = '、'.join(pb_strs)
bin2_mass = binomial_pmf(n_pb, p_avg)                # [1/4, 1/2, 1/4]
bin2_en = ', '.join(str(m) for m in bin2_mass)
bin2_zh = '、'.join(str(m) for m in bin2_mass)
pb_mean = sum(k * p for k, p in enumerate(pb_mass))  # 1
pb_var = sum((k - pb_mean) ** 2 * p for k, p in enumerate(pb_mass))      # 9/50 = 0.18
bin2_var = sum((k - pb_mean) ** 2 * p for k, p in enumerate(bin2_mass))  # 1/2 = 0.50

OUT = R / 'public' / 'anim' / 'bernoulli-binomial'
dims = {}


def scene_sequence_vs_count_pmf():
    sc = Scene(bi(f'Sequence (1,1,0,0) vs. Bin({n_trials}, {p_fail}) count',
                  f'特定序列 (1,1,0,0) 对比 Bin({n_trials}, {p_fail}) 计数'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=148,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.50),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4],
              xlabel=bi('failures k', '失败次数 k'), ylabel='P(K=k)', shown=False)

    bw = 22
    for k, pm in enumerate(mass):
        h_px = ax.Y(0) - ax.Y(float(pm))
        sc.rect(f'b-{k}', ax.X(k) - bw / 2, ax.Y(float(pm)), bw, h_px,
                fill=BLUE, fill_opacity=0.82, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Highlight 1/6 slice at bottom of k=2 bar for single sequence (1,1,0,0)
    h_seq = ax.Y(0) - ax.Y(float(p_seq))
    sc.rect('b-seq', ax.X(2) - bw / 2, ax.Y(float(p_seq)), bw, h_seq,
            fill=YELLOW, fill_opacity=0.95, stroke=YELLOW, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 72, bi(f'Bin({n_trials}, {p_fail})', f'二项 Bin({n_trials}, {p_fail})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 100, f'(1,1,0,0): {p_seq}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 316, 126, bi(f'C({n_trials},2) = {n_ways} ways', f'C({n_trials},2) = {n_ways} 种排列'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 152, f'P(K=2) = {p_k2_str}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, f'E={exp_k}, Var={var_k}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi(f'Independent same-p trials: {p_k2_str} = {n_ways} × {p_seq}',
               f'独立同概率试验：{p_k2_str} = {n_ways} × {p_seq}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full Bin(4, 1/4) PMF
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for k in range(5):
        s1[f'b-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'For {n_trials} independent trials with p = {p_fail}, Bin({n_trials}, {p_fail}) puts masses {mass_en} (over {denom}) on k = 0..4.',
                 f'{n_trials} 次独立试验（p = {p_fail}）的二项分布 Bin({n_trials}, {p_fail}) 在 k = 0..4 上的概率依次为 {mass_zh}（分母 {denom}）。'), s1)

    # Step 2: Single ordered sequence (1,1,0,0) = 9/256
    s2_seq = {'b-seq': {'o': 1}, 'r1': {'o': 1}}
    for k in range(5):
        s2_seq[f'b-{k}'] = {'stroke': BLUE}
    sc.change(bi(f'One ordered sequence (1,1,0,0) has probability ({p_fail})²({1-p_fail})² = {p_seq}, one sixth of the k = 2 bar.',
                 f'单条有序序列 (1,1,0,0) 的概率为 ({p_fail})²({1-p_fail})² = {p_seq}，只是 k = 2 柱子里的六分之一。'), s2_seq)

    # Step 3: 6 disjoint orderings sum to 54/256 (reset r1 color)
    sc.change(bi(f'There are C({n_trials}, 2) = {n_ways} disjoint ways to place two failures, so P(K = 2) = {n_ways} × {p_seq} = {p_k2_str}.',
                 f'把两次失败放到四个位置有 C({n_trials}, 2) = {n_ways} 种互斥排法，因此 P(K = 2) = {n_ways} × {p_seq} = {p_k2_str}。'), {
        'r1': {'fill': WHITE},
        'b-2': {'stroke': YELLOW, 'fill': TEAL}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Mean 1 and variance 3/4
    sc.change(bi(f'Expectation adds to E[K] = {exp_k}; independence removes cross-covariances to give Var(K) = {var_k}.',
                 f'期望相加得 E[K] = {exp_k}；独立性消去交叉协方差，给出方差 Var(K) = {var_k}。'), {
        'b-2': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Always separate a specific sequence from a count event, and check whether trials are truly independent with equal p.',
                 '务必区分单条序列与计数事件，并核实各次试验是否真正独立且概率相同。'), {
        'r4': {'fill': BLUE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_dp_update_and_poisson_binomial():
    sc = Scene(bi(f'Unequal pᵢ vs. Bin({n_pb}, {p_avg}): same mean', f'不等概率计数对比 Bin({n_pb}, {p_avg})：同均值不同方差'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=148,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.95),
              xticks=[0, 1, 2], yticks=[0, 0.25, 0.5, 0.75],
              xlabel=bi('count k', '计数 k'), ylabel='P(K=k)', shown=False)

    bw = 18
    for k in range(3):
        cx = ax.X(k)
        h_pb = ax.Y(0) - ax.Y(float(pb_mass[k]))
        h_bn = ax.Y(0) - ax.Y(float(bin2_mass[k]))
        sc.rect(f'pb-{k}', cx - bw - 2, ax.Y(float(pb_mass[k])), bw, h_pb,
                fill=TEAL, fill_opacity=0.85, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.rect(f'bn-{k}', cx + 2, ax.Y(float(bin2_mass[k])), bw, h_bn,
                fill=PURPLE, fill_opacity=0.85, stroke=PURPLE, sw=1.2, rx=2, o=0)

    # Right comparison card
    sc.rect('card', 246, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 72, bi(f'{n_pb} indep. trials', f'{n_pb} 次独立试验'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 100, f'p=({float(pb_probs[0]):g}, {float(pb_probs[1]):g})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 316, 124, f'E={pb_mean}, Var={float(pb_var):.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 154, bi(f'Bin({n_pb}, {p_avg})', f'二项 Bin({n_pb}, {p_avg})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 178, f'E={pb_mean}, Var={float(bin2_var):.2f}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi(f'Same mean {pb_mean}, different spread: Var {float(pb_var):.2f} vs {float(bin2_var):.2f}',
               f'均值同为 {pb_mean}，方差不同：{float(pb_var):.2f} 对比 {float(bin2_var):.2f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Poisson-binomial [1/10, 9/10]
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for k in range(3):
        s1[f'pb-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Independent trials with p = ({pb_probs[0]}, {pb_probs[1]}) give Poisson-binomial masses {pb_en} via count_pmf.',
                 f'独立试验取 p = ({pb_probs[0]}, {pb_probs[1]}) 时，count_pmf 递推给出泊松二项分布 {pb_zh}。'), s1)

    # Step 2: Bin(2, 1/2) with averaged p
    s2 = {'r1': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s2[f'pb-{k}'] = {'stroke': TEAL}
        s2[f'bn-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Replacing both probabilities by their average {p_avg} yields Bin({n_pb}, {p_avg}) with masses {bin2_en}.',
                 f'若把两个概率都换成均值 {p_avg}，则得到 Bin({n_pb}, {p_avg})，质量分布为 {bin2_zh}。'), s2)

    # Step 3: Compare variances 0.18 vs 0.50
    s3 = {'r3': {'fill': PURPLE}, 'r2': {'fill': YELLOW}, 'r4': {'fill': YELLOW}}
    for k in range(3):
        s3[f'bn-{k}'] = {'stroke': PURPLE}
    s3['pb-1'] = {'stroke': YELLOW, 'sw': 2.0}
    sc.change(bi(f'Both distributions have mean {pb_mean}, yet unequal probabilities concentrate {pb_strs[1]} at k = 1 and shrink variance from {float(bin2_var):.2f} to {float(pb_var):.2f}.',
                 f'两者均值同为 {pb_mean}，但不等概率把 {pb_strs[1]} 的质量集中在 k = 1，使方差从 {float(bin2_var):.2f} 缩到 {float(pb_var):.2f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Binary outcomes alone do not imply a binomial law: check equal p, independence, and fixed n before picking a formula.',
                 '仅是二元结果不足以套用二项分布：选公式前须核实独立性、概率相等与试验次数 n 固定。'), {
        'r2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'pb-1': {'stroke': TEAL, 'sw': 1.2}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sequence-vs-count-pmf', scene_sequence_vs_count_pmf),
                 ('dp-update-and-poisson-binomial', scene_dp_update_and_poisson_binomial)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
