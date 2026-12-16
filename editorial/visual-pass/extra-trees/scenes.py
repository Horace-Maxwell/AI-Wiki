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
    sc = Scene(bi('Wide gaps get more random split points',
                  '数值间隙越宽，越容易被随机切中'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.96),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel=bi('gap between sorted values', '相邻数值间的三个间隙'),
              ylabel=bi('split chance', '切中概率'), shown=False)

    glabels = [bi('gap 1', '间隙 1'),
               bi('gap 2', '间隙 2'),
               bi('gap 3', '间隙 3')]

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
    sc.rect('lg1', 132, 41, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 146, 50, '0,1,9,10', size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 216, 41, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 230, 50, bi('even 0..3', '等距 0..3'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lg3', 306, 41, 10, 10, fill=PURPLE, fill_opacity=0.75, stroke=PURPLE, sw=1.1, rx=2, o=0)
    sc.text('lg3t', 320, 50, bi(f'{G}-grid', f'{G} 点网格'), size=13, color=PURPLE, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Random over value range favors wide gaps',
               '按数值范围均匀抽切分点，会偏向更宽的间隙'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Stretching values keeps order, changes split odds',
               '非线性拉伸虽保留顺序，却会改变各间隙被抽中的概率'),
            size=13, color=GREY, o=0)

    # Step 1: Raw (0,1,9,10) -> 1/10, 8/10, 1/10
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'br-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up example: on four points from 0 to 10, the wide middle gap gets {p_raw[1]} of random range cuts, leaving {p_raw[0]} for each narrow end.',
                 f'虚构例子：在 0 到 10 的四个点上，随机按范围抽切分点有 {p_raw[1]} 落入中间宽间隙，两端窄间隙各占 {p_raw[0]}。'), s1)

    # Step 2: Increasing transformation to (0,1,2,3) -> continuous 1/3 each
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        s2[f'br-{i}'] = {'stroke': BLUE}
        s2[f'lr-{i}'] = {'fill': BLUE}
        s2[f'bc-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lc-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Respace those four points evenly from 0 to 3: their order stays the same, yet ideal continuous split chances shift to {p_rank_c[0]} for each gap.',
                 f'把这四个点等距改写为 0 到 3：前后顺序没变，理想连续抽样的切分概率却变成了每个间隙各 {p_rank_c[0]}。'), s2)

    # Step 3: Finite G=10 grid on (0,1,2,3) -> 3/10, 4/10, 3/10
    s3 = {'lg3': {'o': 1}, 'lg3t': {'o': 1}}
    for i in range(3):
        s3[f'bc-{i}'] = {'stroke': TEAL}
        s3[f'lc-{i}'] = {'fill': TEAL}
        s3[f'bg-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'lg-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Sampling from {G} evenly spaced grid midpoints on those even points gives {p_rank_g[0]}, {p_rank_g[1]}, and {p_rank_g[2]} — close to equal thirds, not identical.',
                 f'若在这组等距点上改用 {G} 个等距网格中点抽样，三个间隙的概率为 {p_rank_g[0]}、{p_rank_g[1]}、{p_rank_g[2]}，只是近似三等分。'), s3)

    # Step 4: Takeaway
    s4 = {'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(3):
        s4[f'bg-{i}'] = {'stroke': PURPLE}
        s4[f'lg-{i}'] = {'fill': PURPLE}
    sc.change(bi('Uniform across the value range is not uniform across gaps: nonlinear stretching or outliers change which splits Extra Trees proposes most.',
                 '数值范围均匀不等于间隙均匀：非线性拉伸或离群点都会改变极端随机树优先提议哪些切分。'), s4)

    return sc


def scene_stump_averaging_mse_limit():
    sc = Scene(bi('Why averaging random splits leaves a gap',
                  '平均随机切分能降波动，却留有偏差'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=148,
              xlim=(0.5, 10.5), ylim=(-0.2, 3.8),
              xticks=[2, 4, 6, 8, 10], yticks=[0, 1, 2, 3],
              xlabel=bi('averaged trees', '参与平均的树数量'),
              ylabel=bi('average error', '平均平方误差'), shown=False)

    bs = list(range(1, 11))
    ys = [float(mean_mse + var_comp / b) for b in bs]
    sc.polyline('curve', ax.pts(bs, ys), color=TEAL, sw=2.3, o=0)

    # Asymptote at mean_mse = 5/9
    y_lim = ax.Y(float(mean_mse))
    sc.line('lim-l', ax.X(0.6), y_lim, ax.X(10.4), y_lim, color=RED, sw=1.6, dash='5 3', o=0)
    sc.text('lim-t', ax.X(10.2), y_lim + 14, bi(f'floor {mean_mse}', f'下限 {mean_mse}'),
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
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'{G}-grid average', f'{G} 点网格期望'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 96, bi(f'1 tree: {single_mse}', f'1 棵：{single_mse}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 319, 122, bi(f'3 trees: {ens3_mse}', f'3 棵：{ens3_mse}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 319, 148, bi(f'many: {mean_mse}', f'无穷多棵：{mean_mse}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 319, 174, bi(f'best cut: {opt.mse}', f'最优切分：{opt.mse}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Floor {mean_mse} comes from random cuts, not noisy data',
               f'留下的 {mean_mse} 来自随机切分偏移，而非数据噪声'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Single stump expected MSE = 10/3
    s1 = ax.show(1)
    s1.update({'p1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up four-point example, one random one-split tree (a stump) on the {G}-point grid has average squared error {single_mse}.',
                 f'在这个四点虚构例子里，{G} 点网格上单棵随机单次切分树（树桩）的期望平方误差为 {single_mse}。'), s1)

    # Step 2: Averaging B independent stumps -> 5/9 + 25/(9B), B=3 gives 40/27
    sc.change(bi(f'Averaging independent random trees shrinks the random-draw swing: average error drops to {ens3_mse} with 3 trees and {ens10_mse} with 10.',
                 f'把多棵独立随机树取平均可压低抽样波动：3 棵树时期望误差降至 {ens3_mse}，10 棵树时降至 {ens10_mse}。'), {
        'p1': {'fill': TEAL, 'stroke': WHITE}, 'r1': {'fill': TEAL},
        'curve': {'o': 1, 'stroke': YELLOW},
        'p3': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'p10': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l10': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Limit 5/9 vs deterministic best_stump = 0
    sc.change(bi(f'Even with endlessly many random trees, error settles at {mean_mse}, whereas searching every cut finds threshold {opt.threshold} with {opt.mse} error.',
                 f'就算平均无穷多棵随机树，误差也会停在 {mean_mse}；而穷举搜索在切分点 {opt.threshold} 处能达到 {opt.mse} 误差。'), {
        'curve': {'stroke': TEAL}, 'p3': {'fill': TEAL, 'stroke': WHITE},
        'p10': {'fill': TEAL, 'stroke': WHITE}, 'l10': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'lim-l': {'o': 1, 'stroke': YELLOW}, 'lim-t': {'o': 1, 'fill': YELLOW},
        'opt-l': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'In this small example, the leftover {mean_mse} is not data noise — it is the gap between the average random tree and these noiseless points.',
                 f'在这个小例子里，剩下的 {mean_mse} 并非数据噪声，而是随机树的平均预测与这组无噪数据之间的偏差。'), {
        'lim-l': {'stroke': RED}, 'lim-t': {'fill': RED}, 'opt-l': {'stroke': BLUE},
        'r3': {'fill': RED}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('value-uniform-vs-gap-uniform', scene_value_uniform_vs_gap_uniform),
                 ('stump-averaging-mse-limit', scene_stump_averaging_mse_limit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
