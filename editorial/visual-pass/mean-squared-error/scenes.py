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

# Shared colour convention across both scenes:
# BLUE = c=2, TEAL = mean c=4, GREEN = positive grads (y=2), RED = large-miss grad (y=8), PURPLE = units/RMSE
GREEN = '#7ee787'


def scene_mean_minimizes_squared_loss():
    sc = Scene(bi('Squared loss selects the mean on [2, 2, 8]',
                  '[2, 2, 8] 上平方损失选择样本均值 c = 4'), h=320)

    # Legend
    sc.circle('lg1-d', 24, 36, 4.2, fill=BLUE, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg1-t', 34, 40, bi('c = 2 (lower MAE)', 'c = 2（MAE 更低）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 184, 36, 4.2, fill=TEAL, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 194, 40, bi('c = 4 (MSE min)', 'c = 4（MSE 最小）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=166, h=124,
              xlim=(1.0, 7.0), ylim=(0.0, 20.0),
              xticks=[1, 3, 5, 7], yticks=[0, 5, 10, 15, 20],
              xlabel='c', ylabel='MSE(c)', shown=False)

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
    sc.text('ch', 307, 74, bi('Targets [2, 2, 8]', '目标 [2, 2, 8]'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, 'c=2: sq [0, 0, 36]', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 118, f'MSE={fmt_g(mse_two)}, MAE={fmt_g(mae_two)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 144, 'c=4: sq [4, 4, 16]', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, f'MSE={fmt_g(mse_mean)}, MAE≈{fmt_f(mae_mean, 2)}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 192, bi('Var + (m − c)²', '方差 + (m − c)²'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('MSE targets conditional mean; Gaussianity not required',
               'MSE 以条件均值为目标，不要求目标服从高斯分布'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: c = 2 gives MSE = 12, MAE = 2
    s1 = ax.show(1)
    s1.update({
        'lg1-d': {'o': 1}, 'lg1-t': {'o': 1},
        'd2': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Predicting c = 2 on [2, 2, 8] gives squared errors [0, 0, 36] (MSE = {fmt_g(mse_two)}) and MAE = {fmt_g(mae_two)}.',
                 f'在 [2, 2, 8] 上预测 c = 2，平方误差为 [0, 0, 36]（MSE = {fmt_g(mse_two)}），MAE = {fmt_g(mae_two)}。'), s1)

    # Step 2: c = 4 (mean) drops MSE to 8 while raising MAE to 8/3
    sc.change(bi(f'Moving to c = {fmt_g(c_mean)} accepts two small errors to shrink one large miss: [4, 4, 16] drops MSE to {fmt_g(mse_mean)}, while MAE rises to 8/3 ≈ {fmt_f(mae_mean)}.',
                 f'移到均值 c = {fmt_g(c_mean)} 接受两个小误差来缩小一个大偏差：[4, 4, 16] 使 MSE 降至 {fmt_g(mse_mean)}，MAE 升至 8/3 ≈ {fmt_f(mae_mean)}。'), {
        'd2': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-d': {'o': 1}, 'lg2-t': {'o': 1}, 'curve': {'o': 1},
        'd4': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Population decomposition Var + (m - c)^2
    sc.change(bi('In general, E[(Y − c)² | X = x] = Var(Y | X = x) + (m(x) − c)²: the cross term vanishes, so c = m(x) is optimal.',
                 '一般地，E[(Y−c)²|X=x] = Var(Y|X=x) + (m(x)−c)²：交叉项为零，故 c = m(x) 最优。'), {
        'd4': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'vfloor': {'o': 1, 'stroke': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Neither MSE nor MAE is universal; conditional-mean optimality needs only a finite second moment, not Gaussian noise.',
                 '平方损失与绝对损失并无普适优劣；条件均值最优只需二阶矩有限，不依赖高斯噪声假设。'), {
        'vfloor': {'stroke': GREY}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_gradients_and_unit_scaling():
    sc = Scene(bi('Gradients at c = 4 and unit scaling',
                  'c = 4 处的预测梯度与单位平方缩放'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=GREEN, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('g > 0 (y = 2)', '正梯度 (y = 2)'), size=13, color=GREEN, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 156, 30, 12, 12, fill=RED, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 174, 40, bi('g < 0 (y = 8)', '负梯度 (y = 8)'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(-3.1, 2.0),
              xticks=[1, 2, 3], yticks=[-3, -1.5, 0, 1.5],
              xlabel=bi('target i', '目标序号'), ylabel=bi('∂MSE/∂ŷᵢ', '预测梯度'), shown=False)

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
    sc.text('ch', 307, 74, bi('Mean fit c = 4', '均值拟合 c = 4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, f'g≈{fmt_f(grad_mean[0], 2)},{fmt_f(grad_mean[1], 2)},{fmt_f(grad_mean[2], 2)}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 120, bi('sum(g) = 0', '预测梯度之和 = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 307, 146, bi(f'MSE = {fmt_g(mse_mean)} (min²)', f'MSE = {fmt_g(mse_mean)} (分²)'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 168, bi(f'RMSE ≈ {fmt_f(rmse_mean)} min', f'RMSE ≈ {fmt_f(rmse_mean)} 分'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 194, bi(f'×60 s → {fmt_g(mse_sec)}', f'换秒 (×60) → {fmt_g(mse_sec)}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Gradients grow linearly; units square in MSE',
               '梯度随残差线性增长，MSE 单位随目标尺度平方'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Per-prediction gradients [4/3, 4/3, -8/3]
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1},
        'gb0': {'o': 1, 'fill': YELLOW}, 'gb1': {'o': 1, 'fill': YELLOW}, 'gb2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At c = 4, gradients 2(ŷᵢ − yᵢ)/n are ≈ [{fmt_f(grad_mean[0])}, {fmt_f(grad_mean[1])}, {fmt_f(grad_mean[2])}]: |−8/3| equals twice 4/3.',
                 f'在 c = 4 处，各预测梯度 2(ŷᵢ−yᵢ)/n 约 [{fmt_f(grad_mean[0])}, {fmt_f(grad_mean[1])}, {fmt_f(grad_mean[2])}]，其中 |−8/3| 是 4/3 的两倍。'), s1)

    # Step 2: Sum of gradients is zero
    sc.change(bi('At the sample mean, residuals cancel so the three prediction gradients sum to 0; jointly shifting c has zero derivative.',
                 '在样本均值处残差抵消，三个预测梯度之和为 0，共同平移常数 c 的一阶导数消失。'), {
        'gb0': {'fill': GREEN}, 'gb1': {'fill': GREEN}, 'gb2': {'fill': RED},
        'r1': {'fill': GREY}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Squared units vs RMSE
    sc.change(bi(f'If targets are in minutes, MSE = {fmt_g(mse_mean)} is in square minutes; taking the square root gives RMSE = √8 ≈ {fmt_f(rmse_mean)} minutes.',
                 f'目标以分钟计时，MSE = {fmt_g(mse_mean)} 的单位是平方分钟；开平方得 RMSE = √8 ≈ {fmt_f(rmse_mean)} 分钟。'), {
        'r2': {'fill': GREY},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Unit conversion multiplies MSE by 3600
    sc.change(bi(f'Converting targets and predictions to seconds (×60) multiplies MSE by 3600 to {fmt_g(mse_sec)}, so raw MSE depends on target scale.',
                 f'把目标和预测都换成秒（×60），MSE 会乘以 3600 变成 {fmt_g(mse_sec)}，因此原始 MSE 依赖尺度。'), {
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('mean-minimizes-squared-loss', scene_mean_minimizes_squared_loss),
                 ('gradients-and-unit-scaling', scene_gradients_and_unit_scaling)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
