import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('decision-trees')
gini = ns['gini']
best_split = ns['best_split']

# Exercise 4 weighted vs unweighted gain
parent_ex4 = [0, 0, 0, 1, 1]
left_ex4 = [0]
right_ex4 = [0, 0, 1, 1]
g_parent = gini(parent_ex4)                                 # 0.48
g_left = gini(left_ex4)                                     # 0.0
g_right = gini(right_ex4)                                   # 0.5
w_child = (len(left_ex4) * g_left + len(right_ex4) * g_right) / len(parent_ex4)  # 0.40
gain_w = g_parent - w_child                                 # 0.08
unw_child = (g_left + g_right) / 2.0                        # 0.25
gain_unw = g_parent - unw_child                             # 0.23

# best_split scan on xs=[0,1,2,3], ys=[0,0,1,1]
xs = [0, 1, 2, 3]
ys = [0, 0, 1, 1]
vals = sorted(set(xs))
g_root = gini(ys)                                           # 0.5
cands = []
for lo, hi in zip(vals, vals[1:]):
    t = lo / 2 + hi / 2
    L = [y for x, y in zip(xs, ys) if x <= t]
    Rg = [y for x, y in zip(xs, ys) if x > t]
    g_gain = g_root - (len(L) * gini(L) + len(Rg) * gini(Rg)) / len(ys)
    cands.append((t, g_gain))

best_t, best_g = best_split(xs, ys)                         # (1.5, 0.5)
none_res = best_split([1, 1, 1], [0, 1, 0])                 # None
zero_t, zero_g = best_split([0, 1, 2], [0, 0, 0])           # (0.5, 0.0)
g_four = gini(['a', 'b', 'c', 'd'])                         # 0.75

OUT = R / 'public' / 'anim' / 'decision-trees'
dims = {}


def scene_gini_impurity_and_weighted_gain():
    sc = Scene(bi('Gini impurity and weighted split gain',
                  'Gini 不纯度与按样本数加权的分裂收益'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=148,
              xlim=(-0.04, 1.04), ylim=(-0.03, 0.58),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[0.0, 0.25, 0.5],
              xlabel='p₁', ylabel='G(p)', shown=False)

    ps = [i / 60.0 for i in range(61)]
    gs = [2.0 * p * (1.0 - p) for p in ps]
    sc.polyline('curve', ax.pts(ps, gs), color=BLUE, sw=2.3, o=0)

    # Pure (0,0), balanced (0.5,0.5), parent (0.4, 0.48), weighted child (0.4, 0.40), unweighted (0.25)
    sc.circle('p-pure', ax.X(0.0), ax.Y(0.0), 4.6, fill=TEAL, o=0)
    sc.circle('p-pure1', ax.X(1.0), ax.Y(0.0), 4.6, fill=TEAL, o=0)
    sc.circle('p-bal', ax.X(0.5), ax.Y(0.5), 4.8, fill=RED, o=0)
    sc.circle('p-par', ax.X(0.4), ax.Y(g_parent), 5.0, fill=PURPLE, o=0)

    # Chord from (0, 0) to (0.5, 0.5) showing weighted average at p=0.4 (y=0.40) and unweighted midpoint at p=0.25 (y=0.25)
    sc.line('chord', ax.X(0.0), ax.Y(0.0), ax.X(0.5), ax.Y(0.5),
            color=GREY, sw=1.4, dash='4 3', o=0)
    sc.circle('p-w', ax.X(0.4), ax.Y(w_child), 5.0, fill=TEAL, o=0)
    sc.circle('p-u', ax.X(0.25), ax.Y(unw_child), 4.8, fill=RED, o=0)
    sc.line('gap-w', ax.X(0.4), ax.Y(g_parent), ax.X(0.4), ax.Y(w_child),
            color=YELLOW, sw=2.2, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, '[0,0,0,1,1]', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'parent G: {g_parent:.2f}', f'父节点 G: {g_parent:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'weighted: {w_child:.2f}', f'加权子 G: {w_child:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'true gain: {gain_w:.2f}', f'真实收益: {gain_w:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 176, bi(f'unweighted: {gain_unw:.2f} ×', f'简单平均: {gain_unw:.2f} ×'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Weight child impurity by size; greedy ≠ global',
               '子节点不纯度须按样本数加权；贪心不保证全局最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Gini curve with pure (0) and balanced (0.5)
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1, 'stroke': YELLOW},
        'p-pure': {'o': 1, 'fill': YELLOW}, 'p-pure1': {'o': 1, 'fill': YELLOW}, 'p-bal': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi('Gini G measures class mixing; p is the share of one class. G is 0 for a pure node and peaks at 0.5 for an even mix.',
                 'Gini 不纯度 G 衡量类别混杂程度，p 是某一类的占比：纯节点 G 为 0，两类各占一半时 G 最大，为 0.5。'), s1)

    # Step 2: Parent [0,0,0,1,1] (G = 0.48) split into [0] (G = 0) and [0,0,1,1] (G = 0.5) -> weighted child 0.40, gain 0.08
    sc.change(bi(f'Splitting made-up [0,0,0,1,1] (G = {g_parent:.2f}) into one pure item and four remaining gives weighted child G = {w_child:.2f} and gain {gain_w:.2f}.',
                 f'把虚构 [0,0,0,1,1]（G = {g_parent:.2f}）拆成一个纯样本和其余四个样本，加权子 G 为 {w_child:.2f}，真实收益 {gain_w:.2f}。'), {
        'curve': {'stroke': BLUE},
        'p-pure': {'fill': TEAL}, 'p-pure1': {'fill': TEAL}, 'p-bal': {'fill': RED},
        'chord': {'o': 1},
        'p-par': {'o': 1, 'fill': YELLOW}, 'p-w': {'o': 1, 'fill': YELLOW}, 'gap-w': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unweighted average 0.25 -> misleading gain 0.23
    sc.change(bi(f'Unweighted averaging gives child impurity {unw_child:.2f} and a misleading gain of {gain_unw:.2f} by giving the single-item leaf half the weight.',
                 f'若不按样本数加权而直接平均，子节点不纯度变成 {unw_child:.2f}，误导收益达 {gain_unw:.2f}，高估了只有一个样本的那一份。'), {
        'p-par': {'fill': PURPLE}, 'p-w': {'fill': TEAL}, 'gap-w': {'o': 0.55},
        'r1': {'fill': PURPLE}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'p-u': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Weighting each child by sample share is essential; picking the best immediate split is greedy search and may miss the globally best tree.',
                 '按样本占比给子节点加权必不可少；每步只选眼前最大收益属于贪心搜索，未必得到全局最优树。'), {
        'p-u': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_threshold_scan_decision_stump():
    sc = Scene(bi('Scanning thresholds for a one-step split',
                  '单层决策树如何扫描候选分裂阈值'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=148,
              xlim=(-0.55, 2.55), ylim=(0.0, 0.58),
              xticks=[], yticks=[0.0, 0.25, 0.5],
              xlabel=bi('threshold t', '候选阈值 t'),
              ylabel=bi('Gini gain', 'Gini 收益'), shown=False)

    bw = 34
    y0 = ax.Y(0.0)
    cols = [BLUE, TEAL, BLUE]
    for i, ((t, g), col) in enumerate(zip(cands, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, f't = {t:g}', size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(g)
        bh = max(2.5, y0 - yt)
        sc.rect(f'b-{i}', cx - bw / 2, y0 - bh, bw, bh,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'l-{i}', cx, y0 - bh - 7, f'{g:.3f}',
                size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('Scan results', '阈值扫描结果'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'best: {best_t:g} ({best_g:g})', f'最佳: {best_t:g} ({best_g:g})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, bi('same x: no split', '特征全同: 无法分'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'pure y: gain {zero_g:g}', f'标签已纯: 收益 {zero_g:g}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 320, 176, bi(f'4 classes: {g_four:.2f}', f'四类均分: {g_four:.2f}'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Ties keep the first split; zero gain stops tree',
               '收益并列取首个阈值；零收益仅供检查不继续长树'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Candidate midpoints 0.5 and 2.5 -> gain 0.167
    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'On made-up features [0,1,2,3] with two of each class in order, thresholds {cands[0][0]:g} and {cands[2][0]:g} leave a mixed group and gain {cands[0][1]:.3f}.',
                 f'对按序两类各半的虚构特征 [0,1,2,3]，候选阈值 {cands[0][0]:g} 与 {cands[2][0]:g} 都会留出混合子节点，收益仅 {cands[0][1]:.3f}。'), s1)

    # Step 2: Best midpoint t = 1.5 -> gain 0.500
    sc.change(bi(f'Midpoint t = {best_t:g} separates [0,0] from [1,1] into two pure leaves, achieving the highest Gini gain of {best_g:.3f}.',
                 f'中间阈值 t = {best_t:g} 恰好把 [0,0] 与 [1,1] 分进两个纯叶节点，取得最高 Gini 收益 {best_g:.3f}。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE},
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Identical features -> None
    sc.change(bi('When every example has the exact same feature value ([1,1,1]), no threshold can divide them, so the scan reports no split.',
                 '当所有样本的特征值完全相同（如 [1,1,1]）时，没有任何阈值能切分数据，扫描结果为空。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Pure labels -> (0.5, 0.0)
    sc.change(bi(f'When all labels are already identical ([0,0,0]), scanning returns threshold {zero_t:g} with gain {zero_g:g} for inspection rather than growing further.',
                 f'当所有标签本就相同（[0,0,0]）时，扫描返回阈值 {zero_t:g} 与零收益 {zero_g:g} 仅供检查，不应继续向下长树。'), {
        'r2': {'fill': RED},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: 4-class Gini = 0.75
    sc.change(bi(f'With four equally common classes, Gini impurity reaches {g_four:.2f}—higher than the {g_root:.1f} ceiling of a two-class node.',
                 f'当四个类别均匀出现时，Gini 不纯度达到 {g_four:.2f}，高于二分类节点的上限 {g_root:.1f}。'), {
        'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway — highlight the two equal 0.167 bars
    sc.change(bi('Tied gains keep the first threshold scanned, and deep trees must limit depth or minimum gain so they do not memorize noisy single items.',
                 '收益并列时保留首个候选阈值；实际建树还需限制深度或最小收益，以免死记单个噪声样本。'), {
        'r4': {'fill': BLUE},
        'b-0': {'stroke': YELLOW}, 'l-0': {'fill': YELLOW},
        'b-2': {'stroke': YELLOW}, 'l-2': {'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('gini-impurity-and-weighted-gain', scene_gini_impurity_and_weighted_gain),
                 ('threshold-scan-decision-stump', scene_threshold_scan_decision_stump)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
