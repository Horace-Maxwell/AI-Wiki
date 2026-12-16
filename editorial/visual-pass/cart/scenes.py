import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cart')
F = ns['F']
grow = ns['grow']
pruning_path = ns['pruning_path']
select = ns['select']
statistics = ns['statistics']
predict = ns['predict']

# Scene 1 data: workshop cooling times
train = tuple(zip(range(8), (1, 2, 1, 2, 8, 9, 8, 9)))
val = tuple((x, F(3, 2) if x < 4 else F(17, 2)) for x in range(8))
tree = grow(train)
path = pruning_path(tree)
chosen = select(path, val)

path_rows = []
for idx, (alpha, cand) in enumerate(path):
    risk, leaves = statistics(cand)
    path_rows.append((alpha, leaves, risk, chosen['validation_mse'][idx], cand))

# Expect 3 path members: 8 leaves, 2 leaves, 1 leaf
a0, l0, tr0, va0, t0 = path_rows[0]
a1, l1, tr1, va1, t1 = path_rows[1]
a2, l2, tr2, va2, t2 = path_rows[2]
root_thr = tree.threshold
mean_left = predict(t1, 0)
mean_right = predict(t1, 7)
mean_all = predict(t2, 0)

# Scene 2 data: greedy growth vs alternative 3-leaf partition
rows2 = tuple(zip(range(5), (0, 0, 1, 3, 0)))
g_tree = grow(rows2)
g_root = g_tree.threshold
g_path = pruning_path(g_tree)
# Enumerate all 3-leaf prunings of g_tree directly
def all_prunings(node):
    leaf = node._replace(threshold=None, left=None, right=None)
    if node.threshold is None:
        return [leaf]
    res = [leaf]
    for lt in all_prunings(node.left):
        for rt in all_prunings(node.right):
            res.append(node._replace(left=lt, right=rt))
    return res

three_leaf = [t for t in all_prunings(g_tree) if statistics(t)[1] == 3]
best_greedy3 = min(three_leaf, key=lambda t: statistics(t)[0])
greedy3_mse, _ = statistics(best_greedy3)
greedy3_preds = [predict(best_greedy3, x) for x in range(5)]

# Alternative 3-leaf partition: {0,1,2} | {3} | {4}
alt_preds = [F(1, 3), F(1, 3), F(1, 3), F(3), F(0)]
alt_mse = sum((F(y) - p) ** 2 for (_, y), p in zip(rows2, alt_preds)) / len(rows2)

OUT = R / 'public' / 'anim' / 'cart'
dims = {}


def scene_cost_complexity_pruning_path():
    sc = Scene(bi('Pruning a tree as leaf penalty α grows',
                  '随叶子惩罚 α 增大的回归树剪枝路径'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=178, h=148,
              xlim=(-0.5, 7.5), ylim=(0.0, 10.5),
              xticks=[0, 2, 4, 6], yticks=[0, 3, 6, 9],
              xlabel=bi('load x', '负载 x'),
              ylabel=bi('time y', '时间 y'), shown=False)

    # Vertical split at root_thr = 7/2
    sc.line('split', ax.X(float(root_thr)), ax.Y(0.0), ax.X(float(root_thr)), ax.Y(10.2),
            color=GREY, sw=1.4, dash='4 3', o=0)
    sc.text('split-l', ax.X(float(root_thr)), ax.Y(10.2) - 4, f'x={root_thr}',
            size=13, color=GREY, weight=700, o=0)

    # 8-leaf piecewise interpolation (step through all 8 training points)
    step8_pts = []
    for i, (xv, yv) in enumerate(train):
        xl = -0.4 if i == 0 else xv - 0.5
        xr = 7.4 if i == 7 else xv + 0.5
        step8_pts.append((ax.X(xl), ax.Y(yv)))
        step8_pts.append((ax.X(xr), ax.Y(yv)))
    sc.polyline('fit8', step8_pts, color=BLUE, sw=1.8, o=0)

    # 2-leaf step function
    sc.line('fit2-l', ax.X(-0.4), ax.Y(float(mean_left)), ax.X(float(root_thr)), ax.Y(float(mean_left)),
            color=TEAL, sw=2.4, o=0)
    sc.line('fit2-r', ax.X(float(root_thr)), ax.Y(float(mean_right)), ax.X(7.4), ax.Y(float(mean_right)),
            color=TEAL, sw=2.4, o=0)

    # 1-leaf flat mean
    sc.line('fit1', ax.X(-0.4), ax.Y(float(mean_all)), ax.X(7.4), ax.Y(float(mean_all)),
            color=RED, sw=2.0, dash='5 3', o=0)

    # Training points
    for idx, (xv, yv) in enumerate(train):
        sc.circle(f'pt-{idx}', ax.X(xv), ax.Y(yv), r=4.0, fill=BLUE, stroke=WHITE, sw=0.9, o=0)

    # Right summary card
    sc.rect('card', 232, 50, 158, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 70, bi('α | leaves | train/val', 'α | 叶数 | 训练/验证'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, f'{a0} | {l0} | {tr0} / {va0}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 124, f'{a1} | {l1} | {tr1} / {va1}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 150, f'{a2} | {l2} | {tr2} / {va2}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 311, 178, bi(f'chosen: α = {chosen["alpha"]}', f'选中 α = {chosen["alpha"]}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Tied weakest branches cut at once: {l0} → {l1} → {l2} leaves',
               f'并列最弱分支同时剪去：叶数从 {l0} 直接跳到 {l1} 再到 {l2}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full 8-leaf tree (alpha = 0)
    s1 = ax.show(1)
    for idx in range(len(train)):
        s1[f'pt-{idx}'] = {'o': 1}
    s1.update({'fit8': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this hypothetical cooling-time example, penalty α = {a0} keeps all {l0} leaves: training error (MSE) is {tr0}, validation error {va0}.',
                 f'在这个假设的冷却时间例子里，叶子惩罚 α = {a0} 时保留全部 {l0} 个叶子：训练误差（MSE）为 {tr0}，验证误差为 {va0}。'), s1)

    # Step 2: Weakest-link cut at alpha = 1/24 -> 2 leaves
    sc.change(bi(f'Both four-point branches tie in cost per leaf removed at α = {a1}, collapsing together to {l1} leaves with training MSE {tr1}, validation {va1}.',
                 f'两侧四点分支的单叶剪枝代价在 α = {a1} 并列最弱，同时剪去后直接跳至 {l1} 叶，训练误差 {tr1}，验证误差 {va1}。'), {
        'fit8': {'stroke': BLUE, 'o': 0.35}, 'r1': {'fill': BLUE},
        'split': {'o': 1, 'stroke': YELLOW}, 'split-l': {'o': 1, 'fill': YELLOW},
        'fit2-l': {'o': 1, 'stroke': YELLOW}, 'fit2-r': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Final collapse at alpha = 49/4 -> 1 leaf
    sc.change(bi(f'Raising the penalty to α = {a2} collapses the root into one single leaf predicting {mean_all}, so training MSE rises to {tr2} and validation to {va2}.',
                 f'当惩罚升至 α = {a2} 时，根节点也收缩为单个叶子并恒预测 {mean_all}，训练误差升至 {tr2}，验证误差升至 {va2}。'), {
        'split': {'stroke': GREY}, 'split-l': {'fill': GREY},
        'fit2-l': {'stroke': TEAL}, 'fit2-r': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'fit1': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Validation selects 2-leaf member without altering path
    sc.change(bi(f'Validation data picks α = {chosen["alpha"]} ({l1} leaves) from this fixed path without refitting splits; intermediate leaf counts need not appear.',
                 f'验证集直接从这条固定路径中选出 α = {chosen["alpha"]}（{l1} 叶），无需重算分裂点；中间叶数也不必逐一出现。'), {
        'fit1': {'stroke': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_greedy_split_vs_optimal_pruning():
    sc = Scene(bi('Pruning one greedy tree vs another split',
                  '贪心树的最优剪枝与另一三叶树对比'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=180, h=148,
              xlim=(-0.5, 4.5), ylim=(-0.3, 3.5),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2, 3],
              xlabel='x', ylabel='y', shown=False)

    # Greedy root split at x = 3/2
    sc.line('g-split', ax.X(float(g_root)), ax.Y(-0.2), ax.X(float(g_root)), ax.Y(3.35),
            color=RED, sw=1.5, dash='4 3', o=0)
    sc.text('g-split-l', ax.X(float(g_root)), ax.Y(3.38) - 2, f'x={g_root}',
            size=13, color=RED, weight=700, o=0)

    # Greedy 3-leaf step curve
    g_pts = []
    for i, p in enumerate(greedy3_preds):
        xl = -0.35 if i == 0 else i - 0.5
        xr = 4.35 if i == 4 else i + 0.5
        g_pts.append((ax.X(xl), ax.Y(float(p))))
        g_pts.append((ax.X(xr), ax.Y(float(p))))
    sc.polyline('g-fit', g_pts, color=RED, sw=2.2, o=0)

    # Alternative 3-leaf step curve: (0,1,2)->1/3, (3)->3, (4)->0
    a_pts = [
        (ax.X(-0.35), ax.Y(float(alt_preds[0]))),
        (ax.X(2.5), ax.Y(float(alt_preds[2]))),
        (ax.X(2.5), ax.Y(float(alt_preds[3]))),
        (ax.X(3.5) + 3.0, ax.Y(float(alt_preds[3]))),
        (ax.X(3.5) + 3.0, ax.Y(float(alt_preds[4]))),
        (ax.X(4.35), ax.Y(float(alt_preds[4]))),
    ]
    sc.polyline('a-fit', a_pts, color=TEAL, sw=2.3, dash='5 3', o=0)

    # Five data points
    for idx, (xv, yv) in enumerate(rows2):
        sc.circle(f'pt-{idx}', ax.X(xv), ax.Y(yv), r=4.4, fill=BLUE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 236, 50, 154, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 70, bi('Three-leaf MSE', '三叶树均方误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 98, bi(f'greedy root {g_root}', f'贪心首切 {g_root}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 313, 124, bi(f'best pruned: {greedy3_mse}', f'剪枝最佳: {greedy3_mse}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 313, 152, bi(f'other tree: {alt_mse}', f'另一棵树: {alt_mse}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 313, 178, f'({alt_preds[0]}, {alt_preds[3]}, {alt_preds[4]})', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Pruning searches subtrees of one tree, not all trees',
               '剪枝只在已长成的那棵树内部寻优，不遍历所有树'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Five observations
    s1 = ax.show(1)
    for idx in range(len(rows2)):
        s1[f'pt-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Five made-up points across x from zero to four, peaking at y = 3 near x = 3, show what pruning an already-grown tree cannot fix.',
                 '在 x 从零到四的五个虚构观测点（x = 3 处达到峰值 y = 3）上，可以看到仅对已长成的树做剪枝有什么局限。'), s1)

    # Step 2: Greedy first split at 3/2 -> best 3-leaf pruning MSE 2/5
    s2 = {'g-split': {'o': 1, 'stroke': YELLOW}, 'g-split-l': {'o': 1, 'fill': YELLOW},
          'g-fit': {'o': 1, 'stroke': YELLOW},
          'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for idx in range(len(rows2)):
        s2[f'pt-{idx}'] = {'stroke': WHITE}
    sc.change(bi(f'Growing greedily splits first at x = {g_root}; among every three-leaf subtree pruned from this tree, the lowest MSE is {greedy3_mse}.',
                 f'贪心生长第一步先在 x = {g_root} 切分；把这棵树剪成任意三叶子树，能得到的最低训练均方误差是 {greedy3_mse}。'), s2)

    # Step 3: Alternative 3-leaf partition -> MSE 2/15
    sc.change(bi(f'A different three-leaf tree groups the first three points and isolates the last two, predicting ({alt_preds[0]}, {alt_preds[3]}, {alt_preds[4]}) with lower MSE {alt_mse}.',
                 f'另一棵三叶树把前三个点归为一组并分别隔离后两点，预测值为 ({alt_preds[0]}, {alt_preds[3]}, {alt_preds[4]})，误差降至更低的 {alt_mse}。'), {
        'g-split': {'stroke': RED}, 'g-split-l': {'fill': RED}, 'g-fit': {'stroke': RED},
        'r1': {'fill': RED}, 'r2': {'fill': RED},
        'a-fit': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope of optimal pruning
    sc.change(bi('No amount of pruning can turn the greedy tree into that better split: pruning only removes branches from the tree already grown.',
                 '无论怎样剪枝都无法把原贪心树变成那种更优划分：剪枝只能删去已有分支，不能改写早期的分裂位置。'), {
        'a-fit': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('cost-complexity-pruning-path', scene_cost_complexity_pruning_path),
                 ('greedy-split-vs-optimal-pruning', scene_greedy_split_vs_optimal_pruning)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
