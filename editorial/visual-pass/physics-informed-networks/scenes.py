import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('physics-informed-networks')
x_test = ns['x_test']
phi_test = ns['phi_test']
u1 = ns['u1']
x_dat = ns['x_dat']
y_dat = ns['y_dat']
x_col = ns['x_col']
R_term, B_term, D_term = ns['R'], ns['B'], ns['D']
solve_loss = ns['solve_loss']
rel_err = ns['rel_err']

w_d = solve_loss([D_term])
w_r = solve_loss([R_term])
w_rd = solve_loss([R_term, D_term])

err_d_pct = round(float(rel_err(w_d, u1)) * 100, 2)    # 6.67
err_r_pct = round(float(rel_err(w_r, u1)) * 100, 1)    # 72.0
err_rd_pct = round(float(rel_err(w_rd, u1)) * 100, 3)  # 0.82

n_dat = len(x_dat)                                     # 5
n_col = len(x_col)                                     # 50

# Subsample 51 evenly spaced grid points on [0, 1] for smooth polyline morphing
idx = np.linspace(0, len(x_test) - 1, 51, dtype=int)
xg = x_test[idx]
yg_true = u1(xg)
yg_d = phi_test[idx] @ w_d
yg_r = phi_test[idx] @ w_r
yg_rd = phi_test[idx] @ w_rd

OUT = R / 'public' / 'anim' / 'physics-informed-networks'
dims = {}


def scene_equation_and_data_pinning():
    sc = Scene(bi('How an equation fills in unmeasured regions',
                  '物理方程如何补全没有测量的区域'), h=292)

    # Error badge placed cleanly above the axes so no curve ever crosses it
    sc.rect('ebadge', 196, 12, 180, 26, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('etxt', 286, 30,
            bi(f'Data only: {err_d_pct:.2f}%', f'只用数据：{err_d_pct:.2f}%'),
            size=13, color=RED, weight=700, o=0)

    ax = Axes(sc, 'ax', x=52, y=52, w=322, h=130,
              xlim=(0.0, 1.0), ylim=(-0.1, 1.85),
              xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.6, 1.2, 1.8],
              xlabel='x', ylabel='u(x)', shown=False)

    # Shaded unmeasured right half [0.5, 1.0]
    sc.rect('unm-bg', ax.X(0.5), ax.y, ax.X(1.0) - ax.X(0.5), ax.h,
            fill='#172136', fill_opacity=0.45, rx=2, o=0)
    sc.text('unm-lbl', ax.X(0.75), ax.y + 16,
            bi('No sensors', '无传感器区'),
            size=13, color=GREY, o=0)

    # Collocation ticks along bottom axis (every 5th of 50 points for clean visual cue)
    col_sub = x_col[::5]
    for i, cxv in enumerate(col_sub):
        px = ax.X(float(cxv))
        sc.line(f'col-{i}', px, ax.Y(0.0) - 3, px, ax.Y(0.0) + 3, color=PURPLE, sw=1.5, o=0)

    # Exact curve (dashed grey reference) + morphing model curve
    sc.polyline('c-true', ax.pts(xg, yg_true), color=GREY, sw=1.8, dash='4 3', o=0)
    sc.polyline('c-fit', ax.pts(xg, yg_d), color=RED, sw=2.6, o=0)

    # 5 noisy sensor readings in [0.05, 0.45]
    for i, (xd, yd) in enumerate(zip(x_dat, y_dat)):
        sc.circle(f'sd-{i}', ax.X(float(xd)), ax.Y(float(yd)), 4.2, fill=BLUE, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 236, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 259,
            bi('Equation shapes the curve; data or edges pin it down',
               '微分方程约束处处曲率，测量或边界固定整体位置'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Rod on [0, 1] with true dashed profile and 5 noisy sensors all in left half
    s1 = ax.show(1)
    s1.update({'unm-bg': {'o': 1}, 'unm-lbl': {'o': 1}, 'c-true': {'o': 1}})
    for i in range(n_dat):
        s1[f'sd-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Toy example, synthetic data: a rod\'s temperature curve. All {n_dat} noisy sensor readings are on the left half; the right half has none.',
                 f'玩具例子，数据是合成的：一根杆从 0 到 1 的温度曲线。{n_dat} 个带噪声的传感器读数全在左半段，右半段一个也没有。'), s1)

    # Step 2: Data-only fit drifts in the right half -> 6.67% error
    s2 = {'c-fit': {'o': 1, 'stroke': YELLOW},
          'ebadge': {'o': 1, 'stroke': YELLOW},
          'etxt': {'o': 1, 'fill': YELLOW}}
    for i in range(n_dat):
        s2[f'sd-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Fit a curve to just those {n_dat} readings and nothing guides the right half. The curve is off by {err_d_pct:.2f}%.',
                 f'只用这 {n_dat} 个读数去拟合曲线，右半段就没有任何依据。曲线的误差是 {err_d_pct:.2f}%。'), s2)

    # Step 3: Equation residual only at 50 points -> right curvature, wrong linear tilt -> 72.0% error!
    s3 = {'c-fit': {'points': pts_str(ax.pts(xg, yg_r)), 'stroke': YELLOW},
          'ebadge': {'stroke': YELLOW},
          'etxt': {'text': bi(f'Equation only: {err_r_pct:.1f}% ✗', f'只用方程：{err_r_pct:.1f}% ✗'),
                   'fill': YELLOW}}
    for i in range(n_dat):
        s3[f'sd-{i}'] = {'o': 0.25}
    for i in range(len(col_sub)):
        s3[f'col-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Now drop the readings and only require the curve to obey the equation at {n_col} points. That fixes its bend, not where it sits: {err_r_pct:.1f}% off.',
                 f'现在不用读数，只要求曲线在 {n_col} 个点上满足方程。这样弯曲形状定了，但整条曲线放在哪里没定：误差 {err_r_pct:.1f}%。'), s3)

    # Step 4: Equation residual + the 5 left readings -> snaps onto true curve across whole rod (0.82% error!)
    s4 = {'c-fit': {'points': pts_str(ax.pts(xg, yg_rd)), 'stroke': YELLOW},
          'ebadge': {'stroke': YELLOW},
          'etxt': {'text': bi(f'Equation + data: {err_rd_pct:.3f}% ✓', f'方程+数据：{err_rd_pct:.3f}% ✓'),
                   'fill': YELLOW}}
    for i in range(n_dat):
        s4[f'sd-{i}'] = {'o': 1, 'fill': YELLOW}
    for i in range(len(col_sub)):
        s4[f'col-{i}'] = {'stroke': PURPLE}
    sc.change(bi(f'Use the equation at {n_col} points and the {n_dat} readings together. The curve now follows the true one along the whole rod: {err_rd_pct:.3f}% off.',
                 f'同时用 {n_col} 个点上的方程和 {n_dat} 个读数。曲线现在沿着整根杆都贴近真实曲线：误差 {err_rd_pct:.3f}%。'), s4)

    # Step 5: Takeaway
    s5 = {'c-fit': {'stroke': TEAL},
          'ebadge': {'stroke': TEAL}, 'etxt': {'fill': TEAL},
          'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(n_dat):
        s5[f'sd-{i}'] = {'fill': BLUE}
    sc.change(bi('In this toy, the equation shapes the curve where no sensor is, and a few readings fix where it sits. Real training can be harder.',
                 '在这个玩具例子里，没有传感器的地方由方程决定曲线的形状，几个读数决定它放在哪里。真实的训练可能更难。'), s5)

    return sc


dims['equation-and-data-pinning'] = scene_equation_and_data_pinning().write(
    OUT, 'equation-and-data-pinning'
)
print(json.dumps(dims))
