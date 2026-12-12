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
    sc = Scene(bi('OOF predictions vs true labels y = 2x + 1',
                  '折外预测与真实标签 y = 2x + 1 的对比'), h=308)

    ax = Axes(sc, 'ax', x=44, y=56, w=186, h=130,
              xlim=(-0.5, 5.5), ylim=(0.0, 12.2),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 4, 8, 12],
              xlabel=bi('feature x', '特征 x'),
              ylabel=bi('value', '数值'), shown=False)

    # True line y = 2x + 1
    sc.line('true-l', ax.X(0), ax.Y(1), ax.X(5), ax.Y(11), color=GREY, sw=1.5, dash='4 3', o=0)

    # True training targets
    for i, (xv, yv) in enumerate(rows):
        sc.circle(f'tr-{i}', ax.X(xv), ax.Y(yv), r=4.2, fill=WHITE, stroke=WHITE, o=0)

    # OOF 1-NN predictions (hollow red circles)
    for i, (xv, (_, b_val)) in enumerate(zip(range(6), model['oof'])):
        sc.circle(f'nn-{i}', ax.X(xv), ax.Y(float(b_val)), r=5.2, fill='none', stroke=RED, sw=1.8, o=0)

    # OOF ridge predictions (filled teal dots)
    for i, (xv, (a_val, _)) in enumerate(zip(range(6), model['oof'])):
        sc.circle(f'rg-{i}', ax.X(xv), ax.Y(float(a_val)), r=3.6, fill=TEAL, stroke=TEAL, o=0)

    # Legend above plot
    sc.circle('lg1', 96, 40, r=3.6, fill=TEAL, stroke=TEAL, o=0)
    sc.text('lg1t', 106, 44, bi('OOF ridge', '折外岭回归'), size=13, color=TEAL, anchor='start', o=0)
    sc.circle('lg2', 194, 40, r=4.4, fill='none', stroke=RED, sw=1.6, o=0)
    sc.text('lg2t', 204, 44, bi('OOF 1-NN', '折外 1 近邻'), size=13, color=RED, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 238, 52, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Meta-weight α', '元权重 α 选择'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 95, bi(f'In-sample: α = {naive_alpha}', f'样本内：α = {naive_alpha}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 312, 114, bi('(1-NN memorizes)', '（1 近邻记住标签）'), size=13, color=GREY, o=0)
    sc.text('r3', 312, 143, bi(f'OOF table: α = {oof_alpha}', f'折外表：α = {oof_alpha}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 163, f'MSE = {oof_mse}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 187, bi('(meta train score)', '（元模型训练误差）'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('OOF MSE fits α: it is meta-training error, not final test',
               'OOF 误差用于拟合 α，是元模型训练成绩而非最终测试'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True training points & in-sample memorization
    s1 = ax.show(1)
    s1.update({'true-l': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1}})
    for i in range(6):
        s1[f'tr-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'On y = 2x + 1 (x = 0..5), in-sample 1-NN reproduces all 6 labels exactly, so an in-sample meta-fit chooses neighbor weight α = {naive_alpha}.',
                 f'在 y = 2x + 1（x = 0..5）上，样本内 1 近邻原样复现全部 6 个标签，使样本内元拟合选出近邻权重 α = {naive_alpha}。'), s1)

    # Step 2: OOF 1-NN predictions miss by 2
    s2 = {'r1': {'fill': RED}, 'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(6):
        s2[f'tr-{i}'] = {'stroke': WHITE}
        s2[f'nn-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Holding out each of the 3 folds (0, 1, 2, 0, 1, 2) blocks lookup: OOF 1-NN predicts (3, 1, 3, 5, 7, 9), off by 2 on every row.',
                 '按三折 (0, 1, 2, 0, 1, 2) 留出后无法查表：折外 1 近邻预测 (3, 1, 3, 5, 7, 9)，每条记录都偏离 2。'), s2)

    # Step 3: OOF ridge tracks line -> alpha = 0
    s3 = {'lg1': {'o': 1}, 'lg1t': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1}}
    for i in range(6):
        s3[f'nn-{i}'] = {'stroke': RED}
        s3[f'rg-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'OOF ridge predictions closely track the line, so the OOF meta-learner chooses α = {oof_alpha} with OOF training MSE {oof_mse}.',
                 f'折外岭回归预测贴近直线，因此 OOF 元学习器选出 α = {oof_alpha}，折外训练 MSE 为 {oof_mse}。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': TEAL}, 'r4': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(6):
        s4[f'rg-{i}'] = {'stroke': TEAL}
    sc.change(bi(f'Because α was fitted on the OOF table, {oof_mse} is meta-training error; evaluating the full stack needs untouched test data or an outer split.',
                 f'因为 α 是在 OOF 表上拟合的，{oof_mse} 仍是元模型训练误差；评价整个堆叠需要独立测试集或外层验证。'), s4)

    return sc


def scene_meta_weight_and_new_queries():
    sc = Scene(bi('Refitted base models on new queries x = 6, 7',
                  '全量重拟合基础模型在新查询 x = 6、7 上的误差'), h=308)

    ax = Axes(sc, 'ax', x=44, y=56, w=186, h=122,
              xlim=(-0.6, 1.6), ylim=(0.0, 17.5),
              xticks=[], yticks=[0, 4, 8, 12, 16],
              xlabel='', ylabel=bi('value', '数值'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('new query x', '新查询 x'), size=13, color=GREY, o=0)

    for k, (xq, yq, np_v, lp_v) in enumerate(zip(test_x, test_y, new_preds, leaky_preds)):
        cx = ax.X(k)
        sc.line(f'xtk-{k}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{k}', cx, ax.Y(0) + 16, f'x = {xq}', size=13, color=GREY, o=0)

        # True value marker
        yt = ax.Y(yq)
        sc.line(f'tr-{k}', cx - 38, yt, cx + 38, yt, color=WHITE, sw=1.6, dash='3 2', o=0)
        sc.text(f'trl-{k}', cx + 27, yt - 5, f'{yq}', size=13, color=WHITE, weight=700, o=0)

        # OOF stack (ridge, alpha=0) bar
        yn = ax.Y(float(np_v))
        sc.rect(f'bn-{k}', cx - 38, yn, 52, ax.Y(0) - yn,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'ln-{k}', cx - 12, ax.Y(5.0), f'{np_v}', size=13, color=WHITE, weight=700, o=0)

        # Leaky in-sample (1-NN, alpha=1) bar
        yl = ax.Y(float(lp_v))
        sc.rect(f'bl-{k}', cx + 17, yl, 20, ax.Y(0) - yl,
                fill=RED, fill_opacity=0.72, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'll-{k}', cx + 27, ax.Y(5.0), f'{lp_v}', size=13, color=WHITE, weight=700, o=0)

    # Legend above plot
    sc.rect('lg1', 90, 38, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 104, 47, bi('OOF α=0', 'OOF α=0'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lg2', 184, 38, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 198, 47, bi('leaky α=1', '泄漏 α=1'), size=13, color=RED, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 238, 52, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 70, bi('New-query MSE', '新查询 MSE 对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 98, bi('OOF stack (α=0):', 'OOF 堆叠 (α=0)：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 118, f'{new_mse}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 146, bi('Leaky fit (α=1):', '样本内选择 (α=1)：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 166, f'{leaky_mse}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 190, bi('Endpoint or mix', '可选端点或混合'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Failure counterexample; not a population guarantee',
               '这是反例机制演示，不代表典型总体表现'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Refit on all 6 rows, show target truths at x=6, 7
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}})
    for k in range(2):
        s1[f'xtk-{k}'] = {'o': 1}
        s1[f'xtl-{k}'] = {'o': 1}
        s1[f'tr-{k}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'trl-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('After fitting α, both base models are refitted on all 6 training rows and evaluated on untouched queries x = 6 (y = 13) and x = 7 (y = 15).',
                 '确定 α 后，两个基础模型在全部 6 条训练记录上重新拟合，并在未参与拟合的新查询 x = 6 (y = 13) 与 x = 7 (y = 15) 上评估。'), s1)

    # Step 2: Leaky in-sample choice alpha = 1
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(2):
        s2[f'tr-{k}'] = {'stroke': WHITE}
        s2[f'trl-{k}'] = {'fill': WHITE}
        s2[f'bl-{k}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'll-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The leaky in-sample choice α = {naive_alpha} relies on 1-NN, predicting {leaky_preds[0]} for both queries and incurring MSE {leaky_mse}.',
                 f'样本内泄漏选择 α = {naive_alpha} 完全依赖 1 近邻，对两个查询都预测 {leaky_preds[0]}，MSE 为 {leaky_mse}。'), s2)

    # Step 3: Proper OOF choice alpha = 0
    s3 = {'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'r4': {'fill': WHITE},
          'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for k in range(2):
        s3[f'bl-{k}'] = {'stroke': RED}
        s3[f'll-{k}'] = {'fill': RED}
        s3[f'bn-{k}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'ln-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The OOF stack (α = {oof_alpha}) uses the refitted ridge line, predicting {new_preds[0]} and {new_preds[1]} with MSE {new_mse}.',
                 f'OOF 堆叠（α = {oof_alpha}）使用重拟合岭回归，预测 {new_preds[0]} 与 {new_preds[1]}，MSE 为 {new_mse}。'), s3)

    # Step 4: Takeaway
    s4 = {'r2': {'fill': WHITE}, 'r5': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in range(2):
        s4[f'bn-{k}'] = {'stroke': TEAL}
        s4[f'ln-{k}'] = {'fill': WHITE}
    sc.change(bi(f'The stack selects just the ridge endpoint in this example, so it does not beat that ridge model; other labels can yield a mix (e.g. α = {mix_alpha}).',
                 f'此例的组合选中了岭回归端点，所以没有超过那个岭模型；在其他标签下也会选出混合（如 α = {mix_alpha}）。'), s4)

    return sc


for name, fn in [('oof-vs-in-sample-predictions', scene_oof_vs_in_sample_predictions),
                 ('meta-weight-and-new-queries', scene_meta_weight_and_new_queries)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
