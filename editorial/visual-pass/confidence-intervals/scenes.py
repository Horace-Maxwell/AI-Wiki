import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('confidence-intervals')
F = ns['F']
wilson = ns['wilson']
coverage = ns['coverage']

n_trials = 20
p_true = F(1, 20)                                       # 0.05
lo0, hi0 = wilson(0, n_trials)                          # 0.0, 0.1611...
ks_show = [0, 1, 2, 3]
w_ivs = [wilson(k, n_trials) for k in ks_show]
accepted_k = [k for k in range(n_trials + 1)
              if F(wilson(k, n_trials)[0]) <= p_true <= F(wilson(k, n_trials)[1])]  # [0, 1, 2]
acc_set = '{' + ', '.join(str(k) for k in accepted_k) + '}'
cov_p05 = float(coverage(n_trials, p_true))             # 0.924516
wald_miss_05 = float((1 - p_true) ** n_trials)          # 0.3585

p_grid = [F(1, 100), F(1, 20), F(1, 10), F(1, 2)]
cov_grid = [float(coverage(n_trials, p)) for p in p_grid]

OUT = R / 'public' / 'anim' / 'confidence-intervals'
dims = {}


def scene_wilson_vs_wald_boundary():
    sc = Scene(bi(f'Random intervals vs. fixed p = {float(p_true):g} (n={n_trials})',
                  f'随机区间 vs. 固定 p = {float(p_true):g}（n={n_trials}）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=324, h=146,
              xlim=(-0.02, 0.56), ylim=(-0.6, 3.6),
              xticks=[0, 0.1, 0.2, 0.3, 0.4, 0.5], yticks=[0, 1, 2, 3],
              xlabel='p', ylabel='k', shown=False)

    # Fixed true p = 0.05 vertical dashed line
    sc.line('p-line', ax.X(float(p_true)), ax.Y(-0.5), ax.X(float(p_true)), ax.Y(3.5),
            color=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.text('p-lbl', ax.X(float(p_true)) + 5, ax.Y(3.38), f'p = {float(p_true):g}',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Wald at k=0 collapses to [0, 0]
    sc.circle('wald0', ax.X(0.0), ax.Y(0.0), 5.5, fill=RED, o=0)
    sc.line('wald0-ld', ax.X(0.0) + 4, ax.Y(0.0) - 4, 88, 166, color=DIM, sw=1.1, dash='2 2', o=0)
    sc.text('wald0-l', 92, 170,
            bi(f'Wald k=0: [0,0] (P(K=0)={wald_miss_05:.4f})', f'Wald k=0: [0,0]（P(K=0)={wald_miss_05:.4f}）'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Wilson intervals for k = 0, 1, 2, 3
    for k, (lo, hi) in zip(ks_show, w_ivs):
        hits = F(lo) <= p_true <= F(hi)
        col = TEAL if hits else RED
        sc.line(f'iv-{k}', ax.X(lo), ax.Y(k), ax.X(hi), ax.Y(k), color=col, sw=3.2, o=0)
        sc.circle(f'ivl-{k}', ax.X(lo), ax.Y(k), 3.6, fill=col, o=0)
        sc.circle(f'ivr-{k}', ax.X(hi), ax.Y(k), 3.6, fill=col, o=0)
        sc.text(f'ivt-{k}', ax.X(hi) + 6, ax.Y(k) + 4, f'[{lo:.3f}, {hi:.3f}]',
                size=13, color=col, weight=700, anchor='start', o=0)

    sc.text('iv3-lo', ax.X(w_ivs[3][0]) + 4, ax.Y(3) + 15,
            f'{w_ivs[3][0]:.3f} > {float(p_true):g}', size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Intervals move with K; k ∈ {acc_set} cover p={float(p_true):g}',
               f'区间随计数 K 变化；k ∈ {acc_set} 覆盖 p={float(p_true):g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed p = 0.05 and Wald collapse at k = 0
    s1 = ax.show(1)
    s1.update({'p-line': {'o': 1}, 'p-lbl': {'o': 1},
               'wald0': {'o': 1, 'fill': YELLOW}, 'wald0-l': {'o': 1, 'fill': YELLOW}, 'wald0-ld': {'o': 1}})
    sc.change(bi(f'Hold true p = {float(p_true):g} fixed. At k = 0 failures in n = {n_trials}, Wald collapses to [0, 0], missing p with prob {wald_miss_05:.4f}.',
                 f'保持真值 p = {float(p_true):g} 不变。n = {n_trials} 次零失败时，Wald 坍缩成 [0, 0]，以 {wald_miss_05:.4f} 概率漏掉真值。'), s1)

    # Step 2: Wilson at k = 0 gives [0, 0.161]
    sc.change(bi(f'Inverting the score inequality gives Wilson [0, {hi0:.4f}] at k = 0—nonzero width that covers p = {float(p_true):g}.',
                 f'反解得分不等式得到 k = 0 时的 Wilson 区间 [0, {hi0:.4f}]：边界处宽度非零，覆盖 p = {float(p_true):g}。'), {
        'wald0': {'o': 0}, 'wald0-l': {'o': 0}, 'wald0-ld': {'o': 0},
        'iv-0': {'o': 1, 'stroke': YELLOW}, 'ivl-0': {'o': 1, 'fill': YELLOW},
        'ivr-0': {'o': 1, 'fill': YELLOW}, 'ivt-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: k = 1 and k = 2 also cover p = 0.05
    sc.change(bi(f'Across repeated samples, k = 1 and k = 2 also cover p = {float(p_true):g}; total binomial prob of k ∈ {acc_set} is {cov_p05:.4f}.',
                 f'在重复抽样中，k = 1 与 k = 2 也覆盖 p = {float(p_true):g}；k ∈ {acc_set} 的总二项概率为 {cov_p05:.4f}。'), {
        'iv-0': {'stroke': TEAL}, 'ivl-0': {'fill': TEAL}, 'ivr-0': {'fill': TEAL}, 'ivt-0': {'fill': TEAL},
        'iv-1': {'o': 1, 'stroke': YELLOW}, 'ivl-1': {'o': 1, 'fill': YELLOW},
        'ivr-1': {'o': 1, 'fill': YELLOW}, 'ivt-1': {'o': 1, 'fill': YELLOW},
        'iv-2': {'o': 1, 'stroke': YELLOW}, 'ivl-2': {'o': 1, 'fill': YELLOW},
        'ivr-2': {'o': 1, 'fill': YELLOW}, 'ivt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: k = 3 misses p = 0.05 (red); intervals are random, not p
    sc.change(bi(f'At k = 3 the lower bound {w_ivs[3][0]:.3f} > {float(p_true):g} misses: coverage is a repeated-sampling rate of the rule, not P(p ∈ C | x).',
                 f'k = 3 时下界 {w_ivs[3][0]:.3f} > {float(p_true):g} 未覆盖：置信水平是规则的重复抽样覆盖率，不是 P(p ∈ C | x)。'), {
        'iv-1': {'stroke': TEAL}, 'ivl-1': {'fill': TEAL}, 'ivr-1': {'fill': TEAL}, 'ivt-1': {'fill': TEAL},
        'iv-2': {'stroke': TEAL}, 'ivl-2': {'fill': TEAL}, 'ivr-2': {'fill': TEAL}, 'ivt-2': {'fill': TEAL},
        'iv-3': {'o': 1}, 'ivl-3': {'o': 1}, 'ivr-3': {'o': 1}, 'ivt-3': {'o': 1}, 'iv3-lo': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_wilson_actual_coverage():
    sc = Scene(bi(f'Nominal 95% Wilson: actual coverage (n={n_trials})',
                  f'名义 95% Wilson 区间：实际覆盖率（n={n_trials}）'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=318, h=146,
              xlim=(-0.5, 3.5), ylim=(0.88, 1.01),
              xticks=[], yticks=[0.90, 0.95, 1.00],
              xlabel=bi('true p', '真实 p'), ylabel=bi('coverage', '覆盖率'), shown=False)

    # Nominal 0.95 dashed reference line
    sc.line('nom', ax.X(-0.5), ax.Y(0.95), ax.X(3.5), ax.Y(0.95), color=YELLOW, sw=1.6, dash='5 3', o=0)
    sc.text('nom-l', ax.X(1), ax.Y(0.95) - 6, bi('nominal 0.95', '名义 0.95'),
            size=13, color=YELLOW, weight=700, o=0)

    # Lollipops anchored at the nominal 0.95 reference line (no misleading zero-truncated bar height)
    for i, (pv, cv) in enumerate(zip(p_grid, cov_grid)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0.88), cx, ax.Y(0.88) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0.88) + 17, f'{float(pv):g}', size=13, color=GREY, o=0)
        col = RED if cv < 0.95 else TEAL
        y_dot = ax.Y(cv)
        sc.line(f'st-{i}', cx, ax.Y(0.95), cx, y_dot, color=col, sw=2.6, o=0)
        sc.circle(f'b-{i}', cx, y_dot, 5.2, fill=col, stroke=col, sw=1.4, o=0)
        lbl_y = y_dot + 18 if cv < 0.95 else y_dot - 10
        sc.text(f'bl-{i}', cx, lbl_y, f'{cv:.4f}', size=13, color=col, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Wilson can overcover or undercover nominal 95%',
               '近似 Wilson 区间可能高于或低于名义 95%'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Nominal 95% line and p = 0.01 overcoverage
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'nom': {'o': 1}, 'nom-l': {'o': 1},
               'st-0': {'o': 1, 'stroke': YELLOW}, 'b-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'bl-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Enumerating k = 0..{n_trials} at p = {float(p_grid[0]):g} gives exact coverage {cov_grid[0]:.4f}, above nominal 0.95.',
                 f'在 p = {float(p_grid[0]):g} 处枚举全部 k = 0..{n_trials}，实际覆盖率为 {cov_grid[0]:.4f}，高于名义 0.95。'), s1)

    # Step 2: p = 0.05 undercoverage (0.9245 < 0.95)
    sc.change(bi(f'At p = {float(p_grid[1]):g}, accepted counts k ∈ {acc_set} total {cov_grid[1]:.4f} — below the nominal 0.95 label.',
                 f'在 p = {float(p_grid[1]):g} 处，覆盖真值的计数 k ∈ {acc_set} 合计概率仅 {cov_grid[1]:.4f}，低于名义 0.95。'), {
        'st-0': {'stroke': TEAL}, 'b-0': {'fill': TEAL, 'stroke': TEAL}, 'bl-0': {'fill': TEAL},
        'st-1': {'o': 1, 'stroke': YELLOW}, 'b-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'bl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: p = 0.10 and p = 0.50 exceed 0.95
    sc.change(bi(f'At p = {float(p_grid[2]):g} and {float(p_grid[3]):g}, coverage returns above 0.95 ({cov_grid[2]:.4f} and {cov_grid[3]:.4f}).',
                 f'在 p = {float(p_grid[2]):g} 与 {float(p_grid[3]):g} 处，覆盖率又回到 0.95 以上（{cov_grid[2]:.4f} 与 {cov_grid[3]:.4f}）。'), {
        'st-1': {'stroke': RED}, 'b-1': {'fill': RED, 'stroke': RED}, 'bl-1': {'fill': RED},
        'nom': {'stroke': GREY}, 'nom-l': {'fill': GREY},
        'st-2': {'o': 1, 'stroke': YELLOW}, 'b-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'bl-2': {'o': 1, 'fill': YELLOW},
        'st-3': {'o': 1, 'stroke': YELLOW}, 'b-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('“95%” is a nominal target for this approximate rule; check actual finite-sample coverage under the stated model.',
                 '“95%”只是该近似规则的名义目标；应在所述模型下检查实际有限样本覆盖率。'), {
        'st-2': {'stroke': TEAL}, 'b-2': {'fill': TEAL, 'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'st-3': {'stroke': TEAL}, 'b-3': {'fill': TEAL, 'stroke': TEAL}, 'bl-3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('wilson-vs-wald-boundary', scene_wilson_vs_wald_boundary),
                 ('wilson-actual-coverage', scene_wilson_actual_coverage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
