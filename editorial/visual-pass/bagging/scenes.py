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
    sc = Scene(bi('Averaging 27 resampled fits vs one split',
                  '27 次重抽样平均与单次切分对比'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=182, h=148,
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
    sc.rect('card', 238, 50, 154, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 68, bi('3 items, 27 draws', '3 条数据 · 27 种抽样'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 92, bi(f'One split: {base_mse}', f'单次切分：{base_mse}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 114, bi(f'27 draws: {bag_mse}', f'27 次平均：{bag_mse}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 136, bi('Averaged outputs:', '平均预测值：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3b', 315, 154, f'{bag_preds[0]}, {bag_preds[1]}, {bag_preds[2]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 180, bi(f'Same x=0 → {const_pred}', f'x 全为 0 → {const_pred}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Averaging resampled fits does not guarantee lower error',
               '把重抽样拟合取平均，并不能保证每次都降低误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training points & single stump (MSE 1/6)
    s1 = ax.show(1)
    s1.update({
        'pt-0': {'o': 1}, 'pt-1': {'o': 1}, 'pt-2': {'o': 1},
        'stump': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On these three points, a single step rule splits at 3/2 and reaches an average squared training error of {base_mse}.',
                 f'在这三个点上，单个阶梯规则在 3/2 处切分，训练平均平方误差为 {base_mse}。'), s1)

    # Step 2: 27-bag exact bootstrap average (MSE 290/729)
    sc.change(bi(f'Averaging across all {len(bags)} resampled draws smooths the step, yet here training squared error rises from {base_mse} to {bag_mse}.',
                 f'对全部 {len(bags)} 种有放回抽样的模型取平均会使阶梯变平缓，但这里的训练平方误差从 {base_mse} 升到了 {bag_mse}。'), {
        'stump': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'bag-line': {'o': 1, 'stroke': YELLOW},
        'bp-0': {'o': 1, 'fill': YELLOW}, 'bp-1': {'o': 1, 'fill': YELLOW}, 'bp-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Constant-feature mean-only counterexample -> 5/3
    sc.change(bi(f'If every x equals 0 instead, each bag just predicts its own average, and averaging all {len(bags)} bags gives back the plain mean {const_pred}.',
                 f'若所有 x 都等于 0，每次抽样都只输出常数均值，把 {len(bags)} 次结果取平均后恰好回到原均值 {const_pred}。'), {
        'bag-line': {'stroke': TEAL}, 'bp-0': {'fill': TEAL}, 'bp-1': {'fill': TEAL}, 'bp-2': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r3b': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Training error alone does not tell which model works better on new data, and averaging is no promise of lower error everywhere.',
                 '单看训练误差无法判断谁在新数据上更好，取平均也不能保证在所有数据上都降低误差。'), {
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_oob_coverage_and_predictions():
    sc = Scene(bi('Checking each item on bags that left it out',
                  '只用没抽到某条数据的模型来测它'), h=308)

    rows = [
        ('r0', 48, TEAL,
         bi('All 27 resampled draws', '全部 27 种有放回抽样'),
         bi(f'8 draws leave each out · left-out: {model["oob"][0]}, {model["oob"][1]}, {model["oob"][2]}',
            f'每条各缺席 8 次 · 袋外预测：{model["oob"][0]}, {model["oob"][1]}, {model["oob"][2]}'),
         bi(f'covered {model["coverage"]} · error {model["oob_mse"]}', f'覆盖 {model["coverage"]} · 误差 {model["oob_mse"]}')),
        ('r1', 106, PURPLE,
         bi('One draw (0, 0, 1)', '单次抽样 (0, 0, 1)'),
         bi(f'Only item 2 left out → blank, blank, {partial["oob"][2]}',
            f'仅第 2 条未被抽到 → 空缺, 空缺, {partial["oob"][2]}'),
         bi(f'covered {partial["coverage"]} · error {partial["oob_mse"]}', f'覆盖 {partial["coverage"]} · 误差 {partial["oob_mse"]}')),
        ('r2', 164, RED,
         bi('Full draw (0, 1, 2)', '抽全三条 (0, 1, 2)'),
         bi('No item left out → all three blank',
            '没有任何数据缺席 → 三条全部空缺'),
         bi(f'covered {none_bag["coverage"]} · no error', f'覆盖 {none_bag["coverage"]} · 无误差值')),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 32, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-s', 32, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'{key}-v', 368, y0 + 20, stat, size=13, color=col, weight=700, anchor='end', o=0)

    sc.rect('bar', 12, 228, 376, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Pair left-out error with share covered; never fill 0',
               '袋外误差须与覆盖比例同报；未覆盖项留空勿填 0'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('Tuning with left-out error is not a separate final test',
               '袋外检查一旦用来调参，就不能替代独立的最终测试集'),
            size=13, color=GREY, o=0)

    # Step 1: All 27 bags
    sc.change(bi(f'A bag is one resample. Each item is scored only on bags that skipped it: 8 of 27 bags skip each, average squared error {model["oob_mse"]}.',
                 f'一个“袋”就是一次重抽样。每条数据只用没抽到它的袋来打分：27 个袋里各有 8 个漏掉它，平均平方误差为 {model["oob_mse"]}。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Single partial bag (0, 0, 1)
    sc.change(bi(f'When a single bag leaves out only item 2, just {partial["coverage"]} of the data is covered: the other two stay blank, and error {partial["oob_mse"]} comes from one item.',
                 f'当单次抽样只漏掉第 2 条数据时，仅覆盖了 {partial["coverage"]} 的样本：其余两条保持空缺，误差 {partial["oob_mse"]} 只反映这一条。'), {
        'r0-box': {'stroke': TEAL}, 'r0-v': {'fill': TEAL},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Full bag (0, 1, 2)
    sc.change(bi(f'When a bag includes every item, {none_bag["coverage"]} items are left out—so every left-out prediction is blank and no left-out error exists.',
                 f'当抽样把所有数据都包含在内时，缺席比例为 {none_bag["coverage"]}，三条都没有袋外预测，也就算不出袋外误差。'), {
        'r1-box': {'stroke': PURPLE}, 'r1-v': {'fill': PURPLE},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always pair left-out error with how much data was covered, leave uncovered items blank instead of zero, and keep a separate final test set.',
                 '报告袋外误差时一定要附上覆盖比例，未覆盖的数据应留空而非填零，并保留独立的最终测试集。'), {
        'r2-box': {'stroke': RED}, 'r2-v': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('exhaustive-bagging-vs-single-stump', scene_exhaustive_bagging_vs_single_stump),
                 ('oob-coverage-and-predictions', scene_oob_coverage_and_predictions)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
