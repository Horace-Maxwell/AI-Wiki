import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('polynomial-regression')
fit = ns['fit']
predict = ns['predict']
truth = ns['truth']

train_x = (-2, -1, 0, 1, 2)
noise = (0.2, -0.2, 0.1, -0.15, 0.25)
train_y = tuple(truth(x) + e for x, e in zip(train_x, noise))
valid_x = (-1.5, -0.5, 0.5, 1.5)
valid_y = tuple(truth(x) for x in valid_x)

models = {d: fit(train_x, train_y, d) for d in (1, 2, 4)}
tr_mse = {d: math.fsum((a - b) ** 2 for a, b in zip(predict(models[d], train_x), train_y)) / len(train_x)
          for d in (1, 2, 4)}
va_mse = {d: math.fsum((a - b) ** 2 for a, b in zip(predict(models[d], valid_x), valid_y)) / len(valid_x)
          for d in (1, 2, 4)}
pred_4 = {d: predict(models[d], (4,))[0] for d in (1, 2, 4)}
truth_4 = truth(4)

OUT = R / 'public' / 'anim' / 'polynomial-regression'
dims = {}


def scene_degree_choice_train_vs_validation():
    sc = Scene(bi('Degree 1, 2, 4: train vs validation MSE',
                  '1、2、4 次多项式：训练与验证误差'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-2.3, 2.3), ylim=(-0.3, 5.8),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 2, 4],
              xlabel='x', ylabel='y', shown=False)

    xs_grid = [-2.15 + 4.3 * i / 70 for i in range(71)]
    sc.polyline('c-d1', ax.pts(xs_grid, predict(models[1], xs_grid)), color=GREY, sw=1.9, dash='5 3', o=0)
    sc.polyline('c-d2', ax.pts(xs_grid, predict(models[2], xs_grid)), color=TEAL, sw=2.3, o=0)
    sc.polyline('c-d4', ax.pts(xs_grid, predict(models[4], xs_grid)), color=PURPLE, sw=2.2, o=0)

    for i, (xv, yv) in enumerate(zip(train_x, train_y)):
        sc.circle(f'tr-{i}', ax.X(xv), ax.Y(yv), 4.4, fill=RED, o=0)
    for i, (xv, yv) in enumerate(zip(valid_x, valid_y)):
        sc.circle(f'va-{i}', ax.X(xv), ax.Y(yv), 4.2, fill=BLUE, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi('Validation MSE', '验证 MSE'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'd=1: {va_mse[1]:.3f}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 322, 124, f'd=2: {va_mse[2]:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, f'd=4: {va_mse[4]:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'd=4 tr: {tr_mse[4]:.1f}', f'4次训: {tr_mse[4]:.1f}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Zero train MSE fits noise; validation favors d = 2 here',
               '零训练误差插值了噪声；此例验证误差偏向 d = 2'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training points + degree 1 line
    s1 = ax.show(1)
    for i in range(len(train_x)):
        s1[f'tr-{i}'] = {'o': 1}
    for i in range(len(valid_x)):
        s1[f'va-{i}'] = {'o': 1}
    s1.update({
        'c-d1': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On the 5 noisy training points (blue: validation), degree 1 misses the bend (train MSE {tr_mse[1]:.3f}, validation MSE {va_mse[1]:.3f}).',
                 f'在 5 个带噪训练点上（蓝点为验证集），1 次直线漏掉弯曲（训练 MSE {tr_mse[1]:.3f}，验证 MSE {va_mse[1]:.3f}）。'), s1)

    # Step 2: Degree 2 parabola
    s2 = {'c-d1': {'stroke': GREY}, 'r1': {'fill': GREY},
          'c-d2': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Degree 2 tracks the bend closely: train MSE drops to {tr_mse[2]:.4f} and validation MSE falls to {va_mse[2]:.4f}.',
                 f'2 次抛物线贴合弯曲趋势：训练 MSE 降至 {tr_mse[2]:.4f}，验证 MSE 降至 {va_mse[2]:.4f}。'), s2)

    # Step 3: Degree 4 interpolates all 5 training points (train MSE 0) but raises validation MSE
    sc.change(bi(f'Degree 4 hits all 5 training points (train MSE {tr_mse[4]:.1f}), but bends to fit their noise, raising validation MSE to {va_mse[4]:.4f}.',
                 f'4 次曲线精确穿过全部 5 个训练点（训练 MSE {tr_mse[4]:.1f}），却因拟合噪声使验证 MSE 升至 {va_mse[4]:.4f}。'), {
        'c-d2': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'c-d4': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Nested unregularized spaces cannot raise exact training loss, yet validation error need not follow—outcomes here are specific to this fixture.',
                 '精确算术下嵌套无正则空间不增训练损失，但验证误差未必同步下降；结果仅属此例，非普遍保证。'), {
        'c-d4': {'stroke': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_extrapolation_past_training_range():
    sc = Scene(bi('Extrapolation beyond training range [−2, 2]',
                  '超出训练区间 [−2, 2] 的外推'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-2.3, 4.3), ylim=(-1.0, 38.0),
              xticks=[-2, 0, 2, 4], yticks=[0, 10, 20, 30],
              xlabel='x', ylabel='y', shown=False)

    # Vertical dashed line at right edge of training range x = 2
    sc.line('edge', ax.X(2.0), ax.Y(0.0), ax.X(2.0), ax.Y(36.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    xs_ext = [-2.0 + 6.05 * i / 70 for i in range(71)]
    sc.polyline('c-d1', ax.pts(xs_ext, predict(models[1], xs_ext)), color=GREY, sw=1.8, dash='5 3', o=0)
    sc.polyline('c-d2', ax.pts(xs_ext, predict(models[2], xs_ext)), color=TEAL, sw=2.3, o=0)
    sc.polyline('c-d4', ax.pts(xs_ext, predict(models[4], xs_ext)), color=PURPLE, sw=2.3, o=0)

    # Points at x = 4
    sc.circle('pt-tr', ax.X(4.0), ax.Y(truth_4), 5.0, fill=BLUE, o=0)
    sc.circle('pt-d1', ax.X(4.0), ax.Y(pred_4[1]), 4.4, fill=GREY, o=0)
    sc.circle('pt-d2', ax.X(4.0), ax.Y(pred_4[2]), 4.8, fill=TEAL, o=0)
    sc.circle('pt-d4', ax.X(4.0), ax.Y(pred_4[4]), 5.2, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi('At x = 4', '在 x = 4 处'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'truth: {truth_4:.1f}', f'真值: {truth_4:.1f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, f'd=1: {pred_4[1]:.2f}', size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 322, 150, f'd=2: {pred_4[2]:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, f'd=4: {pred_4[4]:.2f}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Scaling helps the arithmetic, not extrapolation',
               '缩放有助于运算，不能为 [−2, 2] 外的外推背书'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training boundary x=2 and synthetic truth at x=4
    s1 = ax.show(1)
    s1.update({
        'edge': {'o': 1}, 'pt-tr': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Training data lie inside [−2, 2] (left of dashed line); at held-out x = 4, the synthetic truth is {truth_4:.1f}.',
                 f'训练数据位于 [−2, 2]（虚线左侧）；在区间外的 x = 4 处，合成真值为 {truth_4:.1f}。'), s1)

    # Step 2: Degree 1 and Degree 2 predictions at x=4
    sc.change(bi(f'At x = 4, degree 1 under-predicts at {pred_4[1]:.2f}, while degree 2 predicts {pred_4[2]:.2f} near {truth_4:.1f}.',
                 f'在 x = 4 处，1 次直线偏低（{pred_4[1]:.2f}），2 次模型预测 {pred_4[2]:.2f}，较接近 {truth_4:.1f}。'), {
        'pt-tr': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'c-d1': {'o': 1, 'stroke': YELLOW}, 'pt-d1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
        'c-d2': {'o': 1, 'stroke': YELLOW}, 'pt-d2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Degree 4 climbs rapidly to 35.05
    sc.change(bi(f'High powers are global features: outside [−2, 2], the quartic shoots up to {pred_4[4]:.2f} at x = 4.',
                 f'高次幂是全局特征：离开 [−2, 2] 后，4 次曲线在 x = 4 处飙升至 {pred_4[4]:.2f}。'), {
        'c-d1': {'stroke': GREY}, 'pt-d1': {'fill': GREY}, 'r2': {'fill': GREY},
        'c-d2': {'stroke': TEAL}, 'pt-d2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'c-d4': {'o': 1, 'stroke': YELLOW}, 'pt-d4': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Scaling inputs to u = (x−c)/s helps the arithmetic, but does not justify predictions outside the observed region.',
                 '将输入缩放到 u = (x−c)/s 有助于数值运算，但不能为观测区间之外的外推提供依据。'), {
        'c-d4': {'stroke': PURPLE}, 'pt-d4': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('degree-choice-train-vs-validation', scene_degree_choice_train_vs_validation),
                 ('extrapolation-past-training-range', scene_extrapolation_past_training_range)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
