import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('stacking')
fit_stack = ns['fit_stack']
base_predictions = ns['base_predictions']
meta_weight = ns['meta_weight']
predict = ns['predict']
mse = ns['mse']

# Main article example
rows = tuple((x, 2 * x + 1) for x in range(6))
folds = tuple(x % 3 for x in range(6))
targets = tuple(y for _, y in rows)
model = fit_stack(rows, folds)
in_sample = base_predictions(model['bases'], tuple(x for x, _ in rows))
naive = meta_weight(in_sample, targets)

oof_alpha = model['alpha']                                   # 0
naive_alpha = naive['alpha']                                 # 1
oof_preds = tuple((1 - oof_alpha) * a + oof_alpha * b for a, b in model['oof'])
oof_mse = mse(oof_preds, targets)                            # 2715/23716

test_x, test_y = (6, 7), (13, 15)
new_preds = predict(model, test_x)                           # (467/37, 537/37)
new_mse = mse(new_preds, test_y)                             # 260/1369
leaky = dict(model, alpha=naive_alpha)
leaky_preds = predict(leaky, test_x)                         # (11, 11)
leaky_mse = mse(leaky_preds, test_y)                         # 10

# Interior-mixture example mentioned in article
mix_rows = tuple((x, y) for x, y in zip(range(6), (0, 1, 1, 4, 3, 3)))
mix_alpha = fit_stack(mix_rows, folds)['alpha']              # 15151/105395

OUT = R / 'public' / 'anim' / 'stacking'
dims = {}


def scene_oof_vs_in_sample_predictions():
    sc = Scene(bi('Test models on held-out points before mixing',
                  '混合前先在留出点上检验模型'), h=308)

    ax = Axes(sc, 'ax', x=44, y=56, w=186, h=130,
              xlim=(-0.5, 5.5), ylim=(0.0, 12.2),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 4, 8, 12],
              xlabel=bi('input x', '输入 x'),
              ylabel=bi('value', '数值'), shown=False)

    # True line y = 2x + 1
    sc.line('true-l', ax.X(0), ax.Y(1), ax.X(5), ax.Y(11), color=GREY, sw=1.5, dash='4 3', o=0)

    # True training targets
    for i, (xv, yv) in enumerate(rows):
        sc.circle(f'tr-{i}', ax.X(xv), ax.Y(yv), r=4.2, fill=WHITE, stroke=WHITE, o=0)

    # Held-out nearest-neighbor predictions (hollow red circles)
    for i, (xv, (_, b_val)) in enumerate(zip(range(6), model['oof'])):
        sc.circle(f'nn-{i}', ax.X(xv), ax.Y(float(b_val)), r=5.2, fill='none', stroke=RED, sw=1.8, o=0)

    # Held-out line predictions (filled teal dots)
    for i, (xv, (a_val, _)) in enumerate(zip(range(6), model['oof'])):
        sc.circle(f'rg-{i}', ax.X(xv), ax.Y(float(a_val)), r=3.6, fill=TEAL, stroke=TEAL, o=0)

    # Legend above plot
    sc.circle('lg1', 80, 40, r=3.6, fill=TEAL, stroke=TEAL, o=0)
    sc.text('lg1t', 90, 44, bi('line', '直线'), size=13, color=TEAL, anchor='start', o=0)
    sc.circle('lg2', 136, 40, r=4.4, fill='none', stroke=RED, sw=1.6, o=0)
    sc.text('lg2t', 146, 44, bi('nearest point', '最近点'), size=13, color=RED, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 238, 52, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Neighbor share α', '近邻权重 α'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 95, bi(f'Same data: α = {naive_alpha}', f'原数据上：α = {naive_alpha}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 312, 114, bi('(copies answers)', '（照抄已知答案）'), size=13, color=GREY, o=0)
    sc.text('r3', 312, 143, bi(f'Held-out: α = {oof_alpha}', f'留出表上：α = {oof_alpha}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 163, bi(f'error = {oof_mse}', f'误差 = {oof_mse}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 187, bi('(combiner fit score)', '（组合器训练误差）'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Held-out table trains α, not the final test',
               '留出表用来训练权重 α，不能当最终测试成绩'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True training points & same-data memorization
    s1 = ax.show(1)
    s1.update({'true-l': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1}})
    for i in range(6):
        s1[f'tr-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this constructed 6-point line example, testing on training data lets nearest-neighbor copy every label, picking neighbor weight α = {naive_alpha}.',
                 f'在这个 6 点直线构造例子里，用原数据自测会让最近邻照抄全部答案，误选近邻权重 α = {naive_alpha}。'), s1)

    # Step 2: Held-out nearest-neighbor predictions miss by 2
    s2 = {'r1': {'fill': RED}, 'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(6):
        s2[f'tr-{i}'] = {'stroke': WHITE}
        s2[f'nn-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Predict each of three held-out groups without seeing its answers: nearest-neighbor can no longer copy and misses every point by 2.',
                 '分三组轮流留出并预测未知点：最近邻无法再抄答案，每个留出点都偏离 2。'), s2)

    # Step 3: Held-out line tracks true points -> alpha = 0
    s3 = {'lg1': {'o': 1}, 'lg1t': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1}}
    for i in range(6):
        s3[f'nn-{i}'] = {'stroke': RED}
        s3[f'rg-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The held-out straight-line predictions stay close to the true points, so the combiner gives neighbor weight α = {oof_alpha} (error {oof_mse}).',
                 f'留出后的直线预测依然贴近真值，因此组合器选出近邻权重 α = {oof_alpha}（误差 {oof_mse}）。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': TEAL}, 'r4': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(6):
        s4[f'rg-{i}'] = {'stroke': TEAL}
    sc.change(bi(f'In this small example, the held-out table blocks memorization, but α was fitted on its error {oof_mse}, so it is no final test.',
                 f'在这个小例子里，留出表挡住了死记硬背，但 α 就是按它的误差 {oof_mse} 拟合的，不能当最终测试。'), s4)

    return sc


def scene_meta_weight_and_new_queries():
    sc = Scene(bi('How both choices do on new inputs',
                  '两种权重选择在新输入上的表现'), h=308)

    ax = Axes(sc, 'ax', x=44, y=56, w=186, h=122,
              xlim=(-0.6, 1.6), ylim=(0.0, 17.5),
              xticks=[], yticks=[0, 4, 8, 12, 16],
              xlabel='', ylabel=bi('value', '数值'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('new input x', '新输入 x'), size=13, color=GREY, o=0)

    for k, (xq, yq, np_v, lp_v) in enumerate(zip(test_x, test_y, new_preds, leaky_preds)):
        cx = ax.X(k)
        sc.line(f'xtk-{k}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{k}', cx, ax.Y(0) + 16, f'x = {xq}', size=13, color=GREY, o=0)

        # True value marker
        yt = ax.Y(yq)
        sc.line(f'tr-{k}', cx - 38, yt, cx + 38, yt, color=WHITE, sw=1.6, dash='3 2', o=0)
        sc.text(f'trl-{k}', cx + 27, yt - 5, f'{yq}', size=13, color=WHITE, weight=700, o=0)

        # Held-out stack (line, alpha=0) bar
        yn = ax.Y(float(np_v))
        sc.rect(f'bn-{k}', cx - 38, yn, 52, ax.Y(0) - yn,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'ln-{k}', cx - 12, ax.Y(5.0), f'{np_v}', size=13, color=WHITE, weight=700, o=0)

        # Same-data choice (nearest-neighbor, alpha=1) bar
        yl = ax.Y(float(lp_v))
        sc.rect(f'bl-{k}', cx + 17, yl, 20, ax.Y(0) - yl,
                fill=RED, fill_opacity=0.72, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'll-{k}', cx + 27, ax.Y(5.0), f'{lp_v}', size=13, color=WHITE, weight=700, o=0)

    # Legend above plot
    sc.rect('lg1', 86, 38, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 99, 47, bi('held-out α=0', '留出选 α=0'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lg2', 184, 38, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 197, 47, bi('same-data α=1', '自测选 α=1'), size=13, color=RED, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 238, 52, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 70, bi('Error on new x', '新输入均方误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 98, bi('Held-out (α=0):', '留出选择 (α=0)：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 118, f'{new_mse}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 146, bi('Same-data (α=1):', '自测选择 (α=1)：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 166, f'{leaky_mse}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 190, bi('one model or mix', '可选单模型或混合'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('A small counterexample, not a universal win',
               '这只是反例演示，不代表堆叠总能赢过单模型'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Refit on all six rows, show target truths at x=6, 7
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}})
    for k in range(2):
        s1[f'xtk-{k}'] = {'o': 1}
        s1[f'xtl-{k}'] = {'o': 1}
        s1[f'tr-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'trl-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this constructed example, refit both models on all six points, then test on unseen inputs x = 6 and x = 7 (true values 13 and 15).',
                 '在这个构造例子里，用全部六个点重训两个模型，再测新输入 x = 6 和 x = 7（真值 13 和 15）。'), s1)

    # Step 2: Same-data choice alpha = 1
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(2):
        s2[f'tr-{k}'] = {'stroke': WHITE}
        s2[f'trl-{k}'] = {'fill': WHITE}
        s2[f'bl-{k}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'll-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The same-data choice (α = {naive_alpha}) trusts nearest-neighbor alone: stuck at the last training label, it predicts {leaky_preds[0]} for both, with error {leaky_mse}.',
                 f'原数据自测选出的 α = {naive_alpha} 完全依赖最近邻：两个新输入都只能预测 {leaky_preds[0]}，均方误差高达 {leaky_mse}。'), s2)

    # Step 3: Held-out choice alpha = 0
    s3 = {'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'r4': {'fill': WHITE},
          'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for k in range(2):
        s3[f'bl-{k}'] = {'stroke': RED}
        s3[f'll-{k}'] = {'fill': WHITE}
        s3[f'bn-{k}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'ln-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The held-out choice (α = {oof_alpha}) uses the refitted line, predicting {new_preds[0]} and {new_preds[1]} with a much smaller error of {new_mse}.',
                 f'留出法选出的 α = {oof_alpha} 采用重训后的直线，预测 {new_preds[0]} 和 {new_preds[1]}，误差仅 {new_mse}。'), s3)

    # Step 4: Takeaway
    s4 = {'r2': {'fill': WHITE}, 'r5': {'o': 1, 'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in range(2):
        s4[f'bn-{k}'] = {'stroke': TEAL}
        s4[f'ln-{k}'] = {'fill': WHITE}
    sc.change(bi(f'In this small example, stacking picks the line alone and does not beat it; other labels can pick a blend (like α = {mix_alpha}).',
                 f'在这个小例子里，组合器只选了直线，并未超过它；换成别的标签也可能选出混合权重（如 α = {mix_alpha}）。'), s4)

    return sc


for name, fn in [('oof-vs-in-sample-predictions', scene_oof_vs_in_sample_predictions),
                 ('meta-weight-and-new-queries', scene_meta_weight_and_new_queries)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
