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
pairs_en = ', '.join(f'({x},{y})' for x, y in train)
pairs_zh = '、'.join(f'({x},{y})' for x, y in train)
diffs_en = ', '.join(str(d) for d in train_diffs)
diffs_zh = '、'.join(str(d) for d in train_diffs)

OUT = R / 'public' / 'anim' / 'machine-learning'
dims = {}


def scene_training_objective_quadratic():
    sc = Scene(bi(f'Training MSE R(b) = {mse_tr_hat} + (b − {b_hat})²',
                  f'训练均方误差 R(b) = {mse_tr_hat} + (b − {b_hat})²'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(-0.3, 4.3), ylim=(0.0, 5.4),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 2, 4],
              xlabel=bi('offset b', '修正量 b'), ylabel='R(b)', shown=False)

    bs = [i * 4.0 / 64 for i in range(65)]
    pts = [(ax.X(b), ax.Y(float(mse_tr_hat) + (b - float(b_hat)) ** 2)) for b in bs]
    sc.polyline('parab', pts, color=BLUE, sw=2.3, o=0)

    # Minimum dashed line at 2/3
    y_min = ax.Y(float(mse_tr_hat))
    sc.line('min-l', ax.X(-0.2), y_min, ax.X(4.2), y_min, color=TEAL, sw=1.3, dash='4 3', o=0)
    sc.text('min-t', ax.X(3.95), y_min - 7, f'{mse_tr_hat}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Baseline b=0 dot & label in clear space to the right
    x0, y0 = ax.X(0), ax.Y(float(mse_tr_0))
    sc.circle('d0', x0, y0, r=4.3, fill=RED, stroke=RED, o=0)
    sc.text('l0', x0 + 10, y0 + 4, bi(f'b=0: {mse_tr_0}', f'b=0: {mse_tr_0}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Optimum b=2 dot & label cleanly above
    x2, y2 = ax.X(float(b_hat)), y_min
    sc.circle('d2', x2, y2, r=4.4, fill=TEAL, stroke=TEAL, o=0)
    sc.text('l2', x2, y2 - 14, bi(f'b={b_hat}: {mse_tr_hat}', f'b={b_hat}: {mse_tr_hat}'),
            size=13, color=TEAL, weight=700, anchor='middle', o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Proves a training minimum; no guarantee for future data',
               '仅证明训练目标最小，不保证任意未来数据误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training pairs & quadratic objective
    s1 = ax.show(1)
    s1.update({'parab': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'For paired readings {pairs_en}, differences are {diffs_en} and training MSE R(b) is a parabola in offset b.',
                 f'三组配对读数 {pairs_zh} 的差值为 {diffs_zh}，训练均方误差 R(b) 是关于修正量 b 的抛物线。'), s1)

    # Step 2: Uncorrected baseline b=0
    sc.change(bi(f'The uncorrected baseline b = 0 assumes the clock already matches the reference, giving training MSE {mse_tr_0}.',
                 f'未修正基线 b = 0 假设时钟与参考一致，其训练均方误差为 {mse_tr_0}。'), {
        'parab': {'stroke': BLUE},
        'd0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Fitted minimum b=2
    sc.change(bi(f'Because R(b) = R({b_hat}) + (b − {b_hat})², the mean difference b = {b_hat} minimizes training MSE at {mse_tr_hat}.',
                 f'因 R(b) = R({b_hat}) + (b − {b_hat})²，平均差值 b = {b_hat} 使训练均方误差取最小值 {mse_tr_hat}。'), {
        'd0': {'fill': RED, 'stroke': RED}, 'l0': {'fill': RED},
        'min-l': {'o': 1}, 'min-t': {'o': 1},
        'd2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway — training claim vs future dataset
    sc.change(bi('This proves a training-objective claim for h_b(x) = x + b; there is no corresponding guarantee for an arbitrary future dataset.',
                 '这只证明模型族 h_b(x) = x + b 在训练目标上的性质，对任意未来数据集没有同样保证。'), {
        'd2': {'fill': TEAL, 'stroke': TEAL}, 'l2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_fit_predict_and_shift():
    sc = Scene(bi('Fit, predict separately, handle shift',
                  '拟合、预测分离与分布漂移下的表现'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(-0.6, 3.6), ylim=(0.0, 18.5),
              xticks=[], yticks=[0, 5, 10, 15],
              xlabel=bi('evaluation setting', '评测情形'),
              ylabel=bi('MSE', '均方误差'), shown=False)

    items = [
        (bi('base(0)', '基线(0)'), float(mse_ho_0), str(mse_ho_0), RED),
        (bi(f'fit({b_hat})', f'模型({b_hat})'), float(mse_ho_hat), str(mse_ho_hat), TEAL),
        (bi(f'shift({b_hat})', f'漂移({b_hat})'), float(mse_sh_old), str(mse_sh_old), PURPLE),
        (bi(f'refit({b_new})', f'重拟合({b_new})'), float(mse_sh_new), str(mse_sh_new), BLUE),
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
            bi(f'predict({b_hat}, (10,20)) → ({preds[0]}, {preds[1]}); offset stays {b_hat}',
               f'predict({b_hat}, (10,20)) → ({preds[0]}, {preds[1]})；预测不改变参数 {b_hat}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Refit MSE = {mse_sh_new} is on reused data, not a fresh test',
               f'重拟合 MSE = {mse_sh_new} 测自复用数据，不是新测试结果'),
            size=13, color=GREY, o=0)

    # Step 1: Held-out baseline vs fitted b=2
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On the two held-out pairs, fitted b = {b_hat} cuts MSE from baseline {mse_ho_0} to {mse_ho_hat} (teaching data, not proof for a real clock).',
                 f'在两条留出样本上，拟合出的 b = {b_hat} 把 MSE 从基线 {mse_ho_0} 降至 {mse_ho_hat}（教学构造数据，不证明真实时钟表现）。'), s1)

    # Step 2: Shift jumps MSE to 16; predict does not refit
    sc.change(bi(f'When the true offset shifts to {b_new}, keeping b = {b_hat} raises MSE to {mse_sh_old}; calling predict leaves b at {b_hat}.',
                 f'当真实偏差变为 {b_new} 时，沿用 b = {b_hat} 使 MSE 升至 {mse_sh_old}；仅调用 predict 不会更新修正量。'), {
        'b-0': {'stroke': RED}, 'bl-0': {'fill': RED},
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Explicit refit returns b=6 with 0 MSE on reused data
    sc.change(bi(f'Calling fit again on the shifted pairs returns a new offset {b_new} (old {b_hat} unchanged) with MSE {mse_sh_new} on those same pairs.',
                 f'对漂移数据再次调用 fit 返回新修正量 {b_new}（旧值 {b_hat} 不变），在这两条相同数据上 MSE 为 {mse_sh_new}。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'bt1': {'fill': GREY},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway — reused data != fresh test
    sc.change(bi(f'Prediction ({preds[0]}, {preds[1]}) never retrains; the final {mse_sh_new} error is measured on the reused refit data, so it is not a fresh test result.',
                 f'调用预测（{preds[0]}, {preds[1]}）不会重新训练；最后的 {mse_sh_new} 误差测自刚用于重拟合的同一数据，不是新测试结果。'), {
        'b-3': {'stroke': BLUE}, 'bl-3': {'fill': BLUE},
        'bt1': {'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('training-objective-quadratic', scene_training_objective_quadratic),
                 ('fit-predict-and-shift', scene_fit_predict_and_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
