import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('credit-modeling')
N_APP = int(ns['N'])
approved = ns['approved']
acc = ns['acc']
rej = ns['rej']
default = ns['default']
p_hold = ns['p_hold']
y_hold = ns['y_hold']
p_all = ns['p_all']
p_fix = ns['p_fix']
X_mat = ns['X']
tables_b = ns['tables_b']
w_b = ns['w_b']
predict_fn = ns['predict']
to_woe = ns['to_woe']
rs_idx = ns['rs']

OUT = R / 'public' / 'anim' / 'credit-modeling'


def scene_selection_trap_in_credit():
    app_share = float(approved.mean() * 100.0)             # 56%
    rej_share = 100.0 - app_share                          # 44%
    obs_app = float(y_hold.mean() * 100.0)                 # 6.2%
    pred_app = float(p_hold.mean() * 100.0)                # 5.9%

    true_rej = float(default[rej].mean() * 100.0)          # 33.4%
    pred_rej_naive = float(p_all[rej].mean() * 100.0)      # 10.0%
    pred_rej_allbad = float(predict_fn(w_b, to_woe(X_mat[rej], tables_b)).mean() * 100.0)   # 74.6%
    pred_rej_recal = float(p_fix.mean() * 100.0)           # 25.6%
    n_rand = int(len(rs_idx))                              # 1249

    sc = Scene(bi('Training on approved loans hides rejected risk',
                  '只用获批贷款训练会低估被拒者的风险'), h=256)

    gy_top, gy_bot = 46.0, 204.0
    ymax = 80.0
    gh = gy_bot - gy_top

    def Yp(pct):
        return gy_bot - (float(pct) / ymax) * gh

    # Y-axis with evenly spaced tick marks 0%, 20%, 40%, 60%, 80%
    sc.line('y-ax', 56, gy_top, 56, gy_bot, color=GREY, sw=1.4, o=0)
    sc.line('x-ax', 56, gy_bot, 372, gy_bot, color=GREY, sw=1.4, o=0)
    for ti, tv in enumerate((0, 20, 40, 60, 80)):
        yv = Yp(tv)
        sc.line(f'yg-{ti}', 51, yv, 56, yv, color=GREY, sw=1.3, o=0)
        sc.text(f'yt-{ti}', 47, yv + 4, f'{tv}%', size=13, color=GREY, anchor='end', o=0)

    # Left group: Approved applicants (56%) — actual vs model match around 6%
    cx_app = 122.0
    h_obs_app = max(3.0, gy_bot - Yp(obs_app))
    h_prd_app = max(3.0, gy_bot - Yp(pred_app))
    sc.rect('bar-app-true', cx_app - 30, gy_bot - h_obs_app, 26, h_obs_app, fill=BLUE, rx=3, o=0)
    sc.rect('bar-app-pred', cx_app + 4, gy_bot - h_prd_app, 26, h_prd_app, fill=TEAL, rx=3, o=0)

    # Right group: Rejected applicants (44%) — hidden true bar + morphing model-prediction bar
    cx_rej = 284.0
    h_true_rej = gy_bot - Yp(true_rej)
    sc.rect('bar-rej-true', cx_rej - 58, gy_bot - h_true_rej, 30, h_true_rej, fill=BLUE, rx=3, o=0)

    h_pred_init = gy_bot - Yp(pred_rej_naive)
    sc.rect('bar-rej-pred', cx_rej + 18, gy_bot - h_pred_init, 30, h_pred_init, fill=RED, rx=3, o=0)

    # All group labels drawn after bars so no bar ever covers text
    sc.text('xl-app', cx_app, 226,
            bi(f'approved ({app_share:.0f}%)', f'获批者（{app_share:.0f}%）'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('lbl-app', cx_app, Yp(obs_app) - 10,
            bi(f'{pred_app:.1f}% vs {obs_app:.1f}%', f'{pred_app:.1f}% 对 {obs_app:.1f}%'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('xl-rej', cx_rej - 5, 226,
            bi(f'declined ({rej_share:.0f}%)', f'被拒者（{rej_share:.0f}%）'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('lbl-rej-true', cx_rej - 43, Yp(true_rej) - 10,
            bi(f'true {true_rej:.1f}%', f'真实 {true_rej:.1f}%'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('lbl-rej-pred', cx_rej + 33, Yp(pred_rej_naive) - 10,
            f'✗ {pred_rej_naive:.1f}%', size=13, color=RED, weight=700, o=0)

    # Step 1: On approved applicants (56%), predicted 5.9% matches observed 6.2%
    s1 = {'y-ax': {'o': 1}, 'x-ax': {'o': 1}, 'xl-app': {'o': 1, 'fill': YELLOW},
          'bar-app-true': {'o': 0.9}, 'bar-app-pred': {'o': 0.9, 'fill': YELLOW},
          'lbl-app': {'o': 1, 'fill': YELLOW}}
    for ti in range(5):
        s1[f'yt-{ti}'] = {'o': 1}
        s1[f'yg-{ti}'] = {'o': 1}
    sc.change(bi(f'In the synthetic pool, {app_share:.0f}% of applicants are approved; on them, predicted default ({pred_app:.1f}%) matches reality ({obs_app:.1f}%).',
                 f'在合成申请池中，{app_share:.0f}% 的人获批；在这群人上，评分卡预测违约率（{pred_app:.1f}%）与实际（{obs_app:.1f}%）吻合。'), s1)

    # Step 2: On declined 44%, model trained on approved predicts only 10.0% vs true 33.4%
    sc.change(bi(f'On the declined {rej_share:.0f}% (never observed in real life), that model predicts {pred_rej_naive:.1f}% default, missing the true {true_rej:.1f}%.',
                 f'但在被拒的 {rej_share:.0f}% 人群上（现实中看不到结果），该模型仅预测 {pred_rej_naive:.1f}% 违约，远低于真实的 {true_rej:.1f}%。'), {
        'xl-app': {'fill': GREY}, 'bar-app-pred': {'fill': TEAL}, 'lbl-app': {'fill': TEAL},
        'xl-rej': {'o': 1, 'fill': YELLOW},
        'bar-rej-true': {'o': 0.9}, 'lbl-rej-true': {'o': 1},
        'bar-rej-pred': {'o': 0.9, 'fill': YELLOW},
        'lbl-rej-pred': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Labelling all rejected applicants as defaulters overshoots to 74.6%
    h_allbad = gy_bot - Yp(pred_rej_allbad)
    sc.change(bi(f'Assuming every declined applicant would default swings the prediction to {pred_rej_allbad:.1f}%, more than double the truth.',
                 f'若简单假设所有被拒者都会违约，预测值又会冲到 {pred_rej_allbad:.1f}%，超过真实风险的两倍。'), {
        'xl-rej': {'fill': GREY},
        'bar-rej-pred': {'y': gy_bot - h_allbad, 'height': h_allbad, 'fill': YELLOW},
        'lbl-rej-pred': {'y': Yp(pred_rej_allbad) - 8, 'text': f'✗ {pred_rej_allbad:.1f}%', 'fill': YELLOW},
    })

    # Step 4: Recalibrating on the small 2% random-approval sample pulls prediction to 25.6%
    h_recal = gy_bot - Yp(pred_rej_recal)
    sc.change(bi(f'Recalibrating on {n_rand} randomly approved loans pulls the estimate to {pred_rej_recal:.1f}%, much closer to {true_rej:.1f}%.',
                 f'利用 {n_rand} 笔随机放行样本重新校准后，预测回到 {pred_rej_recal:.1f}%，显著贴近真实的 {true_rej:.1f}%。'), {
        'bar-rej-pred': {'y': gy_bot - h_recal, 'height': h_recal, 'fill': YELLOW},
        'lbl-rej-pred': {'x': cx_rej + 34, 'y': Yp(pred_rej_recal) - 10,
                         'text': f'✓ {pred_rej_recal:.1f}%', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A model trained only on approved borrowers understates risk elsewhere; only unbiased outcomes reveal who was left out.',
                 '只用获批借款人训练会低估门外人群的风险；唯有无偏样本才能看清被筛掉的人。'), {
        'bar-rej-pred': {'fill': TEAL},
        'lbl-rej-pred': {'fill': TEAL},
    })

    return sc


dims = {'selection-trap-in-credit': scene_selection_trap_in_credit().write(OUT, 'selection-trap-in-credit')}
print(json.dumps(dims))
