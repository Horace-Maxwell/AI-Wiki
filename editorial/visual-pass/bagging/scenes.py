import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bagging')
fit_stump = ns['fit_stump']
stump_value = ns['stump_value']
fit_bagging = ns['fit_bagging']
predict = ns['predict']
F = ns['F']
product = ns['product']

data = ((0, 0), (1, 1), (2, 4))
bags = tuple(product(range(len(data)), repeat=len(data)))
model = fit_bagging(data, bags)
base = fit_stump(data)

base_preds = tuple(stump_value(base, F(x)) for x in (0, 1, 2))      # (1/2, 1/2, 4)
bag_preds = predict(model, (0, 1, 2))                               # (14/27, 20/27, 83/27)
base_mse = sum((p - y) ** 2 for p, (x, y) in zip(base_preds, data)) / len(data)  # 1/6
bag_mse = sum((p - y) ** 2 for p, (x, y) in zip(bag_preds, data)) / len(data)    # 290/729

constant = fit_bagging(((0, 0), (0, 1), (0, 4)), bags)
const_pred = predict(constant, (0,))[0]                             # 5/3

partial = fit_bagging(data, ((0, 0, 1),))                           # cov 1/3, oob (None, None, 1), mse 9
none_bag = fit_bagging(data, ((0, 1, 2),))                          # cov 0, oob (None, None, None), mse None

OUT = R / 'public' / 'anim' / 'bagging'
dims = {}


def scene_exhaustive_bagging_vs_single_stump():
    sc = Scene(bi('Single stump vs 27-bag bootstrap average',
                  '单回归树桩与 27 个有序袋精确平均对比'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=148,
              xlim=(-0.35, 2.35), ylim=(-0.3, 4.55),
              xticks=[0, 1, 2], yticks=[0, 1, 2, 3, 4],
              xlabel='x', ylabel='y', shown=False)

    # Single stump step function (threshold 3/2, left 1/2, right 4)
    sc.polyline('stump', ax.pts([-0.25, 1.5, 1.5, 2.25], [0.5, 0.5, 4.0, 4.0]),
                color=BLUE, sw=2.1, dash='5 3', o=0)

    # 27-bag average at x = 0, 1, 2 connected by line + markers
    bx = [0, 1, 2]
    by = [float(p) for p in bag_preds]
    sc.polyline('bag-line', ax.pts(bx, by), color=TEAL, sw=2.2, o=0)
    for i, (px, py) in enumerate(zip(bx, by)):
        sc.circle(f'bp-{i}', ax.X(px), ax.Y(py), 4.6, fill=TEAL, o=0)

    # Training points
    for i, (px, py) in enumerate(data):
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), 4.8, fill=RED, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 242, 50, 146, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 68, bi('3 points, 27 bags', '3 点 · 27 有序袋'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 92, bi(f'stump: {base_mse}', f'单桩 MSE: {base_mse}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 114, bi(f'27-bag: {bag_mse}', f'27袋: {bag_mse}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 136, bi('bag preds:', '袋预测：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3b', 315, 154, f'{bag_preds[0]}, {bag_preds[1]}, {bag_preds[2]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 180, bi(f'const x → {const_pred}', f'同 x 均值: {const_pred}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Averaging ≠ guarantee of lower error on every dataset',
               '平均不能保证在每份数据上都降低误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training points & single stump (MSE 1/6)
    s1 = ax.show(1)
    s1.update({
        'pt-0': {'o': 1}, 'pt-1': {'o': 1}, 'pt-2': {'o': 1},
        'stump': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On (0,0), (1,1), (2,4), one regression stump splits at 3/2 and predicts {base_preds[0]}, {base_preds[1]}, {base_preds[2]} (training MSE = {base_mse}).',
                 f'在 (0,0)、(1,1)、(2,4) 上，单树桩在 3/2 划分并预测 {base_preds[0]}、{base_preds[1]}、{base_preds[2]}，训练 MSE = {base_mse}。'), s1)

    # Step 2: 27-bag exact bootstrap average (MSE 290/729)
    sc.change(bi(f'Averaging all {len(bags)} ordered bags predicts {bag_preds[0]}, {bag_preds[1]}, {bag_preds[2]} with training MSE {bag_mse} (≈ {float(bag_mse):.3f} > {float(base_mse):.3f}).',
                 f'平均全部 {len(bags)} 个有序袋得预测 {bag_preds[0]}、{bag_preds[1]}、{bag_preds[2]}，训练 MSE 为 {bag_mse}（约 {float(bag_mse):.3f} > {float(base_mse):.3f}）。'), {
        'stump': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'bag-line': {'o': 1, 'stroke': YELLOW},
        'bp-0': {'o': 1, 'fill': YELLOW}, 'bp-1': {'o': 1, 'fill': YELLOW}, 'bp-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Constant-feature mean-only counterexample -> 5/3
    sc.change(bi(f'If all x = 0, every bag stump is constant and the 27-bag average returns exactly the original sample mean {const_pred}.',
                 f'若特征值全为 0，每个袋都输出常数，27 个袋平均后恰好回到原样本均值 {const_pred}。'), {
        'bag-line': {'stroke': TEAL}, 'bp-0': {'fill': TEAL}, 'bp-1': {'fill': TEAL}, 'bp-2': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r3b': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Higher or lower training MSE does not decide generalization, and averaging is not a guarantee of lower error on every dataset.',
                 '训练 MSE 差异不能判断泛化优劣；平均不保证每份数据都降误差。'), {
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_oob_coverage_and_predictions():
    sc = Scene(bi('Out-of-bag (OOB) coverage & exact MSE',
                  '袋外（OOB）覆盖率与精确 MSE 对比'), h=308)

    rows = [
        ('r0', 48, TEAL,
         bi('All 27 ordered bags', '全部 27 个有序袋'),
         bi(f'8 bags exclude each · OOB: {model["oob"][0]}, {model["oob"][1]}, {model["oob"][2]}',
            f'各缺席 8 袋 · OOB: {model["oob"][0]}, {model["oob"][1]}, {model["oob"][2]}'),
         bi(f'cov={model["coverage"]} · MSE={model["oob_mse"]}', f'覆盖={model["coverage"]} · MSE={model["oob_mse"]}')),
        ('r1', 106, PURPLE,
         bi('Single bag (0, 0, 1)', '单个袋 (0, 0, 1)'),
         bi(f'only idx 2 absent → OOB=(None, None, {partial["oob"][2]})',
            f'仅索引 2 缺席 → OOB=(None, None, {partial["oob"][2]})'),
         bi(f'cov={partial["coverage"]} · MSE={partial["oob_mse"]}', f'覆盖={partial["coverage"]} · MSE={partial["oob_mse"]}')),
        ('r2', 164, RED,
         bi('Full bag (0, 1, 2)', '完整袋 (0, 1, 2)'),
         bi('0 bags exclude any → (None, None, None)',
            '无索引缺席 → (None, None, None)'),
         bi(f'cov={none_bag["coverage"]} · MSE={none_bag["oob_mse"]}', f'覆盖={none_bag["coverage"]} · MSE={none_bag["oob_mse"]}')),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 32, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-s', 32, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'{key}-v', 368, y0 + 20, stat, size=13, color=col, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 228, 368, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Report coverage with OOB MSE; uncovered stays None',
               'OOB MSE 须与覆盖率同报；未覆盖记录保持 None 而非 0'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('OOB tuning signal ≠ independent final test set',
               'OOB 并非独立的最终测试集，用于调参后只是选择信号'),
            size=13, color=GREY, o=0)

    # Step 1: All 27 bags
    sc.change(bi(f'Across all 27 bags, 8 exclude each index (coverage = {model["coverage"]}); OOB predictions are {model["oob"][0]}, {model["oob"][1]}, {model["oob"][2]} with OOB MSE = {model["oob_mse"]}.',
                 f'27 个袋中每条记录各被 8 袋排除（覆盖率 {model["coverage"]}）；OOB 预测为 {model["oob"][0]}、{model["oob"][1]}、{model["oob"][2]}，OOB MSE = {model["oob_mse"]}。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Single partial bag (0, 0, 1)
    sc.change(bi(f'With only bag (0, 0, 1), just index 2 is excluded: coverage is {partial["coverage"]}, OOB is (None, None, {partial["oob"][2]}), and MSE = {partial["oob_mse"]} covers one record.',
                 f'仅用袋 (0, 0, 1) 时只有索引 2 缺席：覆盖率 {partial["coverage"]}，OOB 为 (None, None, {partial["oob"][2]})，MSE = {partial["oob_mse"]} 仅反映一条记录。'), {
        'r0-box': {'stroke': TEAL}, 'r0-v': {'fill': TEAL},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Full bag (0, 1, 2)
    sc.change(bi(f'With bag (0, 1, 2), every record is in-bag: coverage is {none_bag["coverage"]}, all OOB predictions are None, and OOB MSE is {none_bag["oob_mse"]}.',
                 f'使用完整袋 (0, 1, 2) 时无记录缺席：覆盖率为 {none_bag["coverage"]}，OOB 预测全为 None，OOB MSE 为 {none_bag["oob_mse"]}。'), {
        'r1-box': {'stroke': PURPLE}, 'r1-v': {'fill': PURPLE},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always report coverage alongside OOB MSE: uncovered records stay None, and OOB is not an independent final test set.',
                 '误差须与覆盖率一同报告：未覆盖记录不能填零，且 OOB 并非独立的最终测试集。'), {
        'r2-box': {'stroke': RED}, 'r2-v': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('exhaustive-bagging-vs-single-stump', scene_exhaustive_bagging_vs_single_stump),
                 ('oob-coverage-and-predictions', scene_oob_coverage_and_predictions)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
