import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lightgbm')
fit = ns['fit']
goss_moments = ns['goss_moments']

# Scene 1 data: 8-setting sensor example
xs = list(range(8))
ys = [0, 1, 0, 1, 5, 5, 9, 9]
cuts = [F(2 * i + 1, 2) for i in range(7)]
m_leaf = fit(xs, ys, cuts, max_leaves=3, policy='leaf')
m_breadth = fit(xs, ys, cuts, max_leaves=3, policy='breadth')

root_cut = float(cuts[m_leaf['events'][0][2]])       # 3.5
leaf_cut = float(cuts[m_leaf['events'][1][2]])       # 5.5
leaf_gain = m_leaf['events'][1][3]                   # 16
breadth_cut = float(cuts[m_breadth['events'][1][2]]) # 0.5
breadth_gain = m_breadth['events'][1][3]             # 1/3

# Scene 2 data: GOSS audit on [6, 2, -1, 1], keep=1, take=1
grads = [6, 2, -1, 1]
mom = goss_moments(grads, 1, 1)
true_sum = sum(grads)                                # 8
true_sq = true_sum * true_sum                        # 64
w_goss = mom['weight']                               # 3
low_grads = [grads[i] for i in range(len(grads)) if i not in mom['high']]
ests = [grads[mom['high'][0]] + w_goss * g for g in low_grads]  # [12, 3, 9]
var_goss = mom['mean_squared_sum'] - mom['mean_sum'] ** 2       # 14

OUT = R / 'public' / 'anim' / 'lightgbm'
dims = {}


def scene_leaf_wise_vs_breadth_first():
    sc = Scene(bi('Leaf-wise vs breadth-first (3-leaf budget)',
                  '三叶预算下的按叶生长与广度优先对照'), h=308)

    ax = Axes(sc, 'ax', x=44, y=52, w=184, h=136,
              xlim=(-0.6, 7.6), ylim=(-0.8, 10.4),
              xticks=[0, 2, 4, 6], yticks=[0, 5, 10],
              xlabel=bi('setting x', '传感器档位 x'),
              ylabel=bi('target y', '目标 y'), shown=False)

    # Root split x = 3.5
    sc.line('cut-r', ax.X(root_cut), ax.Y(-0.5), ax.X(root_cut), ax.Y(10.0),
            color=WHITE, sw=1.8, dash='4 3', o=0)
    sc.text('cut-rl', ax.X(root_cut), ax.Y(10.0) - 6, f'{root_cut:g}',
            size=13, color=WHITE, weight=700, o=0)

    # Left candidate cut x = 0.5 (breadth-first)
    sc.line('cut-b', ax.X(breadth_cut), ax.Y(-0.5), ax.X(breadth_cut), ax.Y(5.6),
            color=RED, sw=1.8, dash='4 3', o=0)
    sc.text('cut-bl', ax.X(breadth_cut) + 6, ax.Y(5.6) + 2, f'Δ={breadth_gain}',
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Right candidate cut x = 5.5 (leaf-wise)
    sc.line('cut-l', ax.X(leaf_cut), ax.Y(2.2), ax.X(leaf_cut), ax.Y(10.0),
            color=TEAL, sw=1.8, dash='4 3', o=0)
    sc.text('cut-ll', ax.X(leaf_cut) + 5, ax.Y(3.4), f'Δ={leaf_gain}',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Data points
    for i, (xv, yv) in enumerate(zip(xs, ys)):
        col = BLUE if xv < root_cut else TEAL
        sc.circle(f'pt-{i}', ax.X(xv), ax.Y(yv), r=4.0, fill=col, stroke=col, o=0)

    # Right comparison card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('3-leaf budget', '三叶预算结果'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 95, bi('Leaf-wise (right):', '按叶优先（右侧）：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 115, bi(f'SSE = {m_leaf["sse"]} ({m_leaf["histogram_row_updates"]} upd)', f'SSE={m_leaf["sse"]}，更新 {m_leaf["histogram_row_updates"]}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 145, bi('Breadth (left):', '广度对照（左侧）：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 165, bi(f'SSE = {m_breadth["sse"]} ({m_breadth["histogram_row_updates"]} upd)', f'SSE={m_breadth["sse"]}，更新 {m_breadth["histogram_row_updates"]}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 189, bi('Same bins & cap', '相同分箱与叶数上限'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('No global-optimum guarantee; low SSE ≠ fewer updates',
               '贪心最佳优先不保证全局最优；低 SSE 不等于更新更少'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Root split at 3.5
    s1 = ax.show(1)
    for i in range(len(xs)):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({'cut-r': {'o': 1, 'stroke': YELLOW}, 'cut-rl': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Both schedules split the root at x = {root_cut:g}, separating low targets (0, 1, 0, 1) from high targets (5, 5, 9, 9).',
                 f'两种生长顺序都先在 x = {root_cut:g} 分裂根节点，把低目标 (0, 1, 0, 1) 与高目标 (5, 5, 9, 9) 分开。'), s1)

    # Step 2: Compare available child gains
    sc.change(bi(f'With one split left, the left child offers gain {breadth_gain} (at {breadth_cut:g}) while the right child offers gain {leaf_gain} (at {leaf_cut:g}).',
                 f'预算只剩一次分裂：左子节点最佳改善仅 {breadth_gain}（切点 {breadth_cut:g}），右子节点改善达 {leaf_gain}（切点 {leaf_cut:g}）。'), {
        'cut-r': {'stroke': WHITE}, 'cut-rl': {'fill': WHITE},
        'cut-b': {'o': 1, 'stroke': YELLOW}, 'cut-bl': {'o': 1, 'fill': YELLOW},
        'cut-l': {'o': 1, 'stroke': YELLOW}, 'cut-ll': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Compare final SSE and histogram row updates
    sc.change(bi(f'Leaf-wise splits the right child (SSE {m_leaf["sse"]}, {m_leaf["histogram_row_updates"]} histogram updates); breadth-first splits the left child (SSE {m_breadth["sse"]}, {m_breadth["histogram_row_updates"]} updates).',
                 f'按叶优先分裂右侧（SSE {m_leaf["sse"]}，{m_leaf["histogram_row_updates"]} 次直方图更新）；广度对照分裂左侧（SSE {m_breadth["sse"]}，{m_breadth["histogram_row_updates"]} 次更新）。'), {
        'cut-b': {'stroke': RED}, 'cut-bl': {'fill': RED},
        'cut-l': {'stroke': TEAL}, 'cut-ll': {'fill': TEAL},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Greedy leaf-wise growth does not prove global optimality for a fixed leaf cap, and lower SSE does not mean fewer updates under every counter.',
                 '贪心按叶生长不证明固定叶数下全局最优，更低 SSE 也不意味着每种工作计数都更小。'), {
        'r2': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_goss_weighting_and_variance():
    sc = Scene(bi('GOSS audit: unbiased sum, higher E[est²]',
                  'GOSS 审计：梯度和无偏，平方均值增大'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=180, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 14.0),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel='', ylabel=bi('weighted est', '加权估计值'), shown=False)
    sc.text('xl-t', 134, ax.Y(0) + 36, bi('sampled low gradient', '抽中的低梯度样本'), size=13, color=GREY, o=0)

    # True sum dashed line at y = 8
    y_true = ax.Y(true_sum)
    sc.line('true-l', ax.X(-0.5), y_true, ax.X(2.5), y_true, color=TEAL, sw=1.6, dash='4 3', o=0)
    sc.text('true-t', ax.X(1.0), y_true - 7, f'G={true_sum}', size=13, color=TEAL, weight=700, o=0)

    # 3 outcome bars
    for i, (g_low, est) in enumerate(zip(low_grads, ests)):
        cx = ax.X(i)
        lbl = f'−{abs(g_low)}' if g_low < 0 else f'{g_low}'
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, f'g={lbl}', size=13, color=GREY, o=0)
        ye = ax.Y(float(est))
        sc.rect(f'b-{i}', cx - 16, ye, 32, ax.Y(0) - ye,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.3, rx=2, o=0)
        sc.text(f'l-{i}', cx, ye - 6, f'{est}', size=13, color=BLUE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 234, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi(f'Keep 6; weight = {w_goss}', f'保留 6；乘数 = {w_goss}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 96, f'E[est] = {mom["mean_sum"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 310, 120, f'G² = {true_sq}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 310, 146, f'E[est²] = {mom["mean_squared_sum"]}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 310, 170, f'Var(est) = {var_goss}', size=13, color=RED, weight=700, o=0)
    sc.text('r5', 310, 191, bi('E[est²] = G² + Var', 'E[est²] = G² + Var'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Unbiased gradient sum ≠ unbiased squared gain or max',
               '梯度和无偏 ≠ 平方增益或最大值选择也无偏'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: High gradient kept, low pool sampled with multiplier 3
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'l-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'For gradients (6, 2, −1, 1), GOSS keeps 6 and samples 1 of the 3 low gradients with multiplier R/r = {w_goss}, giving weighted sums 12, 3, and 9.',
                 f'对梯度 (6, 2, −1, 1)，GOSS 保留 6 并以乘数 R/r = {w_goss} 从另 3 条低梯度中抽 1 条，得到加权和 12、3、9。'), s1)

    # Step 2: Mean equals true sum 8
    s2 = {'ch': {'fill': GREY}, 'true-l': {'o': 1, 'stroke': YELLOW}, 'true-t': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'b-{i}'] = {'stroke': BLUE}
        s2[f'l-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Over all 3 equally likely subsets, the average weighted estimate is (12 + 3 + 9)/3 = {mom["mean_sum"]}, matching the true sum G = {true_sum}.',
                 f'在全部 3 个等概率抽样结果上，加权估计的均值 (12 + 3 + 9)/3 = {mom["mean_sum"]}，等于真实梯度和 G = {true_sum}。'), s2)

    # Step 3: Squaring adds variance 14
    sc.change(bi(f'Squaring the estimate adds its variance {var_goss}: mean square is {mom["mean_squared_sum"]} instead of G² = {true_sq}.',
                 f'把估计值平方会额外带入方差 {var_goss}：平方均值为 {mom["mean_squared_sum"]}，而不是 G² = {true_sq}。'), {
        'true-l': {'stroke': TEAL}, 'true-t': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('An unbiased gradient sum does not make nonlinear gain scores, estimated denominators, or choosing the largest estimated gain unbiased.',
                 '梯度和无偏并不意味着非线性增益公式、估计分母或从估计增益中选最大者也无偏。'), {
        'r2': {'fill': WHITE}, 'r3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('leaf-wise-vs-breadth-first', scene_leaf_wise_vs_breadth_first),
                 ('goss-weighting-and-variance', scene_goss_weighting_and_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
