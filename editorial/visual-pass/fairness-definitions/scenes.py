import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fairness-definitions')
score = ns['score']
y = ns['y']
rates_fn = ns['rates']
t_b = float(ns['t_b'])

base_a_pct = 100.0 * float(y['a'].mean())
base_b_pct = 100.0 * float(y['b'].mean())

# Calibration curve across the 5 bins from the article
edges = np.linspace(0.0, 1.0, 6)
mids = [0.1, 0.3, 0.5, 0.7, 0.9]
cal_a, cal_b = [], []
for lo, hi in zip(edges[:-1], edges[1:]):
    ma = (score['a'] >= lo) & (score['a'] < hi)
    mb = (score['b'] >= lo) & (score['b'] < hi)
    cal_a.append(float(y['a'][ma].mean()))
    cal_b.append(float(y['b'][mb].mean()))

# Group metrics (%) at one shared threshold (0.5, 0.5) vs equal-selection (0.5, t_b)
r_a0 = [100.0 * float(v) for v in rates_fn(score['a'], y['a'], 0.5)]
r_b0 = [100.0 * float(v) for v in rates_fn(score['b'], y['b'], 0.5)]
r_a1 = r_a0
r_b1 = [100.0 * float(v) for v in rates_fn(score['b'], y['b'], t_b)]

sel_a0, tpr_a0, _, ppv_a0 = r_a0
sel_b0, tpr_b0, _, ppv_b0 = r_b0
sel_a1, tpr_a1, _, ppv_a1 = r_a1
sel_b1, tpr_b1, _, ppv_b1 = r_b1

OUT = R / 'public' / 'anim' / 'fairness-definitions'


def scene_criteria_conflict_under_calibration():
    sc = Scene(bi('Fixing one fairness gap widens another',
                  '修补一项公平指标会拉大另一项'), h=258)

    vals_a = [sel_a0, tpr_a0, ppv_a0]
    vals_b0 = [sel_b0, tpr_b0, ppv_b0]
    vals_b1 = [sel_b1, tpr_b1, ppv_b1]
    ints_a = [int(round(v)) for v in vals_a]
    ints_b0 = [int(round(v)) for v in vals_b0]
    ints_b1 = [int(round(v)) for v in vals_b1]

    # Top legend
    sc.text('leg-a', 252, 16, bi('■ Group A', '■ A 组'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('leg-b', 346, 16, bi('■ Group B', '■ B 组'),
            size=13, color=TEAL, weight=700, o=0)

    # Left panel: group calibration curve (score bin -> actual positive share)
    ax_l = Axes(sc, 'axl', x=46, y=52, w=122, h=132,
                xlim=(0, 1), ylim=(0, 1),
                xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
                xlabel=bi('score', '分数'),
                ylabel=bi('share repaid', '实际还款比例'), shown=False)

    sc.line('cal-diag', ax_l.X(0), ax_l.Y(0), ax_l.X(1), ax_l.Y(1),
            stroke=GREY, width=1.3, dash='3 3', o=0)
    sc.polyline('cal-a', ax_l.pts(mids, cal_a), stroke=BLUE, width=2.3, o=0)
    sc.polyline('cal-b', ax_l.pts(mids, cal_b), stroke=TEAL, width=2.3, dash='4 3', o=0)

    # Right panel: group metrics (%) for Group A vs Group B
    ax_r = Axes(sc, 'axr', x=196, y=52, w=192, h=132,
                xlim=(0, 3), ylim=(0, 100),
                xticks=[], yticks=[0, 50, 100],
                ylabel=bi('rate (%)', '比例 (%)'), shown=False)

    base_r = ax_r.Y(0)
    cats = [
        bi('Approved', '获批'),
        bi('Repayers', '守约者'),
        bi('Precision', '精确率'),
    ]
    bw = 16
    for k in range(3):
        px = ax_r.X(k + 0.5)
        sc.text(f'cat-{k}', px, base_r + 20, cats[k],
                size=13, color=GREY, weight=700, o=0)

        ya = ax_r.Y(vals_a[k])
        yb0 = ax_r.Y(vals_b0[k])
        yb1 = ax_r.Y(vals_b1[k])

        sc.rect(f'ba-{k}', px - bw - 1, ya, bw, base_r - ya, fill=BLUE, rx=3, o=0)
        sc.rect(f'bb-{k}', px + 1, yb0, bw, base_r - yb0, fill=TEAL, rx=3, o=0)

        sc.text(f'va-{k}', px - 3, ya - 7, f'{ints_a[k]}',
                size=13, color=BLUE, anchor='end', weight=700, o=0)
        sc.text(f'vb0-{k}', px + 3, yb0 - 7, f'{ints_b0[k]}',
                size=13, color=TEAL, anchor='start', weight=700, o=0)
        sc.text(f'vb1-{k}', px + 3, yb1 - 7, f'{ints_b1[k]}',
                size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: Calibration holds in both groups, yet base rates differ (33.7% vs 50.1%)
    s1 = ax_l.show(1)
    s1.update({
        'leg-a': {'o': 1}, 'leg-b': {'o': 1},
        'cal-diag': {'o': 1},
        'cal-a': {'o': 1, 'stroke': YELLOW},
        'cal-b': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'Made-up loan scores. In both groups a score matches the real repay share (lines near the diagonal). Overall {base_a_pct:.1f}% of A repay, {base_b_pct:.1f}% of B.',
                 f'虚构的贷款评分。两组里，分数都和实际还款比例相符（曲线贴近对角线）。但总体上 A 组 {base_a_pct:.1f}% 还款，B 组 {base_b_pct:.1f}%。'), s1)

    # Step 2: Shared 0.50 cutoff fails independence (18.9% vs 50.0%) and separation (TPR 34.7% vs 65.4%)
    s2 = ax_r.show(1)
    s2.update({
        'cal-a': {'stroke': BLUE}, 'cal-b': {'stroke': TEAL},
        'cat-0': {'o': 1}, 'cat-1': {'o': 1},
        'ba-0': {'o': 1}, 'va-0': {'o': 1},
        'bb-0': {'o': 1, 'fill': YELLOW}, 'vb0-0': {'o': 1, 'fill': YELLOW},
        'ba-1': {'o': 1}, 'va-1': {'o': 1},
        'bb-1': {'o': 1, 'fill': YELLOW}, 'vb0-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With one shared cutoff, {sel_a0:.1f}% of A are approved, {sel_b0:.1f}% of B. Among people who would repay: {tpr_a0:.1f}% of A, {tpr_b0:.1f}% of B.',
                 f'用同一个分数线，A 组 {sel_a0:.1f}% 获批，B 组 {sel_b0:.1f}%。在会还款的人里：A 组 {tpr_a0:.1f}% 获批，B 组 {tpr_b0:.1f}%。'), s2)

    # Step 3: Even under calibration, PPV above the threshold differs slightly (61.9% vs 65.6%)
    sc.change(bi(f'Precision is the share of approved people who repay: {ppv_a0:.1f}% in Group A, {ppv_b0:.1f}% in Group B. Even with matching scores it differs a little.',
                 f'精确率是获批者中真正还款的比例：A 组 {ppv_a0:.1f}%，B 组 {ppv_b0:.1f}%。分数相符，这里仍有小差距。'), {
        'bb-0': {'fill': TEAL}, 'vb0-0': {'fill': TEAL},
        'bb-1': {'fill': TEAL}, 'vb0-1': {'fill': TEAL},
        'cat-2': {'o': 1},
        'ba-2': {'o': 1, 'fill': YELLOW}, 'va-2': {'o': 1, 'fill': YELLOW},
        'bb-2': {'o': 1, 'fill': YELLOW}, 'vb0-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Raising Group B's cutoff to 0.680 equalizes selection at 18.9% but widens PPV to 61.9% vs 77.8%
    yb1_0, yb1_1, yb1_2 = [ax_r.Y(v) for v in vals_b1]
    sc.change(bi(f'Raising B\'s cutoff to {t_b:.2f} approves {sel_a1:.1f}% of both groups. But precision is now {ppv_a1:.1f}% for A and {ppv_b1:.1f}% for B.',
                 f'把 B 组的分数线提到 {t_b:.2f}，两组都有 {sel_a1:.1f}% 获批。但精确率变成 A 组 {ppv_a1:.1f}%、B 组 {ppv_b1:.1f}%。'), {
        'ba-2': {'fill': BLUE}, 'va-2': {'fill': BLUE},
        'vb0-0': {'o': 0}, 'vb0-1': {'o': 0}, 'vb0-2': {'o': 0},
        'bb-0': {'y': yb1_0, 'height': base_r - yb1_0, 'fill': YELLOW},
        'bb-1': {'y': yb1_1, 'height': base_r - yb1_1},
        'bb-2': {'y': yb1_2, 'height': base_r - yb1_2, 'fill': YELLOW},
        'vb1-0': {'o': 1, 'fill': YELLOW},
        'vb1-1': {'o': 1},
        'vb1-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (all role colors restored)
    sc.change(bi('In this made-up example, making the approval rates equal made the precision gap bigger. Fixing one gap widened another.',
                 '在这个虚构例子里，把两组的获批率拉平，精确率的差距反而变大。修好一个差距，另一个变大了。'), {
        'bb-0': {'fill': TEAL}, 'bb-2': {'fill': TEAL},
        'vb1-0': {'fill': TEAL}, 'vb1-2': {'fill': TEAL},
    })

    return sc


dims = {'criteria-conflict-under-calibration': scene_criteria_conflict_under_calibration().write(OUT, 'criteria-conflict-under-calibration')}
print(json.dumps(dims))
