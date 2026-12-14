import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('learning-to-rank')
pairwise_objective = ns['pairwise_objective']
fit_ranker = ns['fit_ranker']
ndcg = ns['ndcg']

queries = [[(0, 2), (1, 1), (2, 0)], [(1, 1), (3, 0)]]
w_fit, history = fit_ranker(queries, steps=300, rate=0.1)
j0, j_end = history[0], history[-1]
loss_q0_0, grad_q0_0 = pairwise_objective([queries[0]], 0.0)

# Query-level score invariance: adding +5 to every feature in query 0 doesn't change pairwise differences
shifted_q0 = [(x + 5, r) for x, r in queries[0]]
j_shift, _ = pairwise_objective([shifted_q0, queries[1]], w_fit)

# NDCG before (w = 1) vs after (w = w_fit)
q0_x, q0_g = [v for v, _ in queries[0]], [r for _, r in queries[0]]
q1_x, q1_g = [v for v, _ in queries[1]], [r for _, r in queries[1]]
n0_bef = ndcg(q0_x, q0_g, len(q0_x))
n0_aft = ndcg([w_fit * v for v in q0_x], q0_g, len(q0_x))
n1_bef = ndcg(q1_x, q1_g, len(q1_x))
n1_aft = ndcg([w_fit * v for v in q1_x], q1_g, len(q1_x))

# Scaling w by 2 keeps NDCG = 1.0; pure pairwise loss falls while λ penalty raises J
w_double = 2 * w_fit
n0_dbl = ndcg([w_double * v for v in q0_x], q0_g, len(q0_x))
j_dbl, _ = pairwise_objective(queries, w_double)
pure_fit, _ = pairwise_objective(queries, w_fit, penalty=0.0)
pure_dbl, _ = pairwise_objective(queries, w_double, penalty=0.0)
ndcg_zero = ndcg([1.0, 2.0, 3.0], [0, 0, 0], 3)

# Per-query pair counts
n_pairs_q0 = sum(1 for _, ri in queries[0] for _, rj in queries[0] if ri > rj)
n_pairs_q1 = sum(1 for _, ri in queries[1] for _, rj in queries[1] if ri > rj)

OUT = R / 'public' / 'anim' / 'learning-to-rank'
dims = {}


def sm(s):
    return str(s).replace('-', '−')


def scene_pairwise_loss_and_weight_descent():
    sc = Scene(bi('Pairwise objective J(w) & 300-step descent',
                  '成对目标 J(w) 与 300 步梯度下降'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=170, h=126,
              xlim=(-10, 310), ylim=(0.0, 2.1),
              xticks=[0, 100, 200, 300], yticks=[0, 1, 2],
              xlabel=bi('step', '迭代步数'), ylabel='J(w)', shown=False)

    idxs = list(range(0, 301, 5))
    sc.polyline('curve', ax.pts(idxs, [history[i] for i in idxs]), color=BLUE, sw=2.4, o=0)
    sc.circle('p0', ax.X(0), ax.Y(j0), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pend', ax.X(300), ax.Y(j_end), 4.8, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l0', ax.X(0) + 10, ax.Y(j0) + 4, f'{j0:.2f}', size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('lend', ax.X(300) - 6, ax.Y(j_end) - 10, f'{j_end:.2f}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 222, 46, 172, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 64, bi('Shared scalar w', '共享标量权重 w'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, bi('w=0 grad = 2/3', 'w=0 梯度 = 2/3'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 308, 108, f'J₀ = {j0:.4f}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 308, 130, f'J₃₀₀ = {j_end:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 308, 152, f'w* = {sm(f"{w_fit:.4f}")}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 174, bi(f'same shift: J = {j_shift:.4f}', f'同一平移: J = {j_shift:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r6', 308, 198, bi(f'Q0({n_pairs_q0}p)½ + Q1({n_pairs_q1}p)½', f'Q0({n_pairs_q0}对)½ + Q1({n_pairs_q1}对)½'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Equal query weight (½ each); λ keeps w* finite',
               '每查询等权（各 1/2）；λ 惩罚使最优点有限'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Hand-checked gradient at w = 0 and initial objective at w = 1
    s1 = ax.show(1)
    s1.update({
        'p0': {'o': 1, 'fill': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At w = 0, query 0 has loss log 2 (≈ {loss_q0_0:.4f}) and gradient 2/3 (≈ {grad_q0_0:.4f}), pushing w negative; descent starts at w = 1 with J = {j0:.4f}.',
                 f'w = 0 时查询 0 损失 log 2（≈ {loss_q0_0:.4f}）、梯度 2/3（≈ {grad_q0_0:.4f}），推动 w 变负；演示从 w = 1、J = {j0:.4f} 出发。'), s1)

    # Step 2: 300 steps descend to w = -1.4079, J = 0.2108
    sc.change(bi(f'Over 300 gradient steps (rate 0.1, λ = 0.1), J(w) drops to {j_end:.4f} and settles at finite w = {sm(f"{w_fit:.4f}")}.',
                 f'经 300 步梯度下降（步长 0.1、λ = 0.1），J(w) 降至 {j_end:.4f}，权重停在有限值 w = {sm(f"{w_fit:.4f}")}。'), {
        'p0': {'fill': RED}, 'l0': {'fill': RED}, 'r1': {'fill': PURPLE}, 'r2': {'fill': RED},
        'curve': {'o': 1, 'stroke': YELLOW}, 'pend': {'o': 1, 'fill': YELLOW}, 'lend': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Within-query constant shift leaves pairwise loss unchanged
    sc.change(bi(f'Adding the same constant to every score in a query cancels from every score gap Δ, leaving J(w) unchanged at {j_shift:.4f}.',
                 f'给同一查询内所有分数加上同一常数会在分数差 Δ 中抵消，成对目标仍保持 {j_shift:.4f} 不变。'), {
        'curve': {'stroke': BLUE}, 'pend': {'fill': TEAL}, 'lend': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (exact wording from batch-45.md)
    sc.change(bi('Averaging pairs within each query, then across queries, means a query with many pairs does not automatically dominate.',
                 '先在每个查询内平均文档对，再平均查询，避免文档对多的查询自动占主导。'), {
        'r5': {'fill': BLUE},
        'r6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ndcg_vs_pairwise_loss():
    sc = Scene(bi('NDCG rankings vs pairwise logistic loss',
                  'NDCG 排序质量与成对 Logistic 损失对比'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=170, h=124,
              xlim=(-0.6, 1.6), ylim=(0.0, 1.18),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('NDCG', 'NDCG 值'), shown=False)
    sc.text('xl-t', 129, ax.Y(0) + 36, bi('query group', '查询分组'), size=13, color=GREY, o=0)

    pairs = [
        (0, bi('Query 0', '查询 0'), n0_bef, n0_aft),
        (1, bi('Query 1', '查询 1'), n1_bef, n1_aft),
    ]
    for i, lbl, vb, va in pairs:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yb, ya = ax.Y(vb), ax.Y(va)
        sc.rect(f'bb-{i}', cx - 24, yb, 20, ax.Y(0) - yb,
                fill=RED, fill_opacity=0.78, stroke=RED, sw=1.2, rx=2, o=0)
        sc.rect(f'ba-{i}', cx + 4, ya, 20, ax.Y(0) - ya,
                fill=TEAL, fill_opacity=0.80, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lb-{i}', cx - 14, yb - 6, f'{vb:.2f}', size=13, color=RED, weight=700, o=0)
        sc.text(f'la-{i}', cx + 14, ya - 6, f'{va:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 222, 46, 172, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 64, bi('Loss vs NDCG', '损失与指标差异'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, f'Q0: {n0_bef:.3f} → {n0_aft:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 308, 108, f'Q1: {n1_bef:.3f} → {n1_aft:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 132, bi(f'2w*: NDCG={n0_dbl:.2f}', f'2w*: NDCG 仍为 {n0_dbl:.2f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 308, 154, bi(f'loss: {pure_fit:.4f}→{pure_dbl:.4f}', f'纯损: {pure_fit:.4f}→{pure_dbl:.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 308, 176, f'J: {j_end:.4f} → {j_dbl:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 308, 198, bi(f'all 0s → {ndcg_zero}', f'全零等级 → {ndcg_zero}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Pairwise loss ≠ NDCG; train fit ≠ unseen queries',
               '成对损失 ≠ NDCG；训练满分不代表未见查询'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial NDCG before training (w = 1)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'bb-0': {'o': 1, 'stroke': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Before training (raw feature order w = 1), Query 0 scores NDCG {n0_bef:.4f} and Query 1 scores {n1_bef:.4f}.',
                 f'训练前按原始特征顺序（w = 1），查询 0 的 NDCG 为 {n0_bef:.4f}，查询 1 为 {n1_bef:.4f}。'), s1)

    # Step 2: After training (w = -1.4079), both reach 1.0000
    sc.change(bi(f'With fitted w = {sm(f"{w_fit:.4f}")}, both training queries reverse into ideal order and reach NDCG = {n0_aft:.4f}.',
                 f'拟合得到 w = {sm(f"{w_fit:.4f}")} 后，两个训练查询都排成理想顺序，NDCG 均达到 {n0_aft:.4f}。'), {
        'bb-0': {'stroke': RED}, 'lb-0': {'fill': RED},
        'bb-1': {'stroke': RED}, 'lb-1': {'fill': RED},
        'ba-0': {'o': 1, 'stroke': YELLOW}, 'la-0': {'o': 1, 'fill': YELLOW},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'la-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact wording from batch-45.md (2w* pure loss vs J)
    sc.change(bi(f'At 2w*, NDCG stays {n0_dbl:.2f}; the unregularized pairwise loss falls to {pure_dbl:.4f} while the penalty raises J to {j_dbl:.4f}.',
                 f'在 2w* 处 NDCG 仍为 {n0_dbl:.2f}；未加正则的成对损失降到 {pure_dbl:.4f}，而惩罚项使 J 升到 {j_dbl:.4f}。'), {
        'ba-0': {'stroke': TEAL}, 'la-0': {'fill': TEAL},
        'ba-1': {'stroke': TEAL}, 'la-1': {'fill': TEAL},
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Separate step for all-zero grades returning None
    sc.change(bi(f'When every grade in a query is 0, ideal DCG is 0, so the helper returns {ndcg_zero}; declare a convention before averaging queries.',
                 f'当某个查询的相关性等级全为 0 时，理想 DCG 为 0，函数返回 {ndcg_zero}；跨查询平均前须明确约定。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': PURPLE}, 'r5': {'fill': PURPLE},
        'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('NDCG tracks rank positions while logistic loss tracks score gaps; report cutoff, gain, tie policy, and held-out query splits.',
                 'NDCG 跟踪名次位置，成对损失跟踪分数间隔；评测时应报告截断位置、增益、平局规则并按查询划分留出集。'), {
        'r6': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('pairwise-loss-and-weight-descent', scene_pairwise_loss_and_weight_descent),
                 ('ndcg-vs-pairwise-loss', scene_ndcg_vs_pairwise_loss)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
