import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('generalized-linear-models')
fit = ns['fit']
predict = ns['predict']

data = ((0, 2, 1), (0, 4, 2), (1, 3, 1), (1, 9, 3))
model = fit(data)
zero_step = fit(data, max_steps=0)
b0, b1 = model['beta']
rate0, rate1 = predict(model, ((0, 1), (1, 1)))
cnt2_0, cnt2_1 = predict(model, ((0, 2), (1, 2)))
rate_ratio = math.exp(b1)
losses = model['losses']
n_steps = model['steps']

OUT = R / 'public' / 'anim' / 'generalized-linear-models'
dims = {}


def scene_poisson_exposure_offset():
    sc = Scene(bi('Poisson rates with known exposure offset',
                  '带已知暴露量偏移的泊松发生率模型'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=178, h=148,
              xlim=(0.0, 3.3), ylim=(0.0, 10.2),
              xticks=[0, 1, 2, 3], yticks=[0, 3, 6, 9],
              xlabel=bi('exposure e (hours)', '暴露量 e（小时）'),
              ylabel=bi('count μ', '预期计数 μ'), shown=False)

    # Rays mu = e * rate0 (x=0) and mu = e * rate1 (x=1)
    sc.line('ray0', ax.X(0.0), ax.Y(0.0), ax.X(3.2), ax.Y(3.2 * rate0), color=BLUE, sw=2.2, o=0)
    sc.line('ray1', ax.X(0.0), ax.Y(0.0), ax.X(3.2), ax.Y(3.2 * rate1), color=TEAL, sw=2.2, o=0)

    # Clear-space curve labels away from both lines
    sc.text('lbl0', ax.X(3.15), ax.Y(2.1), bi(f'x=0: {rate0:.0f}e', f'x=0: {rate0:.0f}e'),
            size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('lbl1', ax.X(1.35), ax.Y(8.2), bi(f'x=1: {rate1:.0f}e', f'x=1: {rate1:.0f}e'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Observed data points
    for idx, (x, y, e) in enumerate(data):
        col = BLUE if x == 0 else TEAL
        sc.circle(f'pt-{idx}', ax.X(e), ax.Y(y), r=4.6, fill=col, stroke=col, o=0)

    # Predicted two-hour marker at e=2 for setting 1 (2, 6)
    sc.circle('p21', ax.X(2.0), ax.Y(cnt2_1), r=4.8, fill=YELLOW, stroke=WHITE, sw=1.2, o=0)

    # Right summary card
    sc.rect('card', 238, 50, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 70, bi('μ = e·exp(β₀+β₁x)', 'μ = e·exp(β₀+β₁x)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 96, f'β₀ = {b0:.3f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 120, f'β₁ = {b1:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 146, bi(f'rates: {rate0:.0f}, {rate1:.0f}/h', f'发生率: {rate0:.0f}, {rate1:.0f}/h'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 172, bi(f'exp(β₁) = {rate_ratio:.1f}', f'率比 = {rate_ratio:.1f}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('log e has fixed slope 1; μ is a mean, not a guarantee',
               'log e 系数固定为 1；μ 是分布均值，不是必然结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw observations in two settings with different exposures
    s1 = ax.show(1)
    for idx in range(len(data)):
        s1[f'pt-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Raw counts (2, 4) in setting 0 and (3, 9) in setting 1 span 1, 2, and 3 hours, mixing setting with exposure.',
                 '设置 0 的计数 (2, 4) 与设置 1 的计数 (3, 9) 跨越 1、2、3 小时，原始计数混入了观察时长。'), s1)

    # Step 2: Offset log e fixes slope 1 -> proportional rays through origin
    s2 = {'ray0': {'o': 1, 'stroke': YELLOW}, 'ray1': {'o': 1, 'stroke': YELLOW},
          'lbl0': {'o': 1}, 'lbl1': {'o': 1},
          'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for idx, (x, _, _) in enumerate(data):
        s2[f'pt-{idx}'] = {'stroke': BLUE if x == 0 else TEAL}
    sc.change(bi(f'Adding offset o = log e with fixed coefficient 1 fits β₀ = {b0:.3f}, β₁ = {b1:.3f}, separating rates {rate0:.0f}/h and {rate1:.0f}/h.',
                 f'加入系数固定为 1 的偏移 o = log e，拟合得 β₀ = {b0:.3f}、β₁ = {b1:.3f}，分出发生率 {rate0:.0f}/h 与 {rate1:.0f}/h。'), s2)

    # Step 3: Two-hour prediction and rate ratio
    sc.change(bi(f'Doubling exposure doubles expected counts to {cnt2_0:.0f} and {cnt2_1:.0f}; at equal exposure exp(β₁) = {rate_ratio:.1f} is a rate ratio, not a probability or causal effect.',
                 f'暴露量翻倍使预期计数变为 {cnt2_0:.0f} 和 {cnt2_1:.0f}；同暴露量下 exp(β₁) = {rate_ratio:.1f} 是发生率比，不是概率或因果效应。'), {
        'ray0': {'stroke': BLUE}, 'ray1': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'pt-1': {'fill': YELLOW, 'stroke': YELLOW},
        'p21': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The Poisson likelihood accepts y = 0 directly (unlike OLS on log counts); fitted means do not promise the next observation equals μ.',
                 '泊松似然可直接接受 y = 0（不同于对计数取对数做最小二乘）；拟合均值不保证下次观测恰好等于 μ。'), {
        'pt-1': {'fill': BLUE, 'stroke': BLUE},
        'p21': {'fill': TEAL, 'stroke': WHITE},
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_newton_irls_convergence():
    sc = Scene(bi('Newton / IRLS fit and stopping diagnostics',
                  'Newton / IRLS 拟合过程与停止诊断'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=178, h=148,
              xlim=(-0.3, n_steps + 0.4), ylim=(1.55, 1.80),
              xticks=[0, 1, 2, 3, 4], yticks=[1.6, 1.7, 1.8],
              xlabel=bi('accepted Newton step', '接受的 Newton 步数'),
              ylabel=bi('avg loss J', '平均损失 J'), shown=False)

    pts = [(ax.X(i), ax.Y(v)) for i, v in enumerate(losses)]
    sc.polyline('curve', pts, color=TEAL, sw=2.3, o=0)
    for i, v in enumerate(losses):
        sc.circle(f'pt-{i}', ax.X(i), ax.Y(v), r=4.2, fill=TEAL, stroke=BG, sw=1.0, o=0)

    # Horizontal dashed line at final loss
    y_fin = ax.Y(losses[-1])
    sc.line('fin-l', ax.X(-0.2), y_fin, ax.X(n_steps + 0.3), y_fin, color=BLUE, sw=1.3, dash='4 3', o=0)
    sc.text('l-init', ax.X(0.35), ax.Y(losses[0]) - 6, f'{losses[0]:.4f}',
            size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('l-fin', ax.X(n_steps), y_fin - 12, f'{losses[-1]:.4f}',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 240, 50, 146, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 70, bi('Solver record', '求解器记录'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, bi(f'stop: {model["stop"]}', f'停止: {model["stop"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 313, 120, bi(f'steps: {n_steps}', f'步数: {n_steps}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 313, 146, bi(f'max|∇|: {model["gradient"]:.1f}', f'最大|∇|: {model["gradient"]:.1f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 172, bi(f'0-step: {zero_step["stop"]}', f'0 步: {zero_step["stop"]}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Solver stop reason ≠ statistical validation of Poisson',
               '求解器停止诊断 ≠ 对泊松假设的统计验证'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial constant-rate model at step 0
    s1 = ax.show(1)
    s1.update({'pt-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l-init': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Starting from a constant-rate fit (J = {losses[0]:.4f}), allowing 0 updates evaluates that model and reports stop = "{zero_step["stop"]}".',
                 f'从常发生率初值（J = {losses[0]:.4f}）出发，若更新上限为 0，仍会评估初值并报告 stop = "{zero_step["stop"]}"。'), s1)

    # Step 2: Newton / IRLS steps with Armijo backtracking
    s2 = {'pt-0': {'fill': TEAL, 'stroke': BG}, 'l-init': {'fill': GREY}, 'r4': {'fill': RED},
          'curve': {'o': 1, 'stroke': YELLOW}}
    for i in range(1, len(losses)):
        s2[f'pt-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s2['r2'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Each Newton step solves the reweighted system with Armijo line search, lowering J in {n_steps} accepted updates.',
                 f'每步 Newton 更新求解重加权方程并做 Armijo 线搜索，经 {n_steps} 次接受更新使 J 下降。'), s2)

    # Step 3: Gradient stop at positive loss 1.615615
    s3 = {'curve': {'stroke': TEAL}, 'r2': {'fill': WHITE},
          'fin-l': {'o': 1}, 'l-fin': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(1, len(losses)):
        s3[f'pt-{i}'] = {'fill': TEAL, 'stroke': BG}
    s3[f'pt-{n_steps}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'At step {n_steps}, max|∇| prints {model["gradient"]:.1f} (stop = "{model["stop"]}") with positive loss {losses[-1]:.6f}: a distribution need not put mass 1 on its mean.',
                 f'第 {n_steps} 步最大梯度打印为 {model["gradient"]:.1f}（stop = "{model["stop"]}"），损失仍为正值 {losses[-1]:.6f}：分布不必把全部概率放在均值上。'), s3)

    # Step 4: Takeaway — solver diagnostics != statistical proof
    sc.change(bi('Neither convergence nor a tiny gradient confirms independent Poisson counts, or guarantees a finite MLE when a setting has only zeros.',
                 '收敛或极小梯度都不能确认现实事件是独立泊松抽样，某设置全零时也不能保证有限 MLE 存在。'), {
        f'pt-{n_steps}': {'fill': TEAL, 'stroke': BG},
        'l-fin': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r3': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('poisson-exposure-offset', scene_poisson_exposure_offset),
                 ('newton-irls-convergence', scene_newton_irls_convergence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
