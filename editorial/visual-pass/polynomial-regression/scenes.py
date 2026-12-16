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
    sc = Scene(bi('When a wigglier curve fits noise instead',
                  '曲线弯得越狠，越可能把噪声也背下来'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=194, h=148,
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
    sc.rect('card', 248, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi('New-point error', '验证集平方误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'deg 1: {va_mse[1]:.3f}', f'1 次直线: {va_mse[1]:.3f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'deg 2: {va_mse[2]:.4f}', f'2 次曲线: {va_mse[2]:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'deg 4: {va_mse[4]:.4f}', f'4 次曲线: {va_mse[4]:.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'deg 4 train: {tr_mse[4]:.1f}', f'4 次训练误差: {tr_mse[4]:.1f}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 246 + 19 + 5,
            bi('Zero training error can fit noise; deg 2 wins here',
               '训练零误差可能只是迎合噪声；此例 2 次在验证集更准'),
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
    sc.change(bi(f'In this synthetic example of 5 noisy training dots (red) and 4 check dots (blue), a straight line misses the bend (check error {va_mse[1]:.3f}).',
                 f'在这个含 5 个带噪训练点（红）和 4 个验证点（蓝）的合成例子里，直线漏掉了弯曲（验证误差 {va_mse[1]:.3f}）。'), s1)

    # Step 2: Degree 2 parabola
    s2 = {'c-d1': {'stroke': GREY}, 'r1': {'fill': GREY},
          'c-d2': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Adding an x² bend (degree 2) follows the curve closely, cutting average squared error to {tr_mse[2]:.4f} on training and {va_mse[2]:.4f} on check dots.',
                 f'加入平方项（2 次曲线）后贴合整体弯曲，训练误差降到 {tr_mse[2]:.4f}，验证误差降到 {va_mse[2]:.4f}。'), s2)

    # Step 3: Degree 4 interpolates all 5 training points (train error 0) but raises check error
    sc.change(bi(f'A degree-4 curve threads every training dot (error {tr_mse[4]:.1f}), yet swerves after their noise and raises check error to {va_mse[4]:.4f}.',
                 f'4 次曲线穿过了每一个训练点（训练误差 {tr_mse[4]:.1f}），却跟着噪声扭动，使验证误差升到 {va_mse[4]:.4f}。'), {
        'c-d2': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'c-d4': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Higher degrees never raise exact training error, yet new-point error can rise—as happens in this small example, though not every dataset.',
                 '次数越高，精确训练误差不会变大，但验证误差却可能上升；这是本例的结果，并非普遍定律。'), {
        'c-d4': {'stroke': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_extrapolation_past_training_range():
    sc = Scene(bi('High-degree curves can soar past the data',
                  '超出训练范围后，高次曲线可能急剧失控'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=194, h=148,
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
    sc.rect('card', 248, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi('At x = 4', '在 x = 4 处'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'true curve: {truth_4:.1f}', f'真实曲线: {truth_4:.1f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'deg 1: {pred_4[1]:.2f}', f'1 次直线: {pred_4[1]:.2f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'deg 2: {pred_4[2]:.2f}', f'2 次曲线: {pred_4[2]:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'deg 4: {pred_4[4]:.2f}', f'4 次曲线: {pred_4[4]:.2f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 246 + 19 + 5,
            bi('Rescaling x helps arithmetic, not outside guesses',
               '缩放输入只能稳住计算，救不了范围外的盲目外推'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training boundary x=2 and synthetic truth at x=4
    s1 = ax.show(1)
    s1.update({
        'edge': {'o': 1}, 'pt-tr': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'All training dots sit between −2 and 2 (left of the dashed line). Out at x = 4, the synthetic true curve equals {truth_4:.1f}.',
                 f'训练点都在 −2 到 2 之间（虚线左侧）；到了范围外的 x = 4 处，合成数据的真实值为 {truth_4:.1f}。'), s1)

    # Step 2: Degree 1 and Degree 2 predictions at x=4
    sc.change(bi(f'Out at x = 4, the straight line aims too low at {pred_4[1]:.2f}, while the degree-2 curve predicts {pred_4[2]:.2f}.',
                 f'在 x = 4 处，直线预测偏低，只有 {pred_4[1]:.2f}；2 次曲线预测 {pred_4[2]:.2f}。'), {
        'pt-tr': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'c-d1': {'o': 1, 'stroke': YELLOW}, 'pt-d1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
        'c-d2': {'o': 1, 'stroke': YELLOW}, 'pt-d2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Degree 4 climbs rapidly to 35.05
    sc.change(bi(f'High powers grow fast everywhere: past the dashed line, the degree-4 curve rockets up to {pred_4[4]:.2f} at x = 4.',
                 f'高次项在远处增长极快：跨过虚线后，4 次曲线在 x = 4 处飙升到 {pred_4[4]:.2f}。'), {
        'c-d1': {'stroke': GREY}, 'pt-d1': {'fill': GREY}, 'r2': {'fill': GREY},
        'c-d2': {'stroke': TEAL}, 'pt-d2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'c-d4': {'o': 1, 'stroke': YELLOW}, 'pt-d4': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Centering and scaling inputs keeps computer arithmetic steady, yet still gives no reason to trust curves far outside the data.',
                 '把输入居中缩放能稳住数值计算，却不能为离开观测范围后的外推提供依据。'), {
        'c-d4': {'stroke': PURPLE}, 'pt-d4': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('degree-choice-train-vs-validation', scene_degree_choice_train_vs_validation),
                 ('extrapolation-past-training-range', scene_extrapolation_past_training_range)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
