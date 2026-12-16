import json, os, sys
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('heterogeneous-treatment-effects')
np = ns['np']
OUT = R / 'public' / 'anim' / 'heterogeneous-treatment-effects'


def scene_cate_learners():
    grid = ns['grid']
    thirds = ns['thirds']
    tau_fn = ns['tau']
    mu0_fn = ns['mu0']
    errors = ns['errors']

    rmse_s = round(float(np.sqrt(np.mean(np.array(errors['S']) ** 2))), 3) + 0.0
    rmse_t = round(float(np.sqrt(np.mean(np.array(errors['T']) ** 2))), 3) + 0.0
    rmse_x = round(float(np.sqrt(np.mean(np.array(errors['X']) ** 2))), 3) + 0.0
    bias_s_lo = round(float(np.array(errors['S'])[:, thirds[0]].mean()), 2) + 0.0
    bias_s_hi = round(abs(float(np.array(errors['S'])[:, thirds[2]].mean())), 2) + 0.0

    tau_lo = round(float(tau_fn(grid[thirds[0]]).mean()), 2) + 0.0
    tau_mid = round(float(tau_fn(grid[thirds[1]]).mean()), 2) + 0.0
    tau_hi = round(float(tau_fn(grid[thirds[2]]).mean()), 2) + 0.0
    tau_min = round(float(tau_fn(0.0)), 2) + 0.0
    tau_max = round(float(tau_fn(1.0)), 2) + 0.0

    # First draw from Part A seed (2019) to plot representative S, T, X curves
    rng1 = np.random.default_rng(2019)
    x1 = rng1.random(2000)
    a1 = (rng1.random(2000) < 0.1).astype(float)
    y1 = mu0_fn(x1) + a1 * tau_fn(x1) + rng1.normal(size=2000)
    est1 = ns['learners'](x1, a1, y1, grid, 0.1)

    idx = np.linspace(0, len(grid) - 1, 50).astype(int)
    gx = grid[idx]

    pct_tr = 10
    n_tr_approx = 200

    sc = Scene(
        bi('One flat average vs effects that vary with x', '单一平均效应与随特征变化的效应'),
        h=292,
    )

    ax = Axes(
        sc, 'ax', x=44, y=36, w=224, h=208,
        xlim=(0.0, 1.0), ylim=(-0.3, 3.3),
        xticks=[0.0, 0.5, 1.0], yticks=[0, 1, 2, 3],
        xlabel=bi('Patient feature x', '患者特征 x'),
        ylabel=bi('Effect', '处理效应'),
    )

    # Imputed treated-unit gaps for X-learner intuition (14 evenly spaced treated points)
    t_mask = a1 == 1
    c0_fit = ns['ols'](ns['poly'](x1[a1 == 0], 5), y1[a1 == 0])
    d1_imp = y1[t_mask] - ns['poly'](x1[t_mask], 5) @ c0_fit
    xt_ord = np.argsort(x1[t_mask])
    pick = xt_ord[np.linspace(8, len(xt_ord) - 9, 14).astype(int)]
    imp_ids = []
    for k, pi in enumerate(pick):
        xv = float(x1[t_mask][pi])
        yv = float(np.clip(d1_imp[pi], -0.2, 3.2))
        did = f'imp{k}'
        sc.circle(did, ax.X(xv), ax.Y(yv), 3.0, fill=TEAL, o=0)
        imp_ids.append(did)

    # Curves: true CATE, S-learner, T-learner, X-learner
    sc.polyline('c_true', ax.pts(gx, tau_fn(gx)), stroke=WHITE, width=2.0, dash='5 4', o=0)
    sc.polyline('c_s', ax.pts(gx, np.clip(est1['S'][idx], -0.25, 3.25)), stroke=RED, width=2.5, o=0)
    sc.polyline('c_t', ax.pts(gx, np.clip(est1['T'][idx], -0.25, 3.25)), stroke=BLUE, width=2.2, o=0)
    sc.polyline('c_x', ax.pts(gx, np.clip(est1['X'][idx], -0.25, 3.25)), stroke=TEAL, width=2.7, o=0)

    # Dedicated right-column legend & 200-run RMSE scoreboard (x >= 278, well outside ax)
    xr = 278
    sc.text('lh_tr', xr, 58, bi('True CATE', '真实 CATE'), size=13, fill=WHITE, weight='bold', anchor='start', o=0)
    sc.text('lv_tr', xr, 76, f'{tau_min:.2f} → {tau_max:.2f}', size=13, fill=GREY, anchor='start', o=0)

    sc.text('lh_s', xr, 112, bi('S-learner ✗', 'S-学习器 ✗'), size=13, fill=RED, weight='bold', anchor='start', o=0)
    sc.text('lv_s', xr, 130, bi(f'RMSE {rmse_s:.3f}', f'误差 {rmse_s:.3f}'), size=13, fill=RED, anchor='start', o=0)

    sc.text('lh_t', xr, 166, bi('T-learner', 'T-学习器'), size=13, fill=BLUE, weight='bold', anchor='start', o=0)
    sc.text('lv_t', xr, 184, bi(f'RMSE {rmse_t:.3f}', f'误差 {rmse_t:.3f}'), size=13, fill=BLUE, anchor='start', o=0)

    sc.text('lh_x', xr, 220, bi('X-learner ✓', 'X-学习器 ✓'), size=13, fill=TEAL, weight='bold', anchor='start', o=0)
    sc.text('lv_x', xr, 238, bi(f'RMSE {rmse_x:.3f}', f'误差 {rmse_x:.3f}'), size=13, fill=TEAL, anchor='start', o=0)

    # Step 1: True linear CATE rising from 0.50 to 2.50
    sc.change(
        bi(f'In this synthetic example ({pct_tr}% treated), the true benefit rises with x '
           f'from {tau_min:.2f} to {tau_max:.2f}, averaging {tau_mid:.2f} overall.',
           f'在该合成试验中（{pct_tr}% 接受处理），真实获益随特征 x 从 {tau_min:.2f} 升至 {tau_max:.2f}，均值为 {tau_mid:.2f}。'),
        {
            **ax.show(),
            'c_true': {'o': 1, 'stroke': YELLOW},
            'lh_tr': {'o': 1, 'fill': YELLOW},
            'lv_tr': {'o': 1},
        },
    )

    # Step 2: Additive S-learner forces one flat horizontal line
    sc.change(
        bi(f'An additive S-learner forces one flat effect (RMSE {rmse_s:.3f}), '
           f'overstating low x by {bias_s_lo:.2f} and understating high x by {bias_s_hi:.2f}.',
           f'无交互项的 S-学习器强制所有人效应恒定（误差 {rmse_s:.3f}），对低 x 高估 {bias_s_lo:.2f}、高 x 低估 {bias_s_hi:.2f}。'),
        {
            'c_true': {'stroke': WHITE}, 'lh_tr': {'fill': WHITE},
            'c_s': {'o': 1, 'stroke': YELLOW},
            'lh_s': {'o': 1, 'fill': YELLOW},
            'lv_s': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 3: T-learner subtracts two flexible curves -> captures slope but wobbles
    sc.change(
        bi(f'A T-learner subtracts two separate curves: it tracks the slope (RMSE {rmse_t:.3f}), '
           f'but wobbles because only about {n_tr_approx} people are treated.',
           f'T-学习器将两条独立曲线相减：跟上了斜率（误差 {rmse_t:.3f}），但因处理组仅约 {n_tr_approx} 人而明显摆动。'),
        {
            'c_s': {'stroke': RED, 'o': 0.65}, 'lh_s': {'fill': RED}, 'lv_s': {'fill': RED},
            'c_t': {'o': 1, 'stroke': YELLOW},
            'lh_t': {'o': 1, 'fill': YELLOW},
            'lv_t': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: X-learner imputes individual gaps using large control group -> smooth fit
    s4 = {
        'c_t': {'stroke': BLUE, 'o': 0.55}, 'lh_t': {'fill': BLUE}, 'lv_t': {'fill': BLUE},
        'c_x': {'o': 1, 'stroke': YELLOW},
        'lh_x': {'o': 1, 'fill': YELLOW},
        'lv_x': {'o': 1, 'fill': YELLOW},
    }
    for did in imp_ids:
        s4[did] = {'o': 0.55, 'fill': YELLOW}
    sc.change(
        bi(f'An X-learner subtracts the large control curve from each treated outcome and fits '
           f'those imputed gaps, cutting RMSE from {rmse_t:.3f} to {rmse_x:.3f}.',
           f'X-学习器从每个处理结果减去大样本对照曲线再拟合填补差值，把误差从 {rmse_t:.3f} 降至 {rmse_x:.3f}。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {
        'c_x': {'stroke': TEAL},
        'lh_x': {'fill': TEAL}, 'lv_x': {'fill': TEAL},
    }
    for did in imp_ids:
        s5[did] = {'fill': TEAL, 'o': 0.38}
    sc.change(
        bi(f'One average hides who gains little ({tau_lo:.2f}) versus a lot ({tau_hi:.2f}); '
           f'CATE models estimate how benefit changes with x.',
           f'单一均值掩盖了谁获益少（{tau_lo:.2f}）、谁获益多（{tau_hi:.2f}）；CATE 模型刻画效应如何随 x 变化。'),
        s5,
    )

    return sc


dims = {'cate-learners': scene_cate_learners().write(OUT, 'cate-learners')}
print(json.dumps(dims))
