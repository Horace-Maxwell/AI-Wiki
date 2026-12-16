import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pr-auc')
pr_points = ns['pr_points']
average_precision = ns['average_precision']
roc_auc = ns['roc_auc']
labelled = ns['labelled']
neg_q = ns['neg_q']
models = ns['models']

pos_a = models['A: positives N(1.31, 1)  ']
pos_b = models['B: positives N(2.24, 2.2)']

n_p = len(pos_a)
n_n = len(neg_q)
n_all = n_p + n_n
prev_1 = n_p / n_all

sa, ya = labelled(pos_a, neg_q)
sb, yb = labelled(pos_b, neg_q)
ra, pa, tpa, fpa = pr_points(sa, ya)
rb, pb, tpb, fpb = pr_points(sb, yb)

roc_a = roc_auc(sa, ya)
roc_b = roc_auc(sb, yb)
ap_a = average_precision(ra, pa)
ap_b = average_precision(rb, pb)

assert round(roc_a, 3) == 0.823 and round(roc_b, 3) == 0.823
assert round(ap_a, 3) == 0.081 and round(ap_b, 3) == 0.449


def subsample_xy(xs, ys, n_pts=45):
    grid = np.linspace(0.0, 1.0, n_pts)
    idx = np.clip(np.searchsorted(xs, grid), 0, len(xs) - 1)
    idx = np.unique(np.r_[0, idx, len(xs) - 1])
    return [float(xs[i]) for i in idx], [float(ys[i]) for i in idx]


fpr_a_s, tpr_a_s = subsample_xy(np.r_[0.0, fpa / n_n], np.r_[0.0, tpa / n_p])
fpr_b_s, tpr_b_s = subsample_xy(np.r_[0.0, fpb / n_n], np.r_[0.0, tpb / n_p])
rec_a_s, pre_a_s = subsample_xy(ra, pa)
rec_b_s, pre_b_s = subsample_xy(rb, pb)

OUT = R / 'public' / 'anim' / 'pr-auc'
dims = {}


def scene_roc_vs_pr_under_imbalance():
    sc = Scene(bi('Tied on ROC, far apart on PR at 1% positive',
                  '正例仅占 1% 时：ROC 打平，PR 悬殊'), h=292)

    ax_l = Axes(sc, 'axl', x=44, y=38, w=130, h=130,
                xlim=(0.0, 1.0), ylim=(0.0, 1.0),
                xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
                xlabel=bi('False alarm rate', '误报率'), equal=True, shown=False)
    ax_r = Axes(sc, 'axr', x=236, y=38, w=130, h=130,
                xlim=(0.0, 1.0), ylim=(0.0, 1.0),
                xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
                xlabel=bi('Recall', '召回率'), equal=True, shown=False)

    sc.text('hdr-l', 109, 22, bi(f'ROC (both {roc_a:.3f})', f'ROC（同为 {roc_a:.3f}）'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('hdr-r', 301, 22, bi('Precision–Recall', '精确率–召回率'),
            size=13, color=WHITE, weight=700, o=0)

    # Baselines
    sc.line('roc-base', ax_l.X(0.0), ax_l.Y(0.0), ax_l.X(1.0), ax_l.Y(1.0),
            color=GREY, sw=1.3, dash='4 3', o=0)
    sc.line('pr-base', ax_r.X(0.0), ax_r.Y(prev_1), ax_r.X(1.0), ax_r.Y(prev_1),
            color=GREY, sw=1.5, dash='4 3', o=0)

    # Curves
    sc.polyline('roc-a', ax_l.pts(fpr_a_s, tpr_a_s), color=RED, sw=2.2, o=0)
    sc.polyline('roc-b', ax_l.pts(fpr_b_s, tpr_b_s), color=TEAL, sw=2.2, o=0)
    sc.polyline('pr-a', ax_r.pts(rec_a_s, pre_a_s), color=RED, sw=2.4, o=0)
    sc.polyline('pr-b', ax_r.pts(rec_b_s, pre_b_s), color=TEAL, sw=2.4, o=0)

    # Bottom readouts under the two plots (y = 220, cleanly below xlabel at y = 202)
    sc.text('rd-a', 109, 224,
            bi(f'Model A: AP {ap_a:.3f} ✗', f'模型 A：AP {ap_a:.3f} ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.text('rd-b', 301, 224,
            bi(f'Model B: AP {ap_b:.3f} ✓', f'模型 B：AP {ap_b:.3f} ✓'),
            size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 17 + 5,
            bi('When positives are rare, check the PR curve',
               '正例稀少时，看 PR 曲线并对照正例占比基线'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Left ROC plot shows Models A and B tied at 0.823
    s1 = ax_l.show(1)
    s1.update({
        'hdr-l': {'o': 1, 'fill': YELLOW},
        'roc-base': {'o': 1},
        'roc-a': {'o': 1, 'stroke': YELLOW},
        'roc-b': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'With {n_p} positives among {n_all} cases (1% positive), Models A and B tie on ROC area at {roc_a:.3f}.',
                 f'在 {n_all} 个样本仅含 {n_p} 个正例（占 1%）的数据上，模型 A 与 B 的 ROC 面积同为 {roc_a:.3f}。'), s1)

    # Step 2: Right PR plot baseline sits down at 0.01
    s2 = ax_r.show(1)
    s2.update({
        'hdr-l': {'fill': WHITE},
        'roc-a': {'stroke': RED},
        'roc-b': {'stroke': TEAL},
        'hdr-r': {'o': 1},
        'pr-base': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'On a precision–recall plot, random guessing is no longer 0.5: its baseline drops to the positive share, {prev_1:.2f}.',
                 f'换到精确率–召回率图上，随机瞎猜基线不再是 0.5，而是落到正例占比 {prev_1:.2f} 处。'), s2)

    # Step 3: Model A collapses on PR (AP = 0.081)
    sc.change(bi(f'Model A lets too many negatives into its top ranks; with 99 negatives per positive, its average precision drops to {ap_a:.3f}.',
                 f'模型 A 让太多负例混入高分段；面对 99 倍的负例，它的平均精确率只有 {ap_a:.3f}。'), {
        'pr-base': {'stroke': GREY},
        'pr-a': {'o': 1, 'stroke': YELLOW},
        'rd-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Model B holds high early precision (AP = 0.449)
    sc.change(bi(f'Model B ranks many positives above almost every negative, holding high early precision for an average precision of {ap_b:.3f}.',
                 f'模型 B 把许多正例排在几乎全部负例之前，左端保持高精确率，平均精确率达 {ap_b:.3f}。'), {
        'pr-a': {'stroke': RED}, 'rd-a': {'fill': RED},
        'pr-b': {'o': 1, 'stroke': YELLOW},
        'rd-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example, tied ROC scores hid a big gap. When positives are rare, also check the PR curve and its baseline.',
                 '在这个例子里，相同的 ROC 分数掩盖了很大差距。正例稀少时，也要看 PR 曲线和它的基线。'), {
        'pr-b': {'stroke': TEAL}, 'rd-b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('roc-vs-pr-under-imbalance', scene_roc_vs_pr_under_imbalance)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
