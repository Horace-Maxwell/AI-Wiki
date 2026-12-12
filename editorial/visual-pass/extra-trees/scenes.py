import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('extra-trees')
F = ns['F']
grid_summary = ns['grid_summary']
best_stump = ns['best_stump']

X = ((0, 0), (1, 1), (9, 2), (10, 3))
y = (0, 0, 10, 10)
X_raw = tuple((row[0],) for row in X)
X_rank = tuple((row[1],) for row in X)
G = 10


def cont_gap_probs(vals):
    span = F(vals[-1] - vals[0])
    return tuple(F(b - a, span) for a, b in zip(vals, vals[1:]))


def grid_gap_probs(vals, g=10):
    lo, hi = F(vals[0]), F(vals[-1])
    counts = [0] * (len(vals) - 1)
    for r in range(g):
        t = lo + (hi - lo) * F(2 * r + 1, 2 * g)
        # Convention: x <= t goes left, so partition index is count of vals <= t minus 1
        k = sum(1 for v in vals if v <= t) - 1
        counts[k] += 1
    return tuple(F(c, g) for c in counts)


raw_vals = tuple(row[0] for row in X)
rank_vals = tuple(row[1] for row in X)
p_raw = cont_gap_probs(raw_vals)         # (1/10, 8/10, 1/10)
p_rank_c = cont_gap_probs(rank_vals)     # (1/3, 1/3, 1/3)
p_rank_g = grid_gap_probs(rank_vals, G)  # (3/10, 4/10, 3/10)
assert grid_gap_probs(raw_vals, G) == p_raw

law3 = grid_summary(X_raw, y, grid=G, trees=3)
single_mse = law3['single_mse']          # 10/3
mean_mse = law3['mean_mse']              # 5/9
ens3_mse = law3['expected_ensemble_mse'] # 40/27
var_comp = single_mse - mean_mse         # 25/9
ens10_mse = grid_summary(X_raw, y, grid=G, trees=10)['expected_ensemble_mse']
opt = best_stump(X, y)                   # mse = 0, threshold = 5

OUT = R / 'public' / 'anim' / 'extra-trees'
dims = {}


def scene_value_uniform_vs_gap_uniform():
    sc = Scene(bi('Value-uniform vs rank split probabilities',
                  '数值均匀与秩变换后的划分概率对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.96),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel=bi('partition gap', '切分间隙'),
              ylabel=bi('probability', '概率'), shown=False)

    glabels = [bi('gap 1 (after v₁)', '间隙 1 (v₁ 后)'),
               bi('gap 2 (after v₂)', '间隙 2 (v₂ 后)'),
               bi('gap 3 (after v₃)', '间隙 3 (v₃ 后)')]

    for i, lbl in enumerate(glabels):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        # Raw (0,1,9,10)
        yr = ax.Y(float(p_raw[i]))
        sc.rect(f'br-{i}', cx - 33, yr, 20, ax.Y(0) - yr,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lr-{i}', cx - 14, yr - 6, str(p_raw[i]), size=13, color=BLUE, weight=700, anchor='end', o=0)

        # Rank continuous (0,1,2,3)
        yc = ax.Y(float(p_rank_c[i]))
        sc.rect(f'bc-{i}', cx - 10, yc, 20, ax.Y(0) - yc,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lc-{i}', cx, yc - 6, str(p_rank_c[i]), size=13, color=TEAL, weight=700, o=0)

        # Rank G=10 grid
        yg = ax.Y(float(p_rank_g[i]))
        sc.rect(f'bg-{i}', cx + 13, yg, 20, ax.Y(0) - yg,
                fill=PURPLE, fill_opacity=0.75, stroke=PURPLE, sw=1.2, rx=2, o=0)
        sc.text(f'lg-{i}', cx + 15, yg - 6, str(p_rank_g[i]), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Legend with anchor='start'
    sc.rect('lg1', 118, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 132, 50, '0,1,9,10', size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 202, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 216, 50, bi('rank cont.', '秩连续'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lg3', 294, 41, 10, 10, fill=PURPLE, fill_opacity=0.75, stroke=PURPLE, sw=1.1, rx=2, o=0)
    sc.text('lg3t', 308, 50, bi(f'rank G={G}', f'秩 G={G}'), size=13, color=PURPLE, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Uniform over value range ≠ uniform across gaps',
               '数值范围均匀 ≠ 相邻间隙均匀'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Nonlinear increasing warps keep ranks, can change law',
               '非线性递增变换保留顺序，但可能改变极端随机树的提议分布'),
            size=13, color=GREY, o=0)

    # Step 1: Raw (0,1,9,10) -> 1/10, 8/10, 1/10
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'br-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On (0, 1, 9, 10), continuous and G = {G} uniform thresholds weight partitions by interval length: ({p_raw[0]}, {p_raw[1]}, {p_raw[2]}).',
                 f'在 (0, 1, 9, 10) 上，连续均匀与 G = {G} 网格阈值都按区间长度赋权，概率为 ({p_raw[0]}, {p_raw[1]}, {p_raw[2]})。'), s1)

    # Step 2: Increasing transformation to (0,1,2,3) -> continuous 1/3 each
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        s2[f'br-{i}'] = {'stroke': BLUE}
        s2[f'lr-{i}'] = {'fill': BLUE}
        s2[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lc-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A monotone map to (0, 1, 2, 3) keeps every rank partition, yet changes ideal continuous probabilities to ({p_rank_c[0]}, {p_rank_c[1]}, {p_rank_c[2]}).',
                 f'递增映射为 (0, 1, 2, 3) 保留全部排序划分，但把理想连续概率改成 ({p_rank_c[0]}, {p_rank_c[1]}, {p_rank_c[2]})。'), s2)

    # Step 3: Finite G=10 grid on (0,1,2,3) -> 3/10, 4/10, 3/10
    s3 = {'lg3': {'o': 1}, 'lg3t': {'o': 1}}
    for i in range(3):
        s3[f'bc-{i}'] = {'stroke': TEAL}
        s3[f'lc-{i}'] = {'fill': TEAL}
        s3[f'bg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'lg-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'With G = {G} midpoint grid locations on (0, 1, 2, 3), the finite probabilities are ({p_rank_g[0]}, {p_rank_g[1]}, {p_rank_g[2]}), approximating thirds.',
                 f'在 (0, 1, 2, 3) 上使用 G = {G} 个网格中点时，有限概率为 ({p_rank_g[0]}, {p_rank_g[1]}, {p_rank_g[2]})，近似而非等于三等分。'), s3)

    # Step 4: Takeaway
    s4 = {'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s4[f'bg-{i}'] = {'stroke': PURPLE}
        s4[f'lg-{i}'] = {'fill': PURPLE}
    sc.change(bi('Positive affine rescaling preserves relative gap widths; general increasing warps or outliers reshape Extra Trees’ proposal distribution.',
                 '正仿射变换保留相对间隙宽度；一般递增变换或离群值则会改写极端随机树的提议分布。'), s4)

    return sc


def scene_stump_averaging_mse_limit():
    sc = Scene(bi('Averaging B stumps: MSE limit vs best split',
                  '平均 B 个随机树桩：期望 MSE 极限与最优分裂'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=148,
              xlim=(0.5, 10.5), ylim=(-0.2, 3.8),
              xticks=[2, 4, 6, 8, 10], yticks=[0, 1, 2, 3],
              xlabel=bi('stumps B', '树桩数 B'),
              ylabel=bi('expected MSE', '期望 MSE'), shown=False)

    bs = list(range(1, 11))
    ys = [float(mean_mse + var_comp / b) for b in bs]
    sc.polyline('curve', ax.pts(bs, ys), color=TEAL, sw=2.3, o=0)

    # Asymptote at mean_mse = 5/9
    y_lim = ax.Y(float(mean_mse))
    sc.line('lim-l', ax.X(0.6), y_lim, ax.X(10.4), y_lim, color=RED, sw=1.6, dash='5 3', o=0)
    sc.text('lim-t', ax.X(10.2), y_lim + 14, bi(f'limit {mean_mse}', f'极限 {mean_mse}'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Deterministic best_stump MSE = 0
    y_opt = ax.Y(float(opt.mse))
    sc.line('opt-l', ax.X(0.6), y_opt, ax.X(10.4), y_opt, color=BLUE, sw=1.8, o=0)

    # Key points B=1, B=3, B=10
    sc.circle('p1', ax.X(1), ax.Y(float(single_mse)), r=4.4, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p3', ax.X(3), ax.Y(float(ens3_mse)), r=4.6, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p10', ax.X(10), ax.Y(float(ens10_mse)), r=4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l10', ax.X(10) - 2, ax.Y(float(ens10_mse)) - 10, f'{ens10_mse}',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 250, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi(f'G={G} exact law', f'G={G} 精确期望'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 96, f'B=1: {single_mse}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 122, f'B=3: {ens3_mse}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r3', 318, 148, f'B→∞: {mean_mse}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 318, 174, bi(f'best stump: {opt.mse}', f'确定最优: {opt.mse}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'{mean_mse} is mean-predictor discrepancy, not irreducible noise',
               f'{mean_mse} 是平均预测器平方偏差，不是不可约噪声'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Single stump expected MSE = 10/3
    s1 = ax.show(1)
    s1.update({'p1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For one G = {G} stump on (0, 1, 9, 10), expected training MSE over algorithmic draws is {single_mse}.',
                 f'在 (0, 1, 9, 10) 上，单个 G = {G} 随机树桩对算法抽样取平均的期望训练 MSE 为 {single_mse}。'), s1)

    # Step 2: Averaging B independent stumps -> 5/9 + 25/(9B), B=3 gives 40/27
    sc.change(bi(f'Averaging B independent stumps cuts the variance term by 1/B: {mean_mse} + ({var_comp})/B gives {ens3_mse} at B = 3 and {ens10_mse} at B = 10.',
                 f'平均 B 个独立树桩把方差项缩为 1/B：{mean_mse} + ({var_comp})/B 在 B = 3 时为 {ens3_mse}，B = 10 时为 {ens10_mse}。'), {
        'p1': {'fill': TEAL, 'stroke': WHITE}, 'r1': {'fill': TEAL},
        'curve': {'o': 1, 'stroke': YELLOW},
        'p3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'p10': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l10': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Limit 5/9 vs deterministic best_stump = 0
    sc.change(bi(f'As B → ∞, expected MSE stops at {mean_mse}, whereas deterministic best_stump (threshold {opt.threshold}) achieves MSE {opt.mse}.',
                 f'B → ∞ 时，期望 MSE 停在 {mean_mse}，而确定最优树桩（阈值 {opt.threshold}）的训练 MSE 为 {opt.mse}。'), {
        'curve': {'stroke': TEAL}, 'p3': {'fill': TEAL, 'stroke': WHITE},
        'p10': {'fill': TEAL, 'stroke': WHITE}, 'l10': {'fill': TEAL}, 'r2': {'fill': WHITE},
        'lim-l': {'o': 1, 'stroke': YELLOW}, 'lim-t': {'o': 1, 'fill': YELLOW},
        'opt-l': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'The remaining {mean_mse} is the squared discrepancy of this randomization’s mean predictor on fixed data—not irreducible noise.',
                 f'留下的 {mean_mse} 是该随机机制平均预测器在固定点上的平方偏差，不能叫作不可约噪声。'), {
        'lim-l': {'stroke': RED}, 'lim-t': {'fill': RED}, 'opt-l': {'stroke': BLUE},
        'r3': {'fill': RED}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('value-uniform-vs-gap-uniform', scene_value_uniform_vs_gap_uniform),
                 ('stump-averaging-mse-limit', scene_stump_averaging_mse_limit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
