import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('machine-learning')
fit = ns['fit']
predict = ns['predict']
mse = ns['mse']

train = ((0, 1), (2, 4), (4, 7))
held_out = ((1, 2), (3, 6))
shifted = ((1, 7), (3, 9))

b_hat = fit(train)                                      # 2
mse_tr_hat = mse(b_hat, train)                          # 2/3
mse_tr_0 = mse(0, train)                                # 14/3
mse_ho_0 = mse(0, held_out)                             # 5
mse_ho_hat = mse(b_hat, held_out)                       # 1
mse_sh_old = mse(b_hat, shifted)                        # 16
b_new = fit(shifted)                                    # 6
mse_sh_new = mse(b_new, shifted)                        # 0
preds = predict(b_hat, (10, 20))                        # (12, 22)
train_diffs = tuple(y - x for x, y in train)
diffs_en = ', '.join(str(d) for d in train_diffs)
diffs_zh = '、'.join(str(d) for d in train_diffs)

OUT = R / 'public' / 'anim' / 'machine-learning'
dims = {}


def scene_training_objective_quadratic():
    sc = Scene(bi('Finding the best clock offset',
                  '为读数寻找最佳修正量'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(-0.3, 4.3), ylim=(0.0, 5.4),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 2, 4],
              xlabel=bi('added offset b', '加上的修正量 b'),
              ylabel=bi('avg squared error', '平均平方误差'), shown=False)

    bs = [i * 4.0 / 64 for i in range(65)]
    pts = [(ax.X(b), ax.Y(float(mse_tr_hat) + (b - float(b_hat)) ** 2)) for b in bs]
    sc.polyline('parab', pts, color=BLUE, sw=2.3, o=0)

    # Minimum dashed line at 2/3
    y_min = ax.Y(float(mse_tr_hat))
    sc.line('min-l', ax.X(-0.2), y_min, ax.X(4.2), y_min, color=TEAL, sw=1.3, dash='4 3', o=0)
    sc.text('min-t', ax.X(3.95), y_min - 7, f'{mse_tr_hat}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Baseline b = 0 dot & label in clear space to the right
    x0, y0 = ax.X(0), ax.Y(float(mse_tr_0))
    sc.circle('d0', x0, y0, r=4.3, fill=RED, stroke=RED, o=0)
    sc.text('l0', x0 + 10, y0 + 4, bi(f'no fix (b = 0): {mse_tr_0}', f'不修正 (b = 0): {mse_tr_0}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Optimum b = 2 dot & label cleanly above inside the bowl
    x2, y2 = ax.X(float(b_hat)), y_min
    sc.circle('d2', x2, y2, r=4.4, fill=TEAL, stroke=TEAL, o=0)
    sc.text('l2', x2, y2 - 14, f'b = {b_hat}: {mse_tr_hat}',
            size=13, color=TEAL, weight=700, anchor='middle', o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Best on training data; no future promise',
               '仅在训练数据上最优，不保证未来表现'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Made-up training pairs & bowl-shaped curve
    s1 = ax.show(1)
    s1.update({'parab': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'On three made-up clock pairs with gaps {diffs_en}, average squared error forms a bowl-shaped curve across added offset b.',
                 f'在三组虚构的时钟配对读数（差值为 {diffs_zh}）上，平均平方误差随修正量 b 呈碗状抛物线。'), s1)

    # Step 2: Uncorrected baseline b = 0
    sc.change(bi(f'Adding no correction (b = 0) assumes the clock already matches the reference, giving average squared error {mse_tr_0}.',
                 f'不加修正（b = 0）相当于假设读数本来就准，此时训练平均平方误差为 {mse_tr_0}。'), {
        'parab': {'stroke': BLUE},
        'd0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Fitted minimum b = 2
    sc.change(bi(f'The average gap b = {b_hat} reaches the bottom of the bowl, lowering training average squared error to {mse_tr_hat}.',
                 f'取平均差值 b = {b_hat} 恰好落到碗底，把训练平均平方误差降到最低值 {mse_tr_hat}。'), {
        'd0': {'fill': RED, 'stroke': RED}, 'l0': {'fill': RED},
        'min-l': {'o': 1}, 'min-t': {'o': 1},
        'd2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway — training claim vs future dataset
    sc.change(bi('In this small example, b = 2 proves best fit on the training pairs only, without guaranteeing low error on future readings.',
                 '在这个小例子里，b = 2 只证明它在训练配对上误差最小，并不保证对任意未来读数同样准确。'), {
        'd2': {'fill': TEAL, 'stroke': TEAL}, 'l2': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_fit_predict_and_shift():
    sc = Scene(bi('Learn once, predict, re-learn on drift',
                  '一次学习、独立预测与漂移后重学'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(-0.6, 3.6), ylim=(0.0, 18.5),
              xticks=[], yticks=[0, 5, 10, 15],
              xlabel=bi('test case', '评测情形'),
              ylabel=bi('avg squared error', '平均平方误差'), shown=False)

    items = [
        (bi('no fix', '不修正'), float(mse_ho_0), str(mse_ho_0), RED),
        (bi(f'add +{b_hat}', f'加 +{b_hat}'), float(mse_ho_hat), str(mse_ho_hat), TEAL),
        (bi(f'drift +{b_hat}', f'漂移 +{b_hat}'), float(mse_sh_old), str(mse_sh_old), PURPLE),
        (bi(f'new +{b_new}', f'重学 +{b_new}'), float(mse_sh_new), str(mse_sh_new), BLUE),
    ]

    for i, (lbl, val, txt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        hv = max(2.0, ax.Y(0) - yv)
        sc.rect(f'b-{i}', cx - 18, yv, 36, hv,
                fill=col, fill_opacity=0.70, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Readings 10, 20 → {preds[0]}, {preds[1]} (offset stays {b_hat})',
               f'读数 10、20 预测为 {preds[0]}、{preds[1]}（修正量仍为 {b_hat}）'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Error {mse_sh_new} is on reused pairs, not a new test',
               f'误差 {mse_sh_new} 测自刚重学的同一数据，不算新测试'),
            size=13, color=GREY, o=0)

    # Step 1: Held-out baseline vs learned +2
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On two separate made-up clock pairs, the learned +{b_hat} offset cuts average squared error from {mse_ho_0} (no fix) down to {mse_ho_hat}.',
                 f'在另外两组虚构读数上，学到的 +{b_hat} 修正量把平均平方误差从不修正的 {mse_ho_0} 降到 {mse_ho_hat}。'), s1)

    # Step 2: Drift jumps error to 16; predicting does not update offset
    sc.change(bi(f'Making new predictions leaves the +{b_hat} offset unchanged, so when the true gap shifts to {b_new}, error jumps to {mse_sh_old}.',
                 f'只做预测不会改写已学到的 +{b_hat}，因此当真实差值漂移到 {b_new} 时，平均平方误差升至 {mse_sh_old}。'), {
        'b-0': {'stroke': RED}, 'bl-0': {'fill': RED},
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Explicit re-learning returns +6 with 0 error on reused pairs
    sc.change(bi(f'Running learning again on the drifted pairs produces a new +{b_new} offset (leaving the old +{b_hat} intact) with {mse_sh_new} error on them.',
                 f'用漂移后的配对重新学习会得到新修正量 +{b_new}（旧值 +{b_hat} 不变），在这两组数据上误差为 {mse_sh_new}。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'bt1': {'fill': GREY},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway — reused data != fresh test
    sc.change(bi(f'In this small example, prediction never retrains, and the final {mse_sh_new} error reuses the re-learned pairs rather than a fresh test.',
                 f'在这个小例子里，预测不会自动重学，而最后的 {mse_sh_new} 误差测自刚用于重学的同一数据，不算新测试。'), {
        'b-3': {'stroke': BLUE}, 'bl-3': {'fill': BLUE},
        'bar': {'o': 1, 'stroke': YELLOW},
        'bt1': {'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('training-objective-quadratic', scene_training_objective_quadratic),
                 ('fit-predict-and-shift', scene_fit_predict_and_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
