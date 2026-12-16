import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kalman-filter')
m0, P0 = ns['m0'], ns['P0']
mp, Pp = ns['mp'], ns['Pp']
mu, Pu = ns['mu'], ns['Pu']
Kg = ns['Kg']
r_var = float(ns['r'])
y1 = 2.0

x0_m, v0_m, p0_v = float(m0[0]), float(m0[1]), float(P0[0, 0])
xp_m, vp_m, pp_v = float(mp[0]), float(mp[1]), float(Pp[0, 0])
xu_m, vu_m, pu_v = float(mu[0]), float(mu[1]), float(Pu[0, 0])

xs_grid = np.linspace(-2.5, 4.5, 85)


def gauss(xs, mean, var):
    return np.exp(-0.5 * (xs - mean) ** 2 / var) / np.sqrt(2 * np.pi * var)


g0 = gauss(xs_grid, x0_m, p0_v)
gp = gauss(xs_grid, xp_m, pp_v)
gy = gauss(xs_grid, y1, r_var)
gu = gauss(xs_grid, xu_m, pu_v)

OUT = R / 'public' / 'anim' / 'kalman-filter'
dims = {}


def scene_kalman_predict_compare_correct():
    sc = Scene(bi('Predict, compare with sensor, then correct',
                  '卡尔曼滤波：先预测，再比对传感器，最后校正'), h=312)

    ax = Axes(sc, 'ax', x=50, y=28, w=320, h=144,
              xlim=(-2.5, 4.5), ylim=(0, 0.54),
              xticks=[-2, 0, 2, 4], yticks=[0, 0.25, 0.5],
              xlabel=bi('position', '位置'),
              ylabel=bi('density', '概率密度'), shown=False)

    # Prior / predicted / updated Gaussian curve (morphs in place from g0 -> gp -> dimmed gp)
    sc.polyline('c-bel', ax.pts(xs_grid, g0), stroke=BLUE, width=2.5, o=0)
    # Sensor likelihood bell curve at y1 = 2.0
    sc.polyline('c-sen', ax.pts(xs_grid, gy), stroke=PURPLE, width=2.3, dash='4 3', o=0)
    # Updated fused posterior Gaussian at 1.6774
    sc.polyline('c-upd', ax.pts(xs_grid, gu), stroke=TEAL, width=2.7, o=0)

    # Mean vertical ticks
    sc.line('m-bel', ax.X(x0_m), ax.Y(0), ax.X(x0_m), ax.Y(float(g0.max())), stroke=BLUE, width=1.6, dash='3 3', o=0)
    sc.line('m-sen', ax.X(y1), ax.Y(0), ax.X(y1), ax.Y(float(gy.max())), stroke=PURPLE, width=1.6, dash='3 3', o=0)
    sc.line('m-upd', ax.X(xu_m), ax.Y(0), ax.X(xu_m), ax.Y(float(gu.max())), stroke=TEAL, width=1.8, o=0)

    # Clean labels in open spaces of the plot
    sc.text('l-bel', ax.X(-1.35), ax.Y(0.42),
            bi(f'start {x0_m:.0f} (var {p0_v:.0f})', f'初始 {x0_m:.0f}（方差 {p0_v:.0f}）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('l-sen', ax.X(3.35), ax.Y(0.39),
            bi(f'sensor {y1:.1f}', f'测量 {y1:.1f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('l-upd', ax.X(xu_m) + 10, ax.Y(0.50),
            f'{xu_m:.4f}', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Unmeasured velocity bar card below axes (y = 216..252)
    vx0, vscale = 136.0, 120.0  # speed 1.0 -> 120 px, 1.371 -> 164.5 px
    sc.rect('v-card', 12, 214, 376, 40, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('v-lbl', 126, 239, bi('Hidden speed:', '隐含速度：'),
            size=13, color=GREY, anchor='end', weight=700, o=0)
    sc.rect('v-bar', vx0, 226, v0_m * vscale, 16, fill=BLUE, rx=3, o=0)
    sc.text('v-val', vx0 + v0_m * vscale + 8, 239, f'{v0_m:.3f}',
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 266, 376, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 288,
            bi('Precision-weighted fusion beats motion or sensor alone',
               '按不确定性加权融合，结果比单靠运动或单靠传感器更准'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Prior N(0, 1) with speed 1.000
    s1 = ax.show(1)
    s1.update({
        'c-bel': {'o': 1, 'stroke': YELLOW},
        'm-bel': {'o': 1, 'stroke': YELLOW},
        'l-bel': {'o': 1, 'fill': YELLOW},
        'v-card': {'o': 1}, 'v-lbl': {'o': 1},
        'v-bar': {'o': 1, 'fill': BLUE}, 'v-val': {'o': 1},
    })
    sc.change(bi(f'Start at position {x0_m:.0f} (variance {p0_v:.0f}) moving right at speed {v0_m:.0f}: one bell curve holds guess and spread.',
                 f'从位置 {x0_m:.0f}（方差 {p0_v:.0f}）、速度 {v0_m:.0f} 出发：一条钟形曲线同时表示猜测值与不确定度。'), s1)

    # Step 2: Predict -> shifts to 1.0 and widens variance to 2.1
    sc.change(bi(f'Predict ahead: motion shifts the curve to {xp_m:.1f}, while process noise widens its variance to {pp_v:.1f}.',
                 f'向前预测一步：运动把曲线推到位置 {xp_m:.1f}，过程噪声使方差扩大为 {pp_v:.1f}。'), {
        'c-bel': {'points': pts_str(ax.pts(xs_grid, gp)), 'stroke': YELLOW},
        'm-bel': {'x1': ax.X(xp_m), 'x2': ax.X(xp_m), 'y2': ax.Y(float(gp.max())), 'stroke': YELLOW},
        'l-bel': {'x': ax.X(-0.95), 'y': ax.Y(0.32),
                  'text': bi(f'pred {xp_m:.1f} (var {pp_v:.1f})', f'预测 {xp_m:.1f}（方差 {pp_v:.1f}）'),
                  'fill': YELLOW},
    })

    # Step 3: Sensor measurement y1 = 2.0 (variance 1.0) arrives
    sc.change(bi(f'A sensor reads position {y1:.1f} with variance {r_var:.1f}—narrower than our prediction, giving surprise {y1 - xp_m:.1f}.',
                 f'传感器测得位置 {y1:.1f}（方差 {r_var:.1f}），比预测曲线更窄，带来 {y1 - xp_m:.1f} 的新息偏差。'), {
        'c-bel': {'stroke': BLUE}, 'm-bel': {'stroke': BLUE}, 'l-bel': {'fill': BLUE},
        'c-sen': {'o': 1, 'stroke': YELLOW}, 'm-sen': {'o': 1, 'stroke': YELLOW},
        'l-sen': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Kalman update -> sharper curve at 1.6774 (var 0.6774) and speed nudged to 1.371!
    sc.change(bi(f'Kalman gain fuses them into a sharper curve at {xu_m:.4f} (variance {pu_v:.4f}) and nudges speed to {vu_m:.3f}.',
                 f'卡尔曼增益将两者融合成更尖锐的 {xu_m:.4f}（方差 {pu_v:.4f}），还顺带把速度修正为 {vu_m:.3f}。'), {
        'c-sen': {'stroke': PURPLE}, 'm-sen': {'stroke': PURPLE}, 'l-sen': {'fill': PURPLE},
        'c-upd': {'o': 1, 'stroke': YELLOW}, 'm-upd': {'o': 1, 'stroke': YELLOW},
        'l-upd': {'o': 1, 'fill': YELLOW},
        'v-bar': {'width': vu_m * vscale, 'fill': YELLOW},
        'v-val': {'x': vx0 + vu_m * vscale + 8, 'text': f'{vu_m:.3f} ✓', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Predict, compare, correct: weighting by precision yields a sharper estimate than motion or sensor alone.',
                 '预测、比较、校正：按精度加权融合，得到的估计比单靠运动模型或单靠传感器都更准。'), {
        'c-upd': {'stroke': TEAL}, 'm-upd': {'stroke': TEAL}, 'l-upd': {'fill': TEAL},
        'v-bar': {'fill': TEAL}, 'v-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['kalman-predict-compare-correct'] = scene_kalman_predict_compare_correct().write(
    OUT, 'kalman-predict-compare-correct'
)
print(json.dumps(dims))
