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
    sc = Scene(bi('Binary Gini impurity & sample weighting',
                  '二分类 Gini 不纯度与按样本数加权收益'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, '[0,0,0,1,1]', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'parent G: {g_parent:.2f}', f'父节点 G: {g_parent:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'weighted: {w_child:.2f}', f'加权子: {w_child:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'gain: {gain_w:.2f}', f'正确收益: {gain_w:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'unw: {gain_unw:.2f} (×)', f'未加权: {gain_unw:.2f} (×)'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Weight children by N_L/N, N_R/N; greedy ≠ global',
               '子节点须按样本比例加权；贪心最优不保证全局最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Gini curve with pure (0) and balanced (0.5)
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1, 'stroke': YELLOW},
        'p-pure': {'o': 1, 'fill': YELLOW}, 'p-pure1': {'o': 1, 'fill': YELLOW}, 'p-bal': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi('Binary Gini impurity G(p) = 2p(1 − p) is 0 for a pure node (p = 0 or 1) and peaks at 0.5 for a balanced 50/50 split.',
                 '二分类 Gini 不纯度 G(p) = 2p(1 − p) 在纯节点（p = 0 或 1）为 0，在 50/50 均衡节点达到最大值 0.5。'), s1)

    # Step 2: Parent [0,0,0,1,1] (G = 0.48) split into [0] (G = 0) and [0,0,1,1] (G = 0.5) -> weighted child 0.40, gain 0.08
    sc.change(bi(f'Splitting [0,0,0,1,1] (G = {g_parent:.2f}) into [0] (G = {g_left:.0f}) and [0,0,1,1] (G = {g_right:.1f}) gives weighted child impurity {w_child:.2f} and gain {gain_w:.2f}.',
                 f'将 [0,0,0,1,1]（G = {g_parent:.2f}）分为 [0]（G = {g_left:.0f}）与 [0,0,1,1]（G = {g_right:.1f}），加权子节点不纯度为 {w_child:.2f}，收益 {gain_w:.2f}。'), {
        'curve': {'stroke': BLUE},
        'p-pure': {'fill': TEAL}, 'p-pure1': {'fill': TEAL}, 'p-bal': {'fill': RED},
        'chord': {'o': 1},
        'p-par': {'o': 1, 'fill': YELLOW}, 'p-w': {'o': 1, 'fill': YELLOW}, 'gap-w': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unweighted average 0.25 -> misleading gain 0.23
    sc.change(bi(f'Averaging child impurities without sample weights gives {unw_child:.2f} and a misleading gain of {gain_unw:.2f}, overemphasizing the tiny 1-sample child.',
                 f'若不按样本数加权直接平均，子节点不纯度为 {unw_child:.2f}，误导性地给出 {gain_unw:.2f} 收益，高估了仅含 1 个样本的子节点。'), {
        'p-par': {'fill': PURPLE}, 'p-w': {'fill': TEAL}, 'gap-w': {'o': 0.55},
        'r1': {'fill': PURPLE}, 'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'p-u': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Weighting by N_L/N and N_R/N is essential; choosing the best immediate gain is greedy search and need not yield the globally best tree at a given complexity.',
                 '按 N_L/N 与 N_R/N 加权必不可少；每步选当前最大收益是贪心搜索，不保证整棵树在给定复杂度下全局最优。'), {
        'p-u': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_threshold_scan_decision_stump():
    sc = Scene(bi('Decision-stump threshold scan & edge cases',
                  '一维决策桩的候选阈值扫描与边界情形'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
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
        sc.text(f'xtl-{i}', cx, y0 + 18, f't={t:g}', size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(g)
        bh = max(2.5, y0 - yt)
        sc.rect(f'b-{i}', cx - bw / 2, y0 - bh, bw, bh,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'l-{i}', cx, y0 - bh - 7, f'{g:.3f}',
                size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'best_split()', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'best: ({best_t:g}, {best_g:g})', f'最佳: ({best_t:g}, {best_g:g})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'same x: {none_res}', f'同特征: {none_res}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 322, 150, bi(f'pure y: ({zero_t:g}, {zero_g:g})', f'纯标签: ({zero_t:g}, {zero_g:g})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'4-cls G: {g_four:.2f}', f'4类 Gini: {g_four:.2f}'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Stump shows split gain; zero gain ≠ grow tree',
               '单层决策桩演示分裂准则；零收益分裂仅作检查不自动长树'),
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
    sc.change(bi(f'For xs = [0,1,2,3], ys = [0,0,1,1] (root G = {g_root:.1f}), midpoints t = {cands[0][0]:g} and {cands[2][0]:g} leave one mixed child and yield gain {cands[0][1]:.3f}.',
                 f'xs=[0,1,2,3]、ys=[0,0,1,1]（根 G={g_root:.1f}）：中点 {cands[0][0]:g} 与 {cands[2][0]:g} 留出一个混合子节点，收益 {cands[0][1]:.3f}。'), s1)

    # Step 2: Best midpoint t = 1.5 -> gain 0.500
    sc.change(bi(f'Midpoint t = {best_t:g} splits [0,0] from [1,1] cleanly into pure children, achieving maximum Gini gain {best_g:.3f}.',
                 f'中点 t = {best_t:g} 恰好将 [0,0] 与 [1,1] 分为两个纯子节点，达到最大 Gini 收益 {best_g:.3f}。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE},
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Identical features -> None
    sc.change(bi(f'When all features are identical ([1,1,1]), no threshold can partition the data and best_split returns {none_res}.',
                 f'当特征值全相等（[1,1,1]）时，没有阈值能划分数据，best_split 返回 {none_res}。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Pure labels -> (0.5, 0.0)
    sc.change(bi(f'When labels are already pure ([0,0,0]), best_split returns ({zero_t:g}, {zero_g:g}) for inspection rather than growing a tree.',
                 f'当标签已全纯（[0,0,0]）时，best_split 返回 ({zero_t:g}, {zero_g:g}) 供检查，而不继续长树。'), {
        'r2': {'fill': RED},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: 4-class Gini = 0.75
    sc.change(bi(f'With four equally frequent classes, Gini impurity reaches 1 − 4×(1/4)² = {g_four:.2f}, exceeding the binary cap of 0.5.',
                 f'四个等频类别的 Gini 不纯度达到 1 − 4×(1/4)² = {g_four:.2f}，高于二分类上限 0.5。'), {
        'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway — highlight the two equal 0.167 bars
    sc.change(bi('Equal gains keep the first threshold, and a zero-gain split is returned for inspection rather than automatically used to grow a tree.',
                 '收益相同时保留第一个阈值；零收益分裂仅返回供检查，不表示应当继续向下长树。'), {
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
