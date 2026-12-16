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
    sc = Scene(bi(f'Random intervals around fixed p = {float(p_true):g}',
                  f'围绕固定真值 p = {float(p_true):g} 的随机区间'), h=308)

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
            bi(f'Wald k = 0: [0, 0] (miss {wald_miss_05:.4f})', f'Wald k = 0: [0, 0]（漏掉概率 {wald_miss_05:.4f}）'),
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
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Intervals shift with count K; k ∈ {acc_set} cover p = {float(p_true):g}',
               f'区间随随机计数 K 移动；k ∈ {acc_set} 覆盖 p = {float(p_true):g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed p = 0.05 and Wald collapse at k = 0
    s1 = ax.show(1)
    s1.update({'p-line': {'o': 1}, 'p-lbl': {'o': 1},
               'wald0': {'o': 1, 'fill': YELLOW}, 'wald0-l': {'o': 1, 'fill': YELLOW}, 'wald0-ld': {'o': 1}})
    sc.change(bi(f'Hold true rate p = {float(p_true):g} fixed: with zero failures in twenty tests, the naive Wald range collapses to [0, 0], missing p with chance {wald_miss_05:.4f}.',
                 f'固定真实失败率 p = {float(p_true):g}：二十次测试零失败时，简单 Wald 区间坍缩成 [0, 0]，会有 {wald_miss_05:.4f} 的概率漏掉真值。'), s1)

    # Step 2: Wilson at k = 0 gives [0, 0.161]
    sc.change(bi(f'Keeping candidate p inside the variance gives the Wilson range [0, {hi0:.4f}] at k = 0—still wide enough to cover true p = {float(p_true):g}.',
                 f'将候选 p 保留在方差公式中反解，在 k = 0 得非零宽度 [0, {hi0:.4f}]，覆盖 p = {float(p_true):g}。'), {
        'wald0': {'o': 0}, 'wald0-l': {'o': 0}, 'wald0-ld': {'o': 0},
        'iv-0': {'o': 1, 'stroke': YELLOW}, 'ivl-0': {'o': 1, 'fill': YELLOW},
        'ivr-0': {'o': 1, 'fill': YELLOW}, 'ivt-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: k = 1 and k = 2 also cover p = 0.05
    sc.change(bi(f'In repeated twenty-test batches, one or two failures also yield ranges covering p = {float(p_true):g}; counts zero through two total {cov_p05:.4f} probability.',
                 f'在重复抽取的二十次测试中，出现一或两次失败算出的区间也能覆盖 p = {float(p_true):g}；零至两次失败的二项概率合计为 {cov_p05:.4f}。'), {
        'iv-0': {'stroke': TEAL}, 'ivl-0': {'fill': TEAL}, 'ivr-0': {'fill': TEAL}, 'ivt-0': {'fill': TEAL},
        'iv-1': {'o': 1, 'stroke': YELLOW}, 'ivl-1': {'o': 1, 'fill': YELLOW},
        'ivr-1': {'o': 1, 'fill': YELLOW}, 'ivt-1': {'o': 1, 'fill': YELLOW},
        'iv-2': {'o': 1, 'stroke': YELLOW}, 'ivl-2': {'o': 1, 'fill': YELLOW},
        'ivr-2': {'o': 1, 'fill': YELLOW}, 'ivt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: k = 3 misses p = 0.05 (red); intervals are random, not p
    sc.change(bi(f'At k = 3 failures, lower edge {w_ivs[3][0]:.3f} sits above {float(p_true):g} and misses: the interval shifts from sample to sample while p stays fixed.',
                 f'当失败次数达到 k = 3 时，区间下端 {w_ivs[3][0]:.3f} 高于 {float(p_true):g} 而漏掉真值：随机跳动的是区间，真值 p 始终固定。'), {
        'iv-1': {'stroke': TEAL}, 'ivl-1': {'fill': TEAL}, 'ivr-1': {'fill': TEAL}, 'ivt-1': {'fill': TEAL},
        'iv-2': {'stroke': TEAL}, 'ivl-2': {'fill': TEAL}, 'ivr-2': {'fill': TEAL}, 'ivt-2': {'fill': TEAL},
        'iv-3': {'o': 1}, 'ivl-3': {'o': 1}, 'ivr-3': {'o': 1}, 'ivt-3': {'o': 1}, 'iv3-lo': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_wilson_actual_coverage():
    sc = Scene(bi(f'Actual coverage of 95% Wilson (n = {n_trials})',
                  '95% Wilson 区间的实际覆盖率'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=318, h=146,
              xlim=(-0.5, 3.5), ylim=(0.88, 1.01),
              xticks=[], yticks=[0.90, 0.95, 1.00],
              xlabel=bi('true p', '真实 p'), ylabel=bi('coverage', '覆盖率'), shown=False)

    # Nominal 0.95 dashed reference line
    sc.line('nom', ax.X(-0.5), ax.Y(0.95), ax.X(3.5), ax.Y(0.95), color=YELLOW, sw=1.6, dash='5 3', o=0)
    sc.text('nom-l', ax.X(1), ax.Y(0.95) - 6, bi('target 0.95', '名义目标 0.95'),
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
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Approximate Wilson can sit above or below 95%',
               '近似 Wilson 区间的实际覆盖率可能高于或低于 95%'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Nominal 95% line and p = 0.01 overcoverage
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'nom': {'o': 1}, 'nom-l': {'o': 1},
               'st-0': {'o': 1, 'stroke': YELLOW}, 'b-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'bl-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Summing probabilities of every count from zero to {n_trials} whose interval covers p = {float(p_grid[0]):g} gives exact coverage {cov_grid[0]:.4f}, above target 0.95.',
                 f'在 p = {float(p_grid[0]):g} 处累加零到 {n_trials} 中所有能覆盖真值的计数概率，实际覆盖率为 {cov_grid[0]:.4f}，高于名义目标 0.95。'), s1)

    # Step 2: p = 0.05 undercoverage (0.9245 < 0.95)
    sc.change(bi(f'At p = {float(p_grid[1]):g}, only counts zero through two cover p, and their exact probabilities sum to {cov_grid[1]:.4f}—dipping below the 0.95 target.',
                 f'在 p = {float(p_grid[1]):g} 处，仅有零至两次失败的区间包含真值，精确覆盖率降至 {cov_grid[1]:.4f}，低于名义值 0.95。'), {
        'st-0': {'stroke': TEAL}, 'b-0': {'fill': TEAL, 'stroke': TEAL}, 'bl-0': {'fill': TEAL},
        'st-1': {'o': 1, 'stroke': YELLOW}, 'b-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'bl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: p = 0.10 and p = 0.50 exceed 0.95
    sc.change(bi(f'At p = {float(p_grid[2]):g} and p = {float(p_grid[3]):g}, actual coverage climbs back above the target line to {cov_grid[2]:.4f} and {cov_grid[3]:.4f}.',
                 f'在 p = {float(p_grid[2]):g} 与 p = {float(p_grid[3]):g} 处，实际覆盖率又回到名义线以上，分别为 {cov_grid[2]:.4f} 与 {cov_grid[3]:.4f}。'), {
        'st-1': {'stroke': RED}, 'b-1': {'fill': RED, 'stroke': RED}, 'bl-1': {'fill': RED},
        'nom': {'stroke': GREY}, 'nom-l': {'fill': GREY},
        'st-2': {'o': 1, 'stroke': YELLOW}, 'b-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'bl-2': {'o': 1, 'fill': YELLOW},
        'st-3': {'o': 1, 'stroke': YELLOW}, 'b-3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Because Wilson relies on a normal approximation, “95%” is its nominal target—actual finite-sample coverage varies with true p.',
                 '由于 Wilson 区间基于正态近似，“95%”只是名义目标水平，有限样本下的真实覆盖率会随真值 p 起伏。'), {
        'st-2': {'stroke': TEAL}, 'b-2': {'fill': TEAL, 'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'st-3': {'stroke': TEAL}, 'b-3': {'fill': TEAL, 'stroke': TEAL}, 'bl-3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('wilson-vs-wald-boundary', scene_wilson_vs_wald_boundary),
                 ('wilson-actual-coverage', scene_wilson_actual_coverage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
