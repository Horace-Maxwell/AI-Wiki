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
    sc = Scene(bi('CART cost-complexity pruning path',
                  'CART 代价复杂度剪枝路径'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=148,
              xlim=(-0.5, 7.5), ylim=(0.0, 10.5),
              xticks=[0, 2, 4, 6], yticks=[0, 3, 6, 9],
              xlabel=bi('load x', '负载 x'),
              ylabel=bi('time y', '冷却时间 y'), shown=False)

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
    sc.rect('card', 242, 50, 144, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 70, bi('α | L | tr / val', 'α | 叶 | 训 / 验'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 98, f'{a0} | {l0} | {tr0} / {va0}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 124, f'{a1} | {l1} | {tr1} / {va1}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 314, 150, f'{a2} | {l2} | {tr2} / {va2}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 314, 178, bi(f'val picks {chosen["alpha"]}', f'验证选 α={chosen["alpha"]}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Tied weak links cut together: {l0} → {l1} → {l2} leaves',
               f'并列最弱分支同时剪去：{l0} → {l1} → {l2} 叶'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full 8-leaf tree (alpha = 0)
    s1 = ax.show(1)
    for idx in range(len(train)):
        s1[f'pt-{idx}'] = {'o': 1}
    s1.update({'fit8': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At α = {a0}, the grown tree has {l0} leaves and training MSE {tr0}, memorizing every reading; validation MSE is {va0}.',
                 f'α = {a0} 时完整树有 {l0} 个叶子，训练 MSE 为 {tr0}，记住了每次读数；验证 MSE 为 {va0}。'), s1)

    # Step 2: Weakest-link cut at alpha = 1/24 -> 2 leaves
    sc.change(bi(f'Both 4-point branches tie at g = (1/8)/3 = {a1}: cutting all ties jumps directly to {l1} leaves ({mean_left}, {mean_right}) with train {tr1}, val {va1}.',
                 f'两条 4 点分支在 g = (1/8)/3 = {a1} 并列：同时剪去直接跳至 {l1} 叶（{mean_left} 与 {mean_right}），训练 {tr1}、验证 {va1}。'), {
        'fit8': {'stroke': BLUE, 'o': 0.35}, 'r1': {'fill': BLUE},
        'split': {'o': 1, 'stroke': YELLOW}, 'split-l': {'o': 1, 'fill': YELLOW},
        'fit2-l': {'o': 1, 'stroke': YELLOW}, 'fit2-r': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Final collapse at alpha = 49/4 -> 1 leaf
    sc.change(bi(f'Collapsing the root at α = {a2} leaves {l2} leaf predicting {mean_all}, with training MSE {tr2} and validation MSE {va2}.',
                 f'在 α = {a2} 收缩根节点只剩 {l2} 叶，预测恒为 {mean_all}，训练 MSE {tr2}，验证 MSE {va2}。'), {
        'split': {'stroke': GREY}, 'split-l': {'fill': GREY},
        'fit2-l': {'stroke': TEAL}, 'fit2-r': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'fit1': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Validation selects 2-leaf member without altering path
    sc.change(bi(f'Validation selects α = {chosen["alpha"]} ({l1} leaves) without recomputing thresholds or training breakpoints; no intermediate leaf counts are required.',
                 f'验证集选出 α = {chosen["alpha"]}（{l1} 叶），不重算阈值或训练断点；路径不必包含每个中间叶数。'), {
        'fit1': {'stroke': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_greedy_split_vs_optimal_pruning():
    sc = Scene(bi('Greedy 3-leaf pruning vs alternative partition',
                  '贪心树三叶剪枝对照另一三叶划分'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=148,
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
    sc.rect('card', 242, 50, 144, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 70, bi('3-leaf MSE', '三叶训练 MSE'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 98, bi(f'greedy split {g_root}', f'贪心根 {g_root}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 314, 124, bi(f'pruned: {greedy3_mse}', f'剪枝最优: {greedy3_mse}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 314, 152, bi(f'alt: {alt_mse}', f'另一划分: {alt_mse}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 314, 178, f'({alt_preds[0]}, {alt_preds[3]}, {alt_preds[4]})', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Optimal pruning covers one tree, not all binary trees',
               '最优剪枝只覆盖给定树的子族，不覆盖全部二元树'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Five observations
    s1 = ax.show(1)
    for idx in range(len(rows2)):
        s1[f'pt-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Five points with x = 0..4 and targets (0, 0, 1, 3, 0) test what cost-complexity pruning can and cannot reach.',
                 '输入 x = 0..4、目标 (0, 0, 1, 3, 0) 这五个点用来检验代价复杂度剪枝的能力边界。'), s1)

    # Step 2: Greedy first split at 3/2 -> best 3-leaf pruning MSE 2/5
    s2 = {'g-split': {'o': 1, 'stroke': YELLOW}, 'g-split-l': {'o': 1, 'fill': YELLOW},
          'g-fit': {'o': 1, 'stroke': YELLOW},
          'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for idx in range(len(rows2)):
        s2[f'pt-{idx}'] = {'stroke': WHITE}
    sc.change(bi(f'Greedy growth splits first at x = {g_root}; among all 3-leaf prunings of that tree, the best training MSE is {greedy3_mse}.',
                 f'贪心生长先在 x = {g_root} 分裂；该树所有三叶剪枝中，最佳训练 MSE 为 {greedy3_mse}。'), s2)

    # Step 3: Alternative 3-leaf partition -> MSE 2/15
    sc.change(bi(f'Grouping (0, 1, 2) together and isolating 3 and 4 gives predictions ({alt_preds[0]}, {alt_preds[3]}, {alt_preds[4]}) and MSE {alt_mse} < {greedy3_mse}.',
                 f'若把 (0, 1, 2) 归为一组并分别隔离 3 与 4，预测为 ({alt_preds[0]}, {alt_preds[3]}, {alt_preds[4]})，MSE 降至 {alt_mse} < {greedy3_mse}。'), {
        'g-split': {'stroke': RED}, 'g-split-l': {'fill': RED}, 'g-fit': {'stroke': RED},
        'r1': {'fill': RED}, 'r2': {'fill': RED},
        'a-fit': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope of optimal pruning
    sc.change(bi('No pruning of the greedy tree can recover that partition: pruning optimizes over subtrees of the grown tree, not global tree growth.',
                 '无论怎样剪原来的贪心树都无法得到这一划分：剪枝最优性只针对给定树族，不保证全局最优生长。'), {
        'a-fit': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('cost-complexity-pruning-path', scene_cost_complexity_pruning_path),
                 ('greedy-split-vs-optimal-pruning', scene_greedy_split_vs_optimal_pruning)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
