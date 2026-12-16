import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mean-squared-error')
loss_and_grad = ns['loss_and_grad']

targets = [2.0, 2.0, 8.0]
c_mean = sum(targets) / len(targets)
mse_mean, grad_mean = loss_and_grad(targets, [c_mean] * 3)
mse_two, _ = loss_and_grad(targets, [2.0] * 3)
mae_two = sum(abs(2.0 - y) for y in targets) / len(targets)
mae_mean = sum(abs(c_mean - y) for y in targets) / len(targets)
rmse_mean = math.sqrt(mse_mean)
mse_sec, _ = loss_and_grad([y * 60 for y in targets], [c_mean * 60] * 3)


def fmt_f(v, n=3):
    return f'{v:.{n}f}'.replace('-', '−')


def fmt_g(v):
    return f'{v:g}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'mean-squared-error'
dims = {}

GREEN = '#7ee787'


def scene_mean_minimizes_squared_loss():
    sc = Scene(bi('Why squaring errors picks the average',
                  '为什么把误差平方后会选中平均值'), h=320)

    # Legend
    sc.circle('lg1-d', 24, 25, 4.2, fill=BLUE, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg1-t', 34, 29, bi('guess 2 (low abs err)', '预测 2（绝对误差低）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 204, 25, 4.2, fill=TEAL, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 214, 29, bi('guess 4 (lowest MSE)', '预测 4（均方误差低）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=166, h=124,
              xlim=(1.0, 7.0), ylim=(0.0, 20.0),
              xticks=[1, 3, 5, 7], yticks=[0, 5, 10, 15, 20],
              xlabel=bi('constant guess c', '固定预测值 c'),
              ylabel=bi('MSE', '均方误差'), shown=False)

    cs = [1.0 + 6.0 * k / 48 for k in range(49)]
    mses = [loss_and_grad(targets, [c] * 3)[0] for c in cs]
    sc.polyline('curve', ax.pts(cs, mses), color=TEAL, sw=2.3, o=0)

    # Variance floor at MSE = 8
    sc.line('vfloor', ax.X(1.0), ax.Y(mse_mean), ax.X(7.0), ax.Y(mse_mean),
            color=GREY, sw=1.2, dash='4 3', o=0)

    sc.circle('d2', ax.X(2.0), ax.Y(mse_two), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d4', ax.X(c_mean), ax.Y(mse_mean), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('targets [2, 2, 8]', '目标值 [2, 2, 8]'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi('c = 2: sq [0, 0, 36]', 'c = 2：平方 [0, 0, 36]'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'MSE {fmt_g(mse_two)}, abs {fmt_g(mae_two)}', f'均方 {fmt_g(mse_two)}，绝对 {fmt_g(mae_two)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 144, bi('c = 4: sq [4, 4, 16]', 'c = 4：平方 [4, 4, 16]'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'MSE {fmt_g(mse_mean)}, abs ≈ {fmt_f(mae_mean, 2)}', f'均方 {fmt_g(mse_mean)}，绝对 ≈ {fmt_f(mae_mean, 2)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 192, bi('spread + (mean − c)²', '固有方差 + (均值 − c)²'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('MSE picks the mean without Gaussian noise',
               '均方误差总把均值选为最优，不依赖正态噪声假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: c = 2 gives MSE = 12, MAE = 2
    s1 = ax.show(1)
    s1.update({
        'lg1-d': {'o': 1}, 'lg1-t': {'o': 1},
        'd2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On three made-up durations, guessing c = 2 leaves one huge squared miss of 36, giving mean squared error (MSE) {fmt_g(mse_two)} vs mean absolute error {fmt_g(mae_two)}.',
                 f'在三个虚构耗时目标上，固定预测 c = 2 会留下一个 36 的大平方误差，使均方误差为 {fmt_g(mse_two)}，而平均绝对误差仅 {fmt_g(mae_two)}。'), s1)

    # Step 2: c = 4 (mean) drops MSE to 8 while raising MAE to ≈ 2.67
    sc.change(bi(f'Shifting to the average c = {fmt_g(c_mean)} trades two small misses to shrink the big one, cutting MSE to {fmt_g(mse_mean)} even as absolute error rises to ≈ {fmt_f(mae_mean, 2)}.',
                 f'改取平均值 c = {fmt_g(c_mean)} 宁可承受两次小偏差也要压低大偏差，使均方误差降到最低的 {fmt_g(mse_mean)}，而绝对误差升至约 {fmt_f(mae_mean, 2)}。'), {
        'd2': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-d': {'o': 1}, 'lg2-t': {'o': 1}, 'curve': {'o': 1},
        'd4': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expected squared error decomposition
    sc.change(bi('On average, squared error is the data’s own spread plus (mean − c)². Only the second part depends on c, and it is zero at the mean.',
                 '平均来看，平方误差等于数据自身的波动加上 (均值 − c)²。只有后一项随 c 变化，c 等于均值时它为零。'), {
        'd4': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'vfloor': {'o': 1, 'stroke': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, squared loss prefers the mean 4, while absolute loss scores 2 better. The mean result needs no Gaussian noise.',
                 '在这个小例子里，平方损失选均值 4，绝对损失却觉得 2 更好。选均值这个结论不需要高斯噪声。'), {
        'vfloor': {'stroke': GREY}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_gradients_and_unit_scaling():
    sc = Scene(bi('Balanced error pulls and squared units',
                  '均值处误差拉力相抵，单位却被平方'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 20, 12, 12, fill=GREEN, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 30, bi('over-predicted (y = 2)', '预测偏高 (y = 2)'), size=13, color=GREEN, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 204, 20, 12, 12, fill=RED, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 222, 30, bi('under-predicted (y = 8)', '预测偏低 (y = 8)'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(-3.1, 2.0),
              xticks=[1, 2, 3], yticks=[-3, -1.5, 0, 1.5],
              xlabel=bi('item #', '样本序号'),
              ylabel=bi('push (slope)', '预测梯度'), shown=False)

    y0 = ax.Y(0.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(3.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    bw = 22
    for idx, gv in enumerate(grad_mean):
        cx = ax.X(idx + 1)
        gy = ax.Y(gv)
        col = GREEN if gv >= 0 else RED
        if gv >= 0:
            sc.rect(f'gb{idx}', cx - bw / 2, gy, bw, y0 - gy, fill=col, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'gb{idx}', cx - bw / 2, y0, bw, gy - y0, fill=col, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('at mean c = 4', '在均值 c = 4 处'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, f'{fmt_f(grad_mean[0], 2)}, {fmt_f(grad_mean[1], 2)}, {fmt_f(grad_mean[2], 2)}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 120, bi('slopes sum to 0', '三个梯度相加 = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 307, 146, bi(f'MSE = {fmt_g(mse_mean)} min²', f'MSE = {fmt_g(mse_mean)} 分钟²'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 168, bi(f'RMSE ≈ {fmt_f(rmse_mean)} min', f'RMSE ≈ {fmt_f(rmse_mean)} 分钟'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 194, bi(f'in sec (×60): {fmt_g(mse_sec)}', f'换算成秒 (×60): {fmt_g(mse_sec)}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Slopes track miss size; MSE squares units',
               '梯度与偏差成正比；均方误差会把原始单位平方'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Per-prediction gradients [1.33, 1.33, -2.67]
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1},
        'gb0': {'o': 1, 'fill': YELLOW}, 'gb1': {'o': 1, 'fill': YELLOW}, 'gb2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At c = 4 on our made-up durations, per-item error slopes are ≈ [{fmt_f(grad_mean[0], 2)}, {fmt_f(grad_mean[1], 2)}, {fmt_f(grad_mean[2], 2)}]: double the miss gives double the pull.',
                 f'在这组虚构耗时的均值 c = 4 处，三项预测梯度约为 [{fmt_f(grad_mean[0], 2)}, {fmt_f(grad_mean[1], 2)}, {fmt_f(grad_mean[2], 2)}]，偏差翻倍则拉力也翻倍。'), s1)

    # Step 2: Sum of gradients is zero
    sc.change(bi('At the sample average, positive and negative misses cancel out, so the three error slopes add up to 0.',
                 '在样本均值处，偏高与偏低的误差正好相互抵消，三个预测梯度相加等于 0。'), {
        'gb0': {'fill': GREEN}, 'gb1': {'fill': GREEN}, 'gb2': {'fill': RED},
        'r1': {'fill': GREY}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Squared units vs RMSE
    sc.change(bi(f'If durations are measured in minutes, MSE = {fmt_g(mse_mean)} is in square minutes; its square root RMSE ≈ {fmt_f(rmse_mean)} returns to plain minutes.',
                 f'若耗时按分钟计，MSE = {fmt_g(mse_mean)} 的单位是平方分钟；开平方后 RMSE ≈ {fmt_f(rmse_mean)} 才回到原来的分钟单位。'), {
        'r2': {'fill': GREY},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Unit conversion multiplies MSE by 3600
    sc.change(bi(f'In this small example, switching minutes to seconds (×60) multiplies MSE by 3600 to {fmt_g(mse_sec)}, so raw MSE depends on units.',
                 f'在这个小例子里，把分钟换成秒（×60）会让均方误差乘以 3600 升至 {fmt_g(mse_sec)}，说明原始 MSE 依赖度量单位。'), {
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('mean-minimizes-squared-loss', scene_mean_minimizes_squared_loss),
                 ('gradients-and-unit-scaling', scene_gradients_and_unit_scaling)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
