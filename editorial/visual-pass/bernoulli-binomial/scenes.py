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
    sc = Scene(bi('One exact order vs any order with two hits',
                  '指定先后顺序，对比不限顺序的总次数'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=182, h=148,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.50),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4],
              xlabel=bi('failures k', '失败次数 k'), ylabel=bi('chance', '概率'), shown=False)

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
    sc.rect('card', 240, 50, 150, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi(f'{n_trials} tries, chance {p_fail}', f'{n_trials} 次请求，概率 {p_fail}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 100, bi(f'1,1,0,0: {p_seq}', f'1,1,0,0：{p_seq}'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 315, 126, bi(f'{n_ways} orders of two 1s', f'两个 1 共有 {n_ways} 种排法'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 152, bi(f'Count 2: {p_k2_str}', f'总计 2 次：{p_k2_str}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 178, bi(f'Mean {exp_k}, spread {var_k}', f'均值 {exp_k}，方差 {var_k}'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi(f'Equal independent tries: {p_k2_str} = {n_ways} orders × {p_seq}',
               f'独立同概率试验：{p_k2_str} = {n_ways} 种排法 × {p_seq}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full Bin(4, 1/4) PMF
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for k in range(5):
        s1[f'b-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this hypothetical model of {n_trials} independent requests that each fail with chance {p_fail}, the five bars show total failure counts 0 to {n_trials}.',
                 f'在这个 {n_trials} 次独立请求的假设模型里（每次失败概率 {p_fail}），五根柱子给出总失败次数为 0 到 {n_trials} 的概率。'), s1)

    # Step 2: Single ordered sequence (1,1,0,0) = 9/256
    s2_seq = {'b-seq': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW}}
    for k in range(5):
        s2_seq[f'b-{k}'] = {'stroke': BLUE}
    sc.change(bi(f'One specific order—failing first twice, then passing twice—has chance {p_seq}, just the yellow slice at the bottom of bar 2.',
                 f'指定单一顺序“前两次失败、后两次成功”的概率只有 {p_seq}，只是 k = 2 柱子底部的那一小块黄色。'), s2_seq)

    # Step 3: 6 disjoint orderings sum to 54/256
    sc.change(bi(f'Because two failures can land in {n_ways} different slot pairs, "exactly 2 failures" adds all {n_ways} slices to reach {p_k2_str}.',
                 f'因为两次失败落进四个位置共有 {n_ways} 种互不重叠的排法，“恰好失败 2 次”的概率是 {n_ways} 份相加，共 {p_k2_str}。'), {
        'r1': {'fill': WHITE},
        'b-2': {'stroke': YELLOW, 'fill': TEAL}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Mean 1 and variance 3/4
    sc.change(bi(f'Across the four tries, the expected failure count adds up to {exp_k}, and independence makes the variance {var_k}.',
                 f'四次请求的期望失败次数相加等于 {exp_k}，各次相互独立使计数的方差等于 {var_k}。'), {
        'b-2': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Never confuse one ordered sequence with a total count—and check that tries are independent with the same failure chance.',
                 '别把单一顺序当成总次数的概率；套用公式前，还要确认每次试验是否独立且概率相同。'), {
        'r4': {'fill': BLUE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_dp_update_and_poisson_binomial():
    sc = Scene(bi('Unequal chances narrow the count spread', '各次概率不同，总次数的波动会变小'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=182, h=148,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.95),
              xticks=[0, 1, 2], yticks=[0, 0.25, 0.5, 0.75],
              xlabel=bi('total hits k', '命中总次数 k'), ylabel=bi('chance', '概率'), shown=False)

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
    sc.rect('card', 240, 50, 150, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi(f'{n_pb} independent tries', f'{n_pb} 次独立试验'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 100, bi(f'Unequal: ({float(pb_probs[0]):g}, {float(pb_probs[1]):g})', f'不等概率：({float(pb_probs[0]):g}, {float(pb_probs[1]):g})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'Mean {pb_mean}, spread {float(pb_var):.2f}', f'均值 {pb_mean}，方差 {float(pb_var):.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 154, bi(f'Equal: ({p_avg}, {p_avg})', f'相等概率：({p_avg}, {p_avg})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 315, 178, bi(f'Mean {pb_mean}, spread {float(bin2_var):.2f}', f'均值 {pb_mean}，方差 {float(bin2_var):.2f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi(f'Same mean {pb_mean}, tighter spread: variance {float(pb_var):.2f} vs {float(bin2_var):.2f}',
               f'均值同为 {pb_mean}，分散度不同：方差 {float(pb_var):.2f} 对比 {float(bin2_var):.2f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Poisson-binomial [1/10, 9/10]
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for k in range(3):
        s1[f'pb-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Pair one rare try ({pb_probs[0]}) with one likely try ({pb_probs[1]}): most of the time one misses and one hits, piling {pb_strs[1]} at k = 1.',
                 f'把一次低概率（{pb_probs[0]}）和一次高概率（{pb_probs[1]}）独立试验配对：大概率一中一不中，使 k = 1 聚集了 {pb_strs[1]} 的概率。'), s1)

    # Step 2: Bin(2, 1/2) with averaged p
    s2 = {'r1': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(3):
        s2[f'pb-{k}'] = {'stroke': TEAL}
        s2[f'bn-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Replace both tries with their average chance {p_avg}: the purple bars spread out to {bin2_en} across the three counts.',
                 f'若把两次试验的概率都换成平均值 {p_avg}，三根紫色柱子就会分散成 {bin2_zh}。'), s2)

    # Step 3: Compare variances 0.18 vs 0.50
    s3 = {'r3': {'fill': PURPLE}, 'r2': {'fill': YELLOW}, 'r4': {'fill': YELLOW}}
    for k in range(3):
        s3[f'bn-{k}'] = {'stroke': PURPLE}
    s3['pb-1'] = {'stroke': YELLOW, 'sw': 2.0}
    sc.change(bi(f'Both setups average {pb_mean} hit, yet unequal chances pack {pb_strs[1]} in the middle, cutting variance from {float(bin2_var):.2f} down to {float(pb_var):.2f}.',
                 f'两种情况平均都命中 {pb_mean} 次，但不等概率把 {pb_strs[1]} 挤在中间，使方差从 {float(bin2_var):.2f} 缩减到 {float(pb_var):.2f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Yes-or-no outcomes alone do not make a binomial count: verify fixed trial count, independence, and equal chances first.',
                 '只有“是或否”两种结果并不自动服从二项分布：套公式前先核对次数固定、彼此独立且每次概率相同。'), {
        'r2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'pb-1': {'stroke': TEAL, 'sw': 1.2}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sequence-vs-count-pmf', scene_sequence_vs_count_pmf),
                 ('dp-update-and-poisson-binomial', scene_dp_update_and_poisson_binomial)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
