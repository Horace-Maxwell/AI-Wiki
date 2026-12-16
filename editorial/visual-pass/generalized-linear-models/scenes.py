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
    sc = Scene(bi('Separating hourly rates from watch time',
                  '把每小时发生率与观察时长分开'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=176, h=148,
              xlim=(0.0, 3.3), ylim=(0.0, 10.2),
              xticks=[0, 1, 2, 3], yticks=[0, 3, 6, 9],
              xlabel=bi('watch time (hours)', '观察时长（小时）'),
              ylabel=bi('expected count', '预期次数'), shown=False)

    # Rays mu = e * rate0 (x=0) and mu = e * rate1 (x=1)
    sc.line('ray0', ax.X(0.0), ax.Y(0.0), ax.X(3.2), ax.Y(3.2 * rate0), color=BLUE, sw=2.2, o=0)
    sc.line('ray1', ax.X(0.0), ax.Y(0.0), ax.X(3.2), ax.Y(3.2 * rate1), color=TEAL, sw=2.2, o=0)

    # Clear-space curve labels away from both lines
    sc.text('lbl0', ax.X(3.25), ax.Y(1.4), bi(f'mode 0 ({rate0:.0f}/h)', f'模式 0（{rate0:.0f}/时）'),
            size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('lbl1', ax.X(0.25), ax.Y(8.6), bi(f'mode 1 ({rate1:.0f}/h)', f'模式 1（{rate1:.0f}/时）'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Observed data points
    for idx, (x, y, e) in enumerate(data):
        col = BLUE if x == 0 else TEAL
        sc.circle(f'pt-{idx}', ax.X(e), ax.Y(y), r=4.6, fill=col, stroke=col, o=0)

    # Predicted two-hour marker at e=2 for setting 1 (2, 6)
    sc.circle('p21', ax.X(2.0), ax.Y(cnt2_1), r=4.8, fill=YELLOW, stroke=WHITE, sw=1.2, o=0)

    # Right summary card
    sc.rect('card', 236, 50, 152, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 70, bi('Fitted rate model', '拟合发生率模型'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 96, bi(f'base log-rate {b0:.3f}', f'基准对数率 {b0:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 120, bi(f'log-rate jump {b1:.3f}', f'对数率差 {b1:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 146, bi(f'rates: {rate0:.0f} & {rate1:.0f}/h', f'发生率：{rate0:.0f} 与 {rate1:.0f}/时'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 172, bi(f'rate ratio: {rate_ratio:.1f}×', f'发生率比：{rate_ratio:.1f} 倍'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Counts scale with watch time; means ≠ guarantees',
               '预期次数随观察时长成比例变化；均值不等于必然结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Raw observations in two settings with different exposures
    s1 = ax.show(1)
    for idx in range(len(data)):
        s1[f'pt-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Made-up example: raw event counts in two scanner modes span 1, 2, and 3 hours, mixing each mode’s hourly rate with how long we watched.',
                 '虚构例子：两种扫描模式下的原始次数横跨 1、2、3 小时，把模式本身的发生率与观察时长混在了一起。'), s1)

    # Step 2: Known watch-time multiplier separates hourly rates
    s2 = {'ray0': {'o': 1, 'stroke': YELLOW}, 'ray1': {'o': 1, 'stroke': YELLOW},
          'lbl0': {'o': 1}, 'lbl1': {'o': 1},
          'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for idx, (x, _, _) in enumerate(data):
        s2[f'pt-{idx}'] = {'stroke': BLUE if x == 0 else TEAL}
    sc.change(bi(f'Treating watch time as a known multiplier separates the hourly rates into {rate0:.0f} and {rate1:.0f} events per hour (base log-rate {b0:.3f}, jump {b1:.3f}).',
                 f'把观察时长作为已知比例倍数后，可分出每小时 {rate0:.0f} 次与 {rate1:.0f} 次的发生率（基准对数率 {b0:.3f}，差值 {b1:.3f}）。'), s2)

    # Step 3: Two-hour prediction and rate ratio
    sc.change(bi(f'At two hours, expected counts double to {cnt2_0:.0f} and {cnt2_1:.0f}; their {rate_ratio:.1f}× ratio compares hourly rates at equal time, not probabilities or causes.',
                 f'观察两小时时预期次数翻倍为 {cnt2_0:.0f} 和 {cnt2_1:.0f}；同时长下的 {rate_ratio:.1f} 倍只是发生率之比，不是概率或因果效应。'), {
        'ray0': {'stroke': BLUE}, 'ray1': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'pt-1': {'fill': YELLOW, 'stroke': YELLOW},
        'p21': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Unlike fitting a line to log counts, this count model handles zero events directly, and a fitted mean never guarantees the next count.',
                 '不同于对次数取对数做直线回归，该泊松计数模型可直接处理零次事件；拟合均值也不保证下次观测恰好等于它。'), {
        'pt-1': {'fill': BLUE, 'stroke': BLUE},
        'p21': {'fill': TEAL, 'stroke': WHITE},
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_newton_irls_convergence():
    sc = Scene(bi('Solver success does not prove the model',
                  '求解器收敛不代表统计假设成立'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=174, h=148,
              xlim=(-0.3, n_steps + 0.4), ylim=(1.55, 1.80),
              xticks=[0, 1, 2, 3, 4], yticks=[1.6, 1.7, 1.8],
              xlabel=bi('accepted step', '接受的更新步数'),
              ylabel=bi('average loss', '平均损失'), shown=False)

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
    sc.rect('card', 236, 50, 152, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 70, bi('Solver diagnostics', '求解器诊断记录'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 96, bi('stop: tiny slope', '停止：斜率达标'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 120, bi(f'accepted steps: {n_steps}', f'接受步数：{n_steps}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 146, bi(f'max slope: {model["gradient"]:.1f}', f'最大斜率：{model["gradient"]:.1f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 172, bi('0 steps: limit hit', '零步上限：步数用尽'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Tiny solver slope ≠ proof of Poisson assumption',
               '求解器斜率达标不等于验证了独立泊松统计假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial constant-rate model at step 0
    s1 = ax.show(1)
    s1.update({'pt-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'l-init': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up example, starting from a single shared rate gives average loss {losses[0]:.4f}; with no updates allowed it hits the step limit.',
                 f'在这个虚构例子里，从共用单一发生率出发的平均损失为 {losses[0]:.4f}；若只允许 0 步更新，会报告步数上限已满。'), s1)

    # Step 2: Reweighted curved-loss steps with line search
    s2 = {'pt-0': {'fill': TEAL, 'stroke': BG}, 'l-init': {'fill': GREY}, 'r4': {'fill': RED},
          'curve': {'o': 1, 'stroke': YELLOW}}
    for i in range(1, len(losses)):
        s2[f'pt-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s2['r2'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Each accepted update reweights the data and checks that loss drops; this small example needed {n_steps} steps.',
                 f'每次接受的更新都会重新加权数据，并检查损失确实下降；这个小例子用了 {n_steps} 步。'), s2)

    # Step 3: Gradient stop at positive loss 1.6156
    s3 = {'curve': {'stroke': TEAL}, 'r2': {'fill': WHITE},
          'fin-l': {'o': 1}, 'l-fin': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(1, len(losses)):
        s3[f'pt-{i}'] = {'fill': TEAL, 'stroke': BG}
    s3[f'pt-{n_steps}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'At step {n_steps}, the largest slope reaches {model["gradient"]:.1f} while loss stays positive ({losses[-1]:.4f}), because random counts spread around their mean.',
                 f'第 {n_steps} 步时最大斜率降至 {model["gradient"]:.1f}，损失仍为正值 {losses[-1]:.4f}，因为随机计数不会把全部概率集中于均值。'), s3)

    # Step 4: Takeaway — solver diagnostics != statistical proof
    sc.change(bi('Reaching zero slope is only a solver check: it does not prove real counts are independent Poisson or ensure finite fits on all-zero groups.',
                 '斜率归零只是数值求解诊断：既不能证明现实事件服从独立泊松分布，也不能保证全零分组下存在有限解。'), {
        f'pt-{n_steps}': {'fill': TEAL, 'stroke': BG},
        'l-fin': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r3': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('poisson-exposure-offset', scene_poisson_exposure_offset),
                 ('newton-irls-convergence', scene_newton_irls_convergence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
