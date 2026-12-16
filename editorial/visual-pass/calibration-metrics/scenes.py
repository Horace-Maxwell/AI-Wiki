import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('calibration-metrics')
y = ns['y']
models = ns['models']
bins_equal_width = ns['bins_equal_width']
ece_mce = ns['ece_mce']

p_hon = models['honest']
p_ovr = models['overconfident']
p_con = models['constant']

ece_hon, _ = ece_mce(p_hon, y, bins_equal_width(p_hon, 10), 10)
ece_ovr, _ = ece_mce(p_ovr, y, bins_equal_width(p_ovr, 10), 10)
ece_con, _ = ece_mce(p_con, y, bins_equal_width(p_con, 10), 10)

bs_hon = float(np.mean((p_hon - y) ** 2))
bs_ovr = float(np.mean((p_ovr - y) ** 2))
bs_con = float(np.mean((p_con - y) ** 2))
base_rate = float(y.mean())


def bin_curve(p):
    idx = bins_equal_width(p, 10)
    xs, ys = [], []
    for k in range(10):
        sel = idx == k
        if sel.any():
            xs.append(float(p[sel].mean()))
            ys.append(float(y[sel].mean()))
    return xs, ys


hx, hy = bin_curve(p_hon)
ox, oy = bin_curve(p_ovr)

hi_pred_pct = int(round(ox[-1] * 100))
hi_obs_pct = int(round(oy[-1] * 100))
base_pct = int(round(base_rate * 100))

OUT = R / 'public' / 'anim' / 'calibration-metrics'
dims = {}


def scene_reliability_and_brier():
    sc = Scene(bi('Honest probabilities vs useless guesses',
                  '诚实的概率与无用的猜测'), h=294)

    ax = Axes(sc, 'ax', x=42, y=26, w=152, h=152,
              xlim=(0.0, 1.0), ylim=(0.0, 1.0),
              xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('Predicted chance', '预测概率'), equal=True, shown=False)

    # Diagonal of perfect calibration
    sc.line('diag', ax.X(0.0), ax.Y(0.0), ax.X(1.0), ax.Y(1.0),
            color=GREY, sw=1.4, dash='4 3', o=0)

    # Reliability curves
    sc.polyline('ln-hon', ax.pts(hx, hy), color=TEAL, sw=2.4, o=0)
    sc.polyline('ln-ovr', ax.pts(ox, oy), color=RED, sw=2.4, o=0)
    sc.circle('p-con', ax.X(base_rate), ax.Y(base_rate), 5.6, fill=PURPLE, o=0)

    # Right-side model cards (x = 208..384, completely outside plot)
    cards = [
        ('hon', 30, TEAL,
         bi('Honest ✓', '诚实模型 ✓'),
         bi(f'Gap {ece_hon:.3f} | Brier {bs_hon:.3f}', f'偏差 {ece_hon:.3f} | Brier {bs_hon:.3f}')),
        ('ovr', 88, RED,
         bi('Overconfident ✗', '过度自信 ✗'),
         bi(f'Gap {ece_ovr:.3f} | Brier {bs_ovr:.3f}', f'偏差 {ece_ovr:.3f} | Brier {bs_ovr:.3f}')),
        ('con', 146, PURPLE,
         bi('Always 51% ✗', '恒报 51% ✗'),
         bi(f'Gap {ece_con:.3f} | Brier {bs_con:.3f}', f'偏差 {ece_con:.3f} | Brier {bs_con:.3f}')),
    ]
    for key, cy, col, t1, t2 in cards:
        sc.rect(f'c-{key}', 208, cy, 174, 48, fill='#162136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'ct1-{key}', 295, cy + 19, t1, size=13, color=col, weight=700, o=0)
        sc.text(f'ct2-{key}', 295, cy + 39, t2, size=13, color=GREY, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 246, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('Pair calibration gap with a proper score',
               '看概率准不准，还要配 Brier 等区分度评分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Honest model tracks the 45-degree diagonal
    s1 = ax.show(1)
    s1.update({
        'diag': {'o': 1},
        'ln-hon': {'o': 1, 'stroke': YELLOW},
        'c-hon': {'o': 1, 'stroke': YELLOW},
        'ct1-hon': {'o': 1, 'fill': YELLOW},
        'ct2-hon': {'o': 1},
    })
    sc.change(bi(f'On a reliability diagram of synthetic data, an honest model hugs the diagonal: predicted chances match real rates (gap {ece_hon:.3f}).',
                 f'在这份合成数据的可靠性图上，诚实模型紧贴对角线：报出的概率与真实发生率吻合（偏差 {ece_hon:.3f}）。'), s1)

    # Step 2: Overconfident model bends off the diagonal
    sc.change(bi(f'An overconfident model bends off the line—saying {hi_pred_pct}% when the event happens {hi_obs_pct}% of the time (gap {ece_ovr:.3f}).',
                 f'过度自信的模型偏离对角线：报出 {hi_pred_pct}% 时实际只发生 {hi_obs_pct}%（偏差 {ece_ovr:.3f}）。'), {
        'ln-hon': {'stroke': TEAL}, 'c-hon': {'stroke': DIM}, 'ct1-hon': {'fill': TEAL},
        'ln-ovr': {'o': 1, 'stroke': YELLOW},
        'c-ovr': {'o': 1, 'stroke': YELLOW},
        'ct1-ovr': {'o': 1, 'fill': YELLOW},
        'ct2-ovr': {'o': 1},
    })

    # Step 3: Constant base-rate guesser gets 0.000 calibration gap!
    sc.change(bi(f'Predicting {base_pct}% every single day lands right on the diagonal with {ece_con:.3f} calibration gap, yet tells no cases apart.',
                 f'每天都报 {base_pct}% 的常数预测恰好落在对角线上，校准偏差为 {ece_con:.3f}，却毫无区分能力。'), {
        'ln-ovr': {'stroke': RED}, 'c-ovr': {'stroke': DIM}, 'ct1-ovr': {'fill': RED},
        'p-con': {'o': 1, 'fill': YELLOW},
        'c-con': {'o': 1, 'stroke': YELLOW},
        'ct1-con': {'o': 1, 'fill': YELLOW},
        'ct2-con': {'o': 1},
    })

    # Step 4: Brier score exposes both flaws (0.177 < 0.197 < 0.250)
    sc.change(bi(f'The Brier score checks both honesty and sharpness: lower is better, ranking honest ({bs_hon:.3f}) far ahead of constant ({bs_con:.3f}).',
                 f'Brier 分数同时检验诚实度与分辨力（越低越好）：诚实模型（{bs_hon:.3f}）远优于常数猜测（{bs_con:.3f}）。'), {
        'p-con': {'fill': PURPLE}, 'c-con': {'stroke': DIM}, 'ct1-con': {'fill': PURPLE},
        'ct2-hon': {'fill': YELLOW},
        'ct2-ovr': {'fill': YELLOW},
        'ct2-con': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Calibration error alone can be gamed by a dull average; always report a proper score like Brier or log loss beside it.',
                 '单看校准误差会被平庸的常数预测钻空子；应始终同时报告 Brier 分数或对数损失。'), {
        'ct2-hon': {'fill': TEAL},
        'ct2-ovr': {'fill': GREY},
        'ct2-con': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('reliability-and-brier', scene_reliability_and_brier)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
