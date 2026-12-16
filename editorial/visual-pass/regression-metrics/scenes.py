import json, math, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('regression-metrics')
ys = ns['ys']

c_mean = float(ys.mean())
c_med = float(np.median(ys))
c_ape = float(np.exp(-0.75 ** 2))

assert round(c_mean, 3) == 1.327 and round(c_med, 3) == 1.002 and round(c_ape, 3) == 0.570


def lognorm_pdf(v, sigma=0.75):
    if v <= 1e-6:
        return 0.0
    return math.exp(-(math.log(v) ** 2) / (2 * sigma * sigma)) / (v * sigma * math.sqrt(2 * math.pi))


OUT = R / 'public' / 'anim' / 'regression-metrics'
dims = {}


def scene_skewed_loss_targets():
    sc = Scene(bi('Each error metric rewards a different forecast',
                  '不同误差指标奖励不同的预测值'), h=290)

    ax = Axes(sc, 'ax', x=48, y=38, w=324, h=140,
              xlim=(0.0, 3.0), ylim=(0.0, 1.0),
              xticks=[0, 1, 2, 3], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('Outcome value', '实际结果值'), shown=False)

    xs_all = [round(0.02 + i * 0.04, 3) for i in range(75)]
    ys_all = [lognorm_pdf(v) for v in xs_all]

    # Shaded right tail (x >= 1.5)
    xs_tail = [v for v in xs_all if v >= 1.5]
    pts_tail = [(ax.X(xs_tail[0]), ax.Y(0.0))] + ax.pts(xs_tail, [lognorm_pdf(v) for v in xs_tail]) + [(ax.X(xs_tail[-1]), ax.Y(0.0))]
    d_tail = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_tail) + ' Z'
    sc.path('tail-fill', d_tail, color='none', sw=0, fill=YELLOW, fill_opacity=0.22, o=0)

    sc.polyline('pdf-ln', ax.pts(xs_all, ys_all), color=BLUE, sw=2.4, o=0)

    # Three optimal constant forecasts on the skewed distribution
    for key, cv, col in [('mean', c_mean, PURPLE), ('med', c_med, TEAL), ('ape', c_ape, RED)]:
        yv = lognorm_pdf(cv)
        sc.line(f'v-{key}', ax.X(cv), ax.Y(0.0), ax.X(cv), ax.Y(yv), color=col, sw=2.0, dash='3 3', o=0)
        sc.circle(f'p-{key}', ax.X(cv), ax.Y(yv), 4.6, fill=col, o=0)

    # Open upper-right legend / callouts (x >= 200, y <= 118, well above tail curve which is < 0.25 -> Y > 143)
    sc.circle('d-mean', 202, 54, 4.2, fill=PURPLE, o=0)
    sc.text('t-mean', 213, 58,
            bi(f'RMSE → mean {c_mean:.2f}', f'RMSE → 均值 {c_mean:.2f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    sc.circle('d-med', 202, 82, 4.2, fill=TEAL, o=0)
    sc.text('t-med', 213, 86,
            bi(f'MAE → median {c_med:.2f}', f'MAE → 中位数 {c_med:.2f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.circle('d-ape', 202, 110, 4.2, fill=RED, o=0)
    sc.text('t-ape', 213, 114,
            bi(f'MAPE → low {c_ape:.2f} ✗', f'MAPE → 偏低 {c_ape:.2f} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Pick the metric that rewards the target you need',
               '你需要均值、中位数还是分位数，就选对应的指标'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Skewed outcome curve with long right tail
    s1 = ax.show(1)
    s1.update({
        'pdf-ln': {'o': 1},
        'tail-fill': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this made-up example, daily sales are right-skewed: most days sit near 1, while rare spikes stretch a long right tail.',
                 '虚构例子：每日销量右偏，大多数日子在 1 附近，偶发的高峰在右侧拖出长尾。'), s1)

    # Step 2: RMSE / squared error pulls right to the Mean (1.33)
    sc.change(bi(f'Squaring errors (RMSE) punishes big misses on spike days heavily, pulling the winning forecast right to the mean, {c_mean:.2f}.',
                 f'平方误差（RMSE）重罚高峰日的大失误，把最优预测向右拉到均值 {c_mean:.2f}。'), {
        'tail-fill': {'fill': BLUE},
        'v-mean': {'o': 1, 'stroke': YELLOW}, 'p-mean': {'o': 1, 'fill': YELLOW},
        'd-mean': {'o': 1, 'fill': YELLOW}, 't-mean': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: MAE / absolute error lands on the Median (1.00)
    sc.change(bi(f'Absolute error (MAE) weighs every unit miss equally, so the winning forecast sits at the median, {c_med:.2f}.',
                 f'绝对误差（MAE）对每单位偏差一视同仁，最优预测落在正中间的中位数 {c_med:.2f}。'), {
        'v-mean': {'stroke': PURPLE}, 'p-mean': {'fill': PURPLE},
        'd-mean': {'fill': PURPLE}, 't-mean': {'fill': PURPLE},
        'v-med': {'o': 1, 'stroke': YELLOW}, 'p-med': {'o': 1, 'fill': YELLOW},
        'd-med': {'o': 1, 'fill': YELLOW}, 't-med': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: MAPE / percentage error divides by y -> pulls left to 0.57
    sc.change(bi(f'Percentage error (MAPE) divides by actual demand, overweighting small days and rewarding a low under-forecast of {c_ape:.2f}.',
                 f'百分比误差（MAPE）除以实际值，放大了低销量日的权重，反而奖励 {c_ape:.2f} 的偏低预测。'), {
        'v-med': {'stroke': TEAL}, 'p-med': {'fill': TEAL},
        'd-med': {'fill': TEAL}, 't-med': {'fill': TEAL},
        'v-ape': {'o': 1, 'stroke': YELLOW}, 'p-ape': {'o': 1, 'fill': YELLOW},
        'd-ape': {'o': 1, 'fill': YELLOW}, 't-ape': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Every error metric quietly asks for a different number—decide what target you need first, then score with its matching rule.',
                 '每种误差指标都在悄悄索要不同的数字——先定业务目标，再用与之匹配的规则打分。'), {
        'v-ape': {'stroke': RED}, 'p-ape': {'fill': RED},
        'd-ape': {'fill': RED}, 't-ape': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('skewed-loss-targets', scene_skewed_loss_targets)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
