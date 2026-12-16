import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fairness-tradeoffs')
R_roc = ns['R']
s = ns['s']
error_fn = ns['error']
best = float(ns['best'])
eo = float(ns['eo'])
eod = float(ns['eod'])
dp = float(ns['dp'])
i5 = int(ns['i5'])

# 1) Single 0.50 cutoff operating points
pts_5 = {g: (float(R_roc[g][1][i5]), float(R_roc[g][2][i5])) for g in ('a', 'b')}

# 2) Equal opportunity operating points
cands_eo = []
for i in range(1001):
    tpr_a, fpr_a = R_roc['a'][1][i], R_roc['a'][2][i]
    j = int(np.argmin(np.abs(R_roc['b'][1] - tpr_a)))
    pts = {'a': (float(tpr_a), float(fpr_a)), 'b': (float(R_roc['b'][1][j]), float(R_roc['b'][2][j]))}
    err = 0.5 * (error_fn('a', *pts['a']) + error_fn('b', *pts['b']))
    cands_eo.append((float(err), i, j, pts))
_, i_eo, j_eo, pts_eo = min(cands_eo, key=lambda c: c[0])
ta_eo = float(R_roc['a'][0][i_eo])
tb_eo = float(R_roc['b'][0][j_eo])

# 3) Equalized odds randomized operating point
cands_eod = []
for f in np.linspace(0, 1, 1001):
    tops = {g: float(np.interp(f, R_roc[g][2][::-1], R_roc[g][1][::-1])) for g in ('a', 'b')}
    t = min(tops.values())
    err = 0.5 * (error_fn('a', t, f) + error_fn('b', t, f))
    cands_eod.append((float(err), float(f), float(t)))
_, f_eod, t_eod = min(cands_eod, key=lambda c: c[0])
pts_eod = {'a': (t_eod, f_eod), 'b': (t_eod, f_eod)}

# 4) Demographic parity operating points
cands_dp = []
for i in range(1001):
    sel_a = float((s['a'] >= R_roc['a'][0][i]).mean())
    tb = float(np.quantile(s['b'], 1 - sel_a))
    j = int(np.clip(np.searchsorted(R_roc['b'][0], tb), 0, 1000))
    pts = {'a': (float(R_roc['a'][1][i]), float(R_roc['a'][2][i])),
           'b': (float(R_roc['b'][1][j]), float(R_roc['b'][2][j]))}
    err = 0.5 * (error_fn('a', *pts['a']) + error_fn('b', *pts['b']))
    cands_dp.append((float(err), i, j, pts))
_, i_dp, j_dp, pts_dp = min(cands_dp, key=lambda c: c[0])
sel_dp_a = 100.0 * float((s['a'] >= R_roc['a'][0][i_dp]).mean())
sel_dp_b = 100.0 * float((s['b'] >= R_roc['b'][0][j_dp]).mean())

# Subsample ROC curves cleanly for SVG polylines
idx_sub = np.linspace(0, 1000, 41, dtype=int)
fpr_curve_a = R_roc['a'][2][idx_sub]
tpr_curve_a = R_roc['a'][1][idx_sub]
fpr_curve_b = R_roc['b'][2][idx_sub]
tpr_curve_b = R_roc['b'][1][idx_sub]

OUT = R / 'public' / 'anim' / 'fairness-tradeoffs'


def scene_roc_constraints_accuracy_cost():
    sc = Scene(bi('What equal treatment costs in accuracy',
                  '让两组结果相等，要付出多少准确率'), h=258)

    acc_best = 100.0 * best
    tpr_a5 = 100.0 * pts_5['a'][0]
    tpr_b5 = 100.0 * pts_5['b'][0]
    tpr_eo = 100.0 * pts_eo['a'][0]
    tpr_eod = 100.0 * t_eod
    fpr_eod = 100.0 * f_eod

    loss_0 = 0.0
    loss_eo = 100.0 * (best - eo)
    loss_eod = 100.0 * (best - eod)
    loss_dp = 100.0 * (best - dp)
    losses = [loss_0, loss_eo, loss_eod, loss_dp]

    # Top legend over left ROC panel
    sc.text('leg-ra', 74, 16, bi('● Group A', '● A 组'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('leg-rb', 162, 16, bi('● Group B', '● B 组'),
            size=13, color=TEAL, weight=700, o=0)

    # Left panel: square ROC curves (FPR vs TPR)
    ax_l = Axes(sc, 'axl', x=46, y=52, w=132, h=132,
                xlim=(0, 1), ylim=(0, 1),
                xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
                xlabel=bi('false alarm', '假阳性率'),
                ylabel=bi('true catch', '真阳性率'), shown=False)

    sc.line('roc-diag', ax_l.X(0), ax_l.Y(0), ax_l.X(1), ax_l.Y(1),
            stroke=GREY, width=1.2, dash='3 3', o=0)
    sc.polyline('roc-a', ax_l.pts(fpr_curve_a, tpr_curve_a), stroke=BLUE, width=2.2, o=0)
    sc.polyline('roc-b', ax_l.pts(fpr_curve_b, tpr_curve_b), stroke=TEAL, width=2.2, dash='4 3', o=0)

    # Equal-opportunity horizontal TPR guide line
    y_eo_line = ax_l.Y(pts_eo['a'][0])
    sc.line('eo-line', ax_l.X(0), y_eo_line, ax_l.X(1), y_eo_line,
            stroke=YELLOW, width=1.4, dash='3 3', o=0)

    # Operating points (animated across steps)
    sc.circle('dot-a', ax_l.X(pts_5['a'][1]), ax_l.Y(pts_5['a'][0]), 5.0, fill=BLUE, o=0)
    sc.circle('dot-b', ax_l.X(pts_5['b'][1]), ax_l.Y(pts_5['b'][0]), 5.0, fill=TEAL, o=0)

    # Right panel: accuracy lost (percentage points vs single 0.50 cutoff)
    ax_r = Axes(sc, 'axr', x=228, y=52, w=156, h=132,
                xlim=(0, 4), ylim=(0, 3.0),
                xticks=[], yticks=[0.0, 1.5, 3.0],
                ylabel=bi('accuracy lost (pts)', '准确率损失（点）'), shown=False)

    base_r = ax_r.Y(0)
    cats = [
        bi('none', '无'),
        bi('1', '1'),
        bi('2', '2'),
        bi('3', '3'),
    ]
    colors = [BLUE, TEAL, PURPLE, RED]
    bw = 22
    for k in range(4):
        px = ax_r.X(k + 0.5)
        yk = ax_r.Y(losses[k])
        sc.text(f'cat-{k}', px, base_r + 20, cats[k],
                size=13, color=GREY, weight=700, o=0)
        sc.rect(f'bar-{k}', px - bw / 2, yk, bw, max(2.0, base_r - yk),
                fill=colors[k], rx=3, o=0)
        sc.text(f'val-{k}', px, yk - 7, f'{losses[k]:.1f}',
                size=13, color=colors[k], weight=700, o=0)

    # Step 1: Single 0.50 cutoff reaches peak 66.8% accuracy, huge TPR gap (17.1% vs 62.0%)
    s1 = ax_l.show(1)
    s1.update(ax_r.show(1))
    s1.update({
        'leg-ra': {'o': 1}, 'leg-rb': {'o': 1},
        'roc-diag': {'o': 1},
        'roc-a': {'o': 1}, 'roc-b': {'o': 1},
        'dot-a': {'o': 1, 'fill': YELLOW},
        'dot-b': {'o': 1, 'fill': YELLOW},
        'cat-0': {'o': 1},
        'bar-0': {'o': 1, 'fill': YELLOW},
        'val-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up scores for two groups. One shared 0.50 cutoff is most accurate ({acc_best:.1f}%) but catches {tpr_a5:.1f}% of A\'s real positives and {tpr_b5:.1f}% of B\'s.',
                 f'两组的虚构评分。共用 0.50 分数线准确率最高（{acc_best:.1f}%），但只抓到 A 组 {tpr_a5:.1f}%、B 组 {tpr_b5:.1f}% 的真正例。'), s1)

    # Step 2: Equal opportunity slides points to matching TPR = 37.8%, costing 1.9%
    sc.change(bi(f'Rule 1, equal opportunity: a separate cutoff for each group catches {tpr_eo:.1f}% of real positives in both groups. Accuracy drops {loss_eo:.1f} points.',
                 f'规则 1，机会均等：每组各用一条分数线，两组都抓到 {tpr_eo:.1f}% 的真正例。准确率降 {loss_eo:.1f} 个点。'), {
        'bar-0': {'fill': BLUE}, 'val-0': {'fill': BLUE},
        'eo-line': {'o': 1},
        'dot-a': {'cx': ax_l.X(pts_eo['a'][1]), 'cy': ax_l.Y(pts_eo['a'][0]), 'fill': YELLOW},
        'dot-b': {'cx': ax_l.X(pts_eo['b'][1]), 'cy': ax_l.Y(pts_eo['b'][0]), 'fill': YELLOW},
        'cat-1': {'o': 1},
        'bar-1': {'o': 1, 'fill': YELLOW},
        'val-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Equalized odds pulls the higher curve down via randomization to (FPR 15.2%, TPR 34.1%), costing 2.3%
    sc.change(bi(f'Rule 2, equalized odds: some random choices give both groups the same catch rate ({tpr_eod:.1f}%) and false-alarm rate ({fpr_eod:.1f}%). Cost: {loss_eod:.1f} points.',
                 f'规则 2，均等赔率：加入一些随机选择，让两组抓到真正例的比例（{tpr_eod:.1f}%）和误报比例（{fpr_eod:.1f}%）都相同。代价 {loss_eod:.1f} 个点。'), {
        'eo-line': {'o': 0},
        'bar-1': {'fill': TEAL}, 'val-1': {'fill': TEAL},
        'dot-a': {'cx': ax_l.X(pts_eod['a'][1]), 'cy': ax_l.Y(pts_eod['a'][0]), 'r': 6.0, 'fill': YELLOW},
        'dot-b': {'cx': ax_l.X(pts_eod['b'][1]), 'cy': ax_l.Y(pts_eod['b'][0]), 'r': 3.5, 'fill': PURPLE},
        'cat-2': {'o': 1},
        'bar-2': {'o': 1, 'fill': YELLOW},
        'val-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Demographic parity matches overall selection (~24.8%), costing 2.4%
    sc.change(bi(f'Rule 3, demographic parity: both groups get a yes at the same rate ({sel_dp_a:.1f}% and {sel_dp_b:.1f}%). Accuracy drops {loss_dp:.1f} points here.',
                 f'规则 3，人口统计均等：两组得到“是”的比例相同（{sel_dp_a:.1f}% 与 {sel_dp_b:.1f}%）。这里准确率降 {loss_dp:.1f} 个点。'), {
        'bar-2': {'fill': PURPLE}, 'val-2': {'fill': PURPLE},
        'dot-a': {'cx': ax_l.X(pts_dp['a'][1]), 'cy': ax_l.Y(pts_dp['a'][0]), 'r': 5.0, 'fill': YELLOW},
        'dot-b': {'cx': ax_l.X(pts_dp['b'][1]), 'cy': ax_l.Y(pts_dp['b'][0]), 'r': 5.0, 'fill': YELLOW},
        'cat-3': {'o': 1},
        'bar-3': {'o': 1, 'fill': YELLOW},
        'val-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (all role colors restored)
    sc.change(bi('In this made-up example, each way of treating the groups equally cost a little accuracy compared with one shared cutoff.',
                 '在这个虚构例子里，和共用一条分数线相比，每种让两组更平等的做法都要多付一点准确率。'), {
        'dot-a': {'fill': BLUE},
        'dot-b': {'fill': TEAL},
        'bar-3': {'fill': RED}, 'val-3': {'fill': RED},
    })

    return sc


dims = {'roc-constraints-accuracy-cost': scene_roc_constraints_accuracy_cost().write(OUT, 'roc-constraints-accuracy-cost')}
print(json.dumps(dims))
