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
    sc = Scene(bi('Spend the next split where it helps most',
                  '把下一次切分用在改善最大的地方'), h=308)

    ax = Axes(sc, 'ax', x=40, y=52, w=180, h=136,
              xlim=(-0.6, 7.6), ylim=(-0.8, 10.4),
              xticks=[0, 2, 4, 6], yticks=[0, 5, 10],
              xlabel=bi('setting x', '传感器档位 x'),
              ylabel=bi('target y', '目标值 y'), shown=False)

    # Root split x = 3.5
    sc.line('cut-r', ax.X(root_cut), ax.Y(-0.5), ax.X(root_cut), ax.Y(10.0),
            color=WHITE, sw=1.8, dash='4 3', o=0)
    sc.text('cut-rl', ax.X(root_cut), ax.Y(10.0) - 6, f'{root_cut:g}',
            size=13, color=WHITE, weight=700, o=0)

    # Left candidate cut x = 0.5 (breadth-first)
    sc.line('cut-b', ax.X(breadth_cut), ax.Y(-0.5), ax.X(breadth_cut), ax.Y(5.6),
            color=RED, sw=1.8, dash='4 3', o=0)
    sc.text('cut-bl', ax.X(breadth_cut) + 5, ax.Y(5.6) + 2, bi(f'gain {breadth_gain}', f'收益 {breadth_gain}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Right candidate cut x = 5.5 (leaf-wise)
    sc.line('cut-l', ax.X(leaf_cut), ax.Y(2.2), ax.X(leaf_cut), ax.Y(10.0),
            color=TEAL, sw=1.8, dash='4 3', o=0)
    sc.text('cut-ll', ax.X(leaf_cut) + 4, ax.Y(3.4), bi(f'gain {leaf_gain}', f'收益 {leaf_gain}'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Data points
    for i, (xv, yv) in enumerate(zip(xs, ys)):
        col = BLUE if xv < root_cut else TEAL
        sc.circle(f'pt-{i}', ax.X(xv), ax.Y(yv), r=4.0, fill=col, stroke=col, o=0)

    # Right comparison card
    sc.rect('card', 234, 48, 154, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('3-leaf cap (2 cuts)', '最多 3 片叶子'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 95, bi('Biggest gain first:', '按最大收益切（右）：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 311, 115, bi(f'err {m_leaf["sse"]} ({m_leaf["histogram_row_updates"]} updates)', f'误差 {m_leaf["sse"]}（累加 {m_leaf["histogram_row_updates"]}）'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 311, 145, bi('Shallowest first:', '按最浅层切（左）：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 311, 165, bi(f'err {m_breadth["sse"]} ({m_breadth["histogram_row_updates"]} updates)', f'误差 {m_breadth["sse"]}（累加 {m_breadth["histogram_row_updates"]}）'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 311, 189, bi('same bins & cap', '分箱与叶数上限相同'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Greedy choice wins here, not always globally',
               '贪心切分在此例胜出，但不保证永远全局最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Root split at 3.5
    s1 = ax.show(1)
    for i in range(len(xs)):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({'cut-r': {'o': 1, 'stroke': YELLOW}, 'cut-rl': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up eight-setting sensor example, both trees first cut at {root_cut:g} to separate low readings from high ones.',
                 f'在这个八档传感器的虚构例子里，两种建树方式都先在 {root_cut:g} 处切一刀，把低读数和高读数分开。'), s1)

    # Step 2: Compare available child gains
    sc.change(bi(f'With one cut left, cutting the left side at {breadth_cut:g} cuts error by {breadth_gain}, while cutting the right at {leaf_cut:g} cuts error by {leaf_gain}.',
                 f'只剩一次切分机会：切左边（{breadth_cut:g}）只能减少误差 {breadth_gain}，切右边（{leaf_cut:g}）却能减少误差 {leaf_gain}。'), {
        'cut-r': {'stroke': WHITE}, 'cut-rl': {'fill': WHITE},
        'cut-b': {'o': 1, 'stroke': YELLOW}, 'cut-bl': {'o': 1, 'fill': YELLOW},
        'cut-l': {'o': 1, 'stroke': YELLOW}, 'cut-ll': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Compare final SSE and histogram row updates
    sc.change(bi(f'Best-leaf growth cuts the right side (error {m_leaf["sse"]}, {m_leaf["histogram_row_updates"]} tally updates); shallowest-first cuts the left (error {m_breadth["sse"]}, {m_breadth["histogram_row_updates"]} updates).',
                 f'按最大收益切右边，剩余平方误差为 {m_leaf["sse"]}（累加 {m_leaf["histogram_row_updates"]} 次）；按浅层顺序切左边，误差为 {m_breadth["sse"]}（累加 {m_breadth["histogram_row_updates"]} 次）。'), {
        'cut-b': {'stroke': RED}, 'cut-bl': {'fill': RED},
        'cut-l': {'stroke': TEAL}, 'cut-ll': {'fill': TEAL},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, picking the biggest immediate gain wins—yet greedy steps are not guaranteed best overall, nor fewer tally updates.',
                 '在这个小例子里先挑眼前最大收益效果更好，但贪心选择不保证全局最优，也不代表累加次数更少。'), {
        'r2': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_goss_weighting_and_variance():
    sc = Scene(bi('Weighted sampling: right mean, bigger square',
                  '加权抽样：和的平均准，平方的平均偏大'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=178, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 14.0),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel='', ylabel=bi('estimated sum', '估计总和'), shown=False)
    sc.text('xl-t', 133, ax.Y(0) + 36, bi('drawn small value', '抽中的小梯度'), size=13, color=GREY, o=0)

    # True sum dashed line at y = 8
    y_true = ax.Y(true_sum)
    sc.line('true-l', ax.X(-0.5), y_true, ax.X(2.5), y_true, color=TEAL, sw=1.6, dash='4 3', o=0)
    sc.text('true-t', ax.X(1.0), y_true - 7, bi(f'true sum = {true_sum}', f'真实总和 = {true_sum}'), size=13, color=TEAL, weight=700, o=0)

    # 3 outcome bars
    for i, (g_low, est) in enumerate(zip(low_grads, ests)):
        cx = ax.X(i)
        lbl = f'−{abs(g_low)}' if g_low < 0 else f'{g_low}'
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        ye = ax.Y(float(est))
        sc.rect(f'b-{i}', cx - 16, ye, 32, ax.Y(0) - ye,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.3, rx=2, o=0)
        sc.text(f'l-{i}', cx, ye - 6, f'{est}', size=13, color=BLUE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 232, 48, 156, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi(f'keep 6, ×{w_goss} on draw', f'保留 6，抽中者 ×{w_goss}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 96, bi(f'avg sum = {mom["mean_sum"]}', f'估计均值 = {mom["mean_sum"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 310, 120, bi(f'true sum² = {true_sq}', f'真实和平方 = {true_sq}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 310, 146, bi(f'avg est² = {mom["mean_squared_sum"]}', f'估计平方均值 = {mom["mean_squared_sum"]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 310, 170, bi(f'extra spread = {var_goss}', f'多出的方差 = {var_goss}'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 310, 191, bi('squaring adds spread', '平方会把方差带进来'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Right average sum, but squared scores shift up',
               '总和平均无偏，但平方后的分裂评分仍会偏移'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: High gradient kept, low pool sampled with multiplier 3
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'l-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up list of four gradients: keep the big one, draw one small one and scale it by 3. Totals: 12, 3 or 9.',
                 '虚构四个梯度：保留最大的，再从其余三个里抽一个并放大三倍，估计总和是 12、3 或 9。'), s1)

    # Step 2: Mean equals true sum 8
    s2 = {'ch': {'fill': GREY}, 'true-l': {'o': 1, 'stroke': YELLOW}, 'true-t': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'b-{i}'] = {'stroke': BLUE}
        s2[f'l-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Across all three equally likely draws, those estimates average to {mom["mean_sum"]}, matching the true total of {true_sum}.',
                 f'三种等可能抽法平均下来正好是 {mom["mean_sum"]}，与不抽样的真实总和 {true_sum} 完全一致。'), s2)

    # Step 3: Squaring adds variance 14
    sc.change(bi(f'Split scores square that sum, which adds its variance ({var_goss}): the squared estimate averages {mom["mean_squared_sum"]} instead of {true_sq}.',
                 f'但分裂评分要把总和平方，这会带进方差 {var_goss}：平方后的平均值变成 {mom["mean_squared_sum"]}，而不是 {true_sq}。'), {
        'true-l': {'stroke': TEAL}, 'true-t': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, getting the average sum right does not make squared split scores or picking the top split unbiased.',
                 '在这个小例子里，总和平均准确，并不代表平方后的分裂评分或挑最大评分的决定也没有偏差。'), {
        'r2': {'fill': WHITE}, 'r3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('leaf-wise-vs-breadth-first', scene_leaf_wise_vs_breadth_first),
                 ('goss-weighting-and-variance', scene_goss_weighting_and_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
