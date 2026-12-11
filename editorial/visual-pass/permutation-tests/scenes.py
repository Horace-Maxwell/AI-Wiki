import json, sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('permutation-tests')
F = ns['F']
combinations = ns['combinations']
comb = ns['comb']
permutation_test = ns['permutation_test']

# Scene 1 data: A=[4,5,6], B=[1,2,3]
a1, b1 = [4, 5, 6], [1, 2, 3]
vals1 = list(map(F, a1 + b1))
n1, k1 = len(vals1), len(a1)
tot1 = sum(vals1, F(0))
diffs1 = [sum((vals1[i] for i in idx), F(0)) / k1 - (tot1 - sum((vals1[i] for i in idx), F(0))) / (n1 - k1)
          for idx in combinations(range(n1), k1)]
counts1 = sorted(Counter(diffs1).items())
obs1, p_gt1, ext_gt1, cnt1 = permutation_test(a1, b1, 'greater')
_, p_abs1, ext_abs1, _ = permutation_test(a1, b1, 'absolute')

# Scene 2 data: tied values [1,1] vs [0,0], asymmetric [0] vs [1,3], all equal [2,2] vs [2]
a2, b2 = [1, 1], [0, 0]
vals2 = list(map(F, a2 + b2))
n2, k2 = len(vals2), len(a2)
tot2 = sum(vals2, F(0))
diffs2 = [sum((vals2[i] for i in idx), F(0)) / k2 - (tot2 - sum((vals2[i] for i in idx), F(0))) / (n2 - k2)
          for idx in combinations(range(n2), k2)]
counts2 = sorted(Counter(diffs2).items())
obs2, p_tie, ext_tie, cnt_tie = permutation_test(a2, b2, 'greater')

a3, b3 = [0], [1, 3]
vals3 = list(map(F, a3 + b3))
n3, k3 = len(vals3), len(a3)
tot3 = sum(vals3, F(0))
diffs3 = [sum((vals3[i] for i in idx), F(0)) / k3 - (tot3 - sum((vals3[i] for i in idx), F(0))) / (n3 - k3)
          for idx in combinations(range(n3), k3)]
obs3, p_asym, ext_asym, cnt_asym = permutation_test(a3, b3, 'absolute')

_, p_eq, ext_eq, cnt_eq = permutation_test([2, 2], [2], 'greater')

OUT = R / 'public' / 'anim' / 'permutation-tests'
dims = {}


def scene_exact_assignment_distribution():
    sc = Scene(bi(f'Exact permutation distribution: C({n1},{k1}) = {cnt1}',
                  f'精确置换分布：C({n1},{k1}) = {cnt1} 种分配'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=200, h=146,
              xlim=(-3.6, 3.6), ylim=(0, 3.8),
              xticks=[-3, -1, 1, 3], yticks=[0, 1, 2, 3],
              xlabel='T(S)', ylabel=bi('count', '分配数'), shown=False)

    for i, (t_val, c_val) in enumerate(counts1):
        cx = ax.X(float(t_val))
        yt = ax.Y(c_val)
        sc.rect(f'b-{i}', cx - 6, yt, 12, ax.Y(0) - yt,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.3, rx=2, o=0)

    # Labels above extreme bars T = -3 and T = +3
    sc.text('lt-lo', ax.X(-float(obs1)) + 2, ax.Y(1) - 7, f'-{obs1}', size=13, color=RED, weight=700, o=0)
    sc.text('lt-hi', ax.X(float(obs1)) - 2, ax.Y(1) - 7, f'+{obs1}', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 254, 50, 134, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    a1_s = ','.join(str(x) for x in a1)
    b1_s = ','.join(str(x) for x in b1)
    sc.text('ch', 321, 70, f'A=({a1_s}), B=({b1_s})', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 321, 98, f'C({n1},{k1}) = {cnt1}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 321, 124, f'T ≥ {obs1}: {ext_gt1}/{cnt1}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 321, 150, f'|T| ≥ {obs1}: {ext_abs1}/{cnt1} = {p_abs1}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 321, 178, bi(f'min p = {p_gt1}', f'最小 p = {p_gt1}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Exchangeability justifies shuffling; observed S included',
               '可交换性授权打乱标签；原始分配计入故 p 不为零'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: All 20 index assignments
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(len(counts1)):
        s1[f'b-{i}'] = {'o': 1}
    sc.change(bi(f'Under exchangeability, all C({n1},{k1}) = {cnt1} assignments of {k1} indices to A are equally likely under the null.',
                 f'在可交换性下，从 {n1} 个索引中选 {k1} 个入 A 的全部 C({n1},{k1}) = {cnt1} 种分配在零假设下等可能。'), s1)

    # Step 2: One-sided T >= 3 -> 1/20
    hi_idx = len(counts1) - 1
    sc.change(bi(f'Only {ext_gt1} of {cnt1} assignments gives T ≥ {obs1}: prespecified one-sided p = {p_gt1} (observed assignment included, never 0).',
                 f'{cnt1} 种分配中只有 {ext_gt1} 种满足 T ≥ {obs1}：预先指定的单侧 p = {p_gt1}（计入原始分配，不会为零）。'), {
        'r1': {'fill': WHITE}, 'r2': {'o': 1, 'fill': YELLOW},
        f'b-{hi_idx}': {'fill': YELLOW, 'stroke': YELLOW}, 'lt-hi': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Two-sided |T| >= 3 -> 2/20 = 1/10
    sc.change(bi(f'Using |T| ≥ {obs1} counts both extremes (−{obs1} and +{obs1}), giving {ext_abs1}/{cnt1} = {p_abs1}.',
                 f'改用 |T| ≥ {obs1} 同时计入 −{obs1} 与 +{obs1} 两端，共 {ext_abs1}/{cnt1} = {p_abs1}。'), {
        'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW},
        'b-0': {'fill': YELLOW, 'stroke': YELLOW}, 'lt-lo': {'o': 1, 'fill': YELLOW},
        f'b-{hi_idx}': {'fill': YELLOW, 'stroke': YELLOW}, 'lt-hi': {'fill': YELLOW},
    })

    # Step 4: Takeaway — exchangeability & finite resolution
    sc.change(bi(f'Allowed transformations must leave the null distribution unchanged; {cnt1} assignments cap one-sided resolution at {p_gt1}.',
                 f'允许的变换必须不改变零假设分布；{cnt1} 种分配将单侧最小分辨率限定在 {p_gt1}。'), {
        'r3': {'fill': PURPLE}, 'r4': {'o': 1},
        'b-0': {'fill': RED, 'stroke': RED}, 'lt-lo': {'fill': RED},
        f'b-{hi_idx}': {'fill': TEAL, 'stroke': TEAL}, 'lt-hi': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ties_and_asymmetric_two_sided():
    sc = Scene(bi('Tied multiplicities & unequal group sizes',
                  '并列重数与不等大小的分组'), h=308)

    # Left mini-plot: tied values (1,1) vs (0,0) -> 6 index assignments
    ax1 = Axes(sc, 'ax1', x=38, y=58, w=144, h=128,
               xlim=(-1.6, 1.6), ylim=(0, 4.8),
               xticks=[-1, 0, 1], yticks=[0, 2, 4],
               xlabel='T(S)', ylabel='', shown=False)
    sc.text('h1', 110, 48, bi(f'Ties: (1,1) vs (0,0), {cnt_tie} ways', f'并列 (1,1) vs (0,0)（{cnt_tie}种）'),
            size=13, color=BLUE, weight=700, o=0)

    for i, (tv, cv) in enumerate(counts2):
        cx = ax1.X(float(tv))
        yt = ax1.Y(cv)
        sc.rect(f't-{i}', cx - 11, yt, 22, ax1.Y(0) - yt,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.3, rx=2, o=0)
        sc.text(f'tl-{i}', cx, yt - 5, str(cv), size=13, color=WHITE, weight=700, o=0)

    # Right mini-plot: asymmetric (0) vs (1,3) -> 3 index assignments
    ax2 = Axes(sc, 'ax2', x=236, y=54, w=146, h=132,
               xlim=(-2.8, 3.2), ylim=(0, 1.8),
               xticks=[-2, 0, 2], yticks=[0, 1],
               xlabel='T(S)', ylabel='', shown=False)
    sc.text('h2', 309, 46, bi(f'(0) vs (1,3): {cnt_asym} ways', f'不等大小 (0) vs (1,3)（{cnt_asym}种）'),
            size=13, color=TEAL, weight=700, o=0)

    for i, dv in enumerate(diffs3):
        cx = ax2.X(float(dv))
        yt = ax2.Y(1)
        sc.rect(f'a-{i}', cx - 9, yt, 18, ax2.Y(0) - yt,
                fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.3, rx=2, o=0)
        sc.text(f'al-{i}', cx, yt - 6, str(dv), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Ties keep multiplicities (p={p_tie}); unequal |T|: p={p_asym}',
               f'并列保留重数（p={p_tie}）；不等组 |T|：p={p_asym}'),
            size=13, color=YELLOW, weight=700, o=0)

    c2_en = ', '.join(str(c) for _, c in counts2)
    c2_zh = '、'.join(str(c) for _, c in counts2)
    n_dist2 = len(counts2)

    # Step 1: Tied values keep all 6 index assignments
    s1 = ax1.show(1)
    s1.update({'h1': {'o': 1}})
    for i in range(len(counts2)):
        s1[f't-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'tl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'For (1,1) vs (0,0), index enumeration keeps all {cnt_tie} assignments (counts {c2_en}), not just {n_dist2} distinct sums.',
                 f'对 (1,1) 与 (0,0)，按索引穷举保留全部 {cnt_tie} 种分配（重数 {c2_zh}），而非去重后的 {n_dist2} 种组和。'), s1)

    # Step 2: Highlight observed T = 1 -> p = 1/6
    sc.change(bi(f'Only {ext_tie} of {cnt_tie} assignments attains T ≥ {obs2}, so exact one-sided p = {p_tie} (deduplicating would distort probabilities).',
                 f'{cnt_tie} 种分配中只有 {ext_tie} 种达到 T ≥ {obs2}，故精确单侧 p = {p_tie}（丢掉重数会改变概率）。'), {
        't-0': {'stroke': BLUE}, 'tl-0': {'fill': WHITE},
        't-1': {'stroke': BLUE}, 'tl-1': {'fill': WHITE},
        't-2': {'fill': YELLOW, 'stroke': YELLOW}, 'tl-2': {'fill': YELLOW},
    })

    # Step 3: Unequal groups (0) vs (1,3) -> 3 assignments, |T| >= 2 gives 2/3
    s3 = ax2.show(1)
    s3.update({'h2': {'o': 1}, 't-2': {'fill': BLUE, 'stroke': BLUE}, 'tl-2': {'fill': WHITE}})
    for i, dv in enumerate(diffs3):
        is_ext = abs(dv) >= abs(obs3)
        s3[f'a-{i}'] = {'o': 1, 'fill': YELLOW if is_ext else TEAL, 'stroke': YELLOW if is_ext else TEAL}
        s3[f'al-{i}'] = {'o': 1, 'fill': YELLOW if is_ext else TEAL}
    sc.change(bi(f'For (0) vs (1,3), {cnt_asym} assignments give T = {", ".join(str(d) for d in diffs3)}; |T| ≥ {abs(obs3)} counts {ext_asym} of {cnt_asym}: p = {p_asym}.',
                 f'对 (0) 与 (1,3)，{cnt_asym} 种分配对应 {", ".join(str(d) for d in diffs3)}；按 |T| ≥ {abs(obs3)} 计入 {cnt_asym} 种中的 {ext_asym} 种：p = {p_asym}。'), s3)

    # Step 4: Takeaway — exact rational arithmetic preserves ties
    s4 = {'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(len(diffs3)):
        s4[f'a-{i}'] = {'fill': TEAL, 'stroke': TEAL}
        s4[f'al-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Index enumeration gives p = {p_tie} for the ties and p = {p_asym} for unequal groups; rational arithmetic keeps a tied value from being missed through rounding.',
                 f'按索引穷举：并列情形 p = {p_tie}，不等大小分组 p = {p_asym}；有理数运算可避免舍入漏掉数学上相等的值。'), s4)

    return sc


for name, fn in [('exact-assignment-distribution', scene_exact_assignment_distribution),
                 ('ties-and-asymmetric-two-sided', scene_ties_and_asymmetric_two_sided)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
