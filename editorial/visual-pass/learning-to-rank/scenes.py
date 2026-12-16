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
    sc = Scene(bi('Learning one weight to put better items first',
                  '学习一个权重，把更相关的结果排前面'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=170, h=126,
              xlim=(-10, 310), ylim=(0.0, 2.1),
              xticks=[0, 100, 200, 300], yticks=[0, 1, 2],
              xlabel=bi('training step', '训练步数'), ylabel=bi('cost', '总损失'), shown=False)

    idxs = list(range(0, 301, 5))
    sc.polyline('curve', ax.pts(idxs, [history[i] for i in idxs]), color=BLUE, sw=2.4, o=0)
    sc.circle('p0', ax.X(0), ax.Y(j0), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pend', ax.X(300), ax.Y(j_end), 4.8, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l0', ax.X(0) + 10, ax.Y(j0) + 4, f'{j0:.2f}', size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('lend', ax.X(300) - 6, ax.Y(j_end) - 10, f'{j_end:.2f}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 222, 46, 172, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 64, bi('One shared weight w', '共享权重 w'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, bi('at w = 0: slope 2/3', 'w = 0 时斜率 2/3'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 308, 108, bi(f'start: {j0:.4f}', f'初始损失: {j0:.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 308, 130, bi(f'step 300: {j_end:.4f}', f'300 步后: {j_end:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 308, 152, bi(f'best w = {sm(f"{w_fit:.4f}")}', f'学得 w = {sm(f"{w_fit:.4f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 174, bi(f'+5 shift: {j_shift:.4f}', f'整体 +5: {j_shift:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r6', 308, 198, bi('2 queries, 1/2 each', '两个查询各占 1/2'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Equal say per query; penalty keeps w finite',
               '每个查询权重相等；惩罚让权重保持有限'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial state
    s1 = ax.show(1)
    s1.update({
        'p0': {'o': 1, 'fill': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In two tiny made-up queries, smaller features are better; starting at wrong weight w = 1 gives a high total cost of {j0:.4f}.',
                 f'在这两个虚构小查询里，特征越小越相关；从方向相反的权重 w = 1 出发，初始总损失高达 {j0:.4f}。'), s1)

    # Step 2: 300 steps descend to w = -1.4079, J = 0.2108
    sc.change(bi(f'Over 300 steps, the weight flips negative to {sm(f"{w_fit:.4f}")} and cost drops to {j_end:.4f}, while a small penalty stops w from growing forever.',
                 f'经过 300 步调整，权重转为负数 {sm(f"{w_fit:.4f}")}，损失降到 {j_end:.4f}；小惩罚项阻止了权重无限增大。'), {
        'p0': {'fill': RED}, 'l0': {'fill': RED}, 'r1': {'fill': PURPLE}, 'r2': {'fill': RED},
        'curve': {'o': 1, 'stroke': YELLOW}, 'pend': {'o': 1, 'fill': YELLOW}, 'lend': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Within-query constant shift leaves pairwise loss unchanged
    sc.change(bi(f'Adding 5 to every feature in one query cancels out in every pair gap, leaving the total cost unchanged at {j_shift:.4f}.',
                 f'给同一查询的所有特征都加 5，两两相减时就会抵消，总损失仍停在 {j_shift:.4f} 不变。'), {
        'curve': {'stroke': BLUE}, 'pend': {'fill': TEAL}, 'lend': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Averaging pairs inside each query first gives every query an equal voice, so a long list does not drown out a short one.',
                 '先在每个查询内部平均文档对，再对查询取平均，结果多的查询就不会淹没结果少的查询。'), {
        'r5': {'fill': BLUE},
        'r6': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ndcg_vs_pairwise_loss():
    sc = Scene(bi('Smooth pair loss vs. actual list ranking',
                  '平滑成对损失与实际列表排名的区别'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=170, h=124,
              xlim=(-0.6, 1.6), ylim=(0.0, 1.18),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('rank score', '排序得分'), shown=False)
    sc.text('xl-t', 129, ax.Y(0) + 36, bi('two made-up queries', '两个虚构查询'), size=13, color=GREY, o=0)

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
    sc.text('ch', 308, 64, bi('Rank score (NDCG)', '排序得分 (NDCG)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, f'Q0: {n0_bef:.2f} → {n0_aft:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 308, 108, f'Q1: {n1_bef:.2f} → {n1_aft:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 132, bi(f'double w: still {n0_dbl:.2f}', f'权重翻倍: 仍为 {n0_dbl:.2f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 308, 154, bi(f'pair loss: {pure_fit:.2f}→{pure_dbl:.2f}', f'成对损失: {pure_fit:.2f}→{pure_dbl:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 308, 176, bi(f'with penalty: {j_end:.2f}→{j_dbl:.2f}', f'含惩罚项: {j_end:.2f}→{j_dbl:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 308, 198, bi('all grade 0: undefined', '全为不相关: 无定义'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Rank score tracks order; loss tracks gaps',
               '排序得分只看名次；成对损失还看分差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial NDCG before training (w = 1)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'bb-0': {'o': 1, 'stroke': YELLOW}, 'lb-0': {'o': 1, 'fill': YELLOW},
        'bb-1': {'o': 1, 'stroke': YELLOW}, 'lb-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up example, ranking quality (NDCG, up to 1) starts at {n0_bef:.2f} and {n1_bef:.2f} before training.',
                 f'在这个虚构例子里，训练前的排序得分（NDCG，满分 1）分别只有 {n0_bef:.2f} 和 {n1_bef:.2f}。'), s1)

    # Step 2: After training (w = -1.41), both reach 1.00
    sc.change(bi(f'After learning weight {sm(f"{w_fit:.2f}")}, both training queries flip into ideal order and hit a top score of {n0_aft:.2f}.',
                 f'学出负权重 {sm(f"{w_fit:.2f}")} 后，两个训练查询都排成了理想顺序，得分双双升到 {n0_aft:.2f}。'), {
        'bb-0': {'stroke': RED}, 'lb-0': {'fill': RED},
        'bb-1': {'stroke': RED}, 'lb-1': {'fill': RED},
        'ba-0': {'o': 1, 'stroke': YELLOW}, 'la-0': {'o': 1, 'fill': YELLOW},
        'ba-1': {'o': 1, 'stroke': YELLOW}, 'la-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Doubling w keeps order fixed while changing pairwise loss
    sc.change(bi(f'Doubling the weight leaves the order and {n0_dbl:.2f} score unchanged, yet stretches score gaps—cutting pair loss to {pure_dbl:.2f} while penalty rises.',
                 f'把权重翻倍不会改变名次，得分仍是 {n0_dbl:.2f}，却拉大了分差：成对损失降到 {pure_dbl:.2f}，含惩罚总损失升高。'), {
        'ba-0': {'stroke': TEAL}, 'la-0': {'fill': TEAL},
        'ba-1': {'stroke': TEAL}, 'la-1': {'fill': TEAL},
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: All-zero grades
    sc.change(bi('If every candidate in a query has zero relevance, there is no ideal top item to divide by, so the rank score is undefined.',
                 '如果一个查询里的候选结果全都得 0 分，理想基准就是 0，没法相除，跨查询平均前必须先约定处理方式。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': PURPLE}, 'r5': {'fill': PURPLE},
        'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Both lists reach 1.00, but pair loss tracks score gaps, not rank order, and promises nothing for new queries.',
                 '在这个小例子里两条列表都拿了满分，但成对损失盯的是分差而非名次，也不保证新查询表现好。'), {
        'r6': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('pairwise-loss-and-weight-descent', scene_pairwise_loss_and_weight_descent),
                 ('ndcg-vs-pairwise-loss', scene_ndcg_vs_pairwise_loss)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
