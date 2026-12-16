import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('roc-auc')
roc_points = ns['roc_points']
trapezoid = ns['trapezoid']
pair_auc = ns['pair_auc']
labelled = ns['labelled']

pos_h = np.array([0.9, 0.8, 0.6, 0.55, 0.3])
neg_h = np.array([0.7, 0.6, 0.4, 0.35, 0.2])
fpr_h, tpr_h, thr_h = roc_points(*labelled(pos_h, neg_h))
auc_hand = trapezoid(fpr_h, tpr_h)
tot_pairs = len(pos_h) * len(neg_h)
good_pairs = pair_auc(pos_h, neg_h) * tot_pairs

assert round(auc_hand, 3) == 0.700 and round(good_pairs, 1) == 17.5

OUT = R / 'public' / 'anim' / 'roc-auc'
dims = {}


def scene_roc_staircase_and_ranking():
    sc = Scene(bi('Building a ROC curve from sorted scores',
                  '从排序分数一步步画出 ROC 曲线'), h=294)

    ax = Axes(sc, 'ax', x=42, y=24, w=156, h=156,
              xlim=(0.0, 1.0), ylim=(0.0, 1.0),
              xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('False alarm rate', '误报率 (FPR)'), equal=True, shown=False)

    # Shaded AUC polygon path (drawn BEFORE curves/labels)
    poly_pts = [(ax.X(0.0), ax.Y(0.0))] + ax.pts(fpr_h, tpr_h) + [(ax.X(1.0), ax.Y(0.0))]
    d_poly = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in poly_pts) + ' Z'
    sc.path('auc-fill', d_poly, color='none', sw=0, fill=YELLOW, fill_opacity=0.22, o=0)

    # Random diagonal baseline
    sc.line('diag', ax.X(0.0), ax.Y(0.0), ax.X(1.0), ax.Y(1.0), color=GREY, sw=1.4, dash='4 3', o=0)

    # ROC segments: indices 0..2 (top 2 pos), 2..4 (0.7 neg + 0.6 tie), 4..9 (rest)
    sc.polyline('seg-1', ax.pts(fpr_h[:3], tpr_h[:3]), color=TEAL, sw=2.6, o=0)
    sc.polyline('seg-2', ax.pts(fpr_h[2:5], tpr_h[2:5]), color=TEAL, sw=2.6, o=0)
    sc.polyline('seg-3', ax.pts(fpr_h[4:], tpr_h[4:]), color=TEAL, sw=2.6, o=0)

    for idx in (2, 4, len(fpr_h) - 1):
        sc.circle(f'pt-{idx}', ax.X(fpr_h[idx]), ax.Y(tpr_h[idx]), 4.2, fill=TEAL, o=0)

    # Right side: sorted score tiles (10 items in 2 rows of 5, cleanly right of x=212)
    items = [
        ('0.9 +', True), ('0.8 +', True), ('0.7 −', False), ('0.6 +', True), ('0.6 −', False),
        ('0.55+', True), ('0.4 −', False), ('0.35−', False), ('0.3 +', True), ('0.2 −', False),
    ]
    sc.text('list-hdr', 298, 36, bi('Scores (high → low)', '按分数从高到低'),
            size=13, color=GREY, weight=700, o=0)
    for k, (lab, is_pos) in enumerate(items):
        col_i, row_i = k % 5, k // 5
        tx = 214 + col_i * 35
        ty = 48 + row_i * 34
        c_fill = '#163537' if is_pos else '#361c24'
        c_strk = TEAL if is_pos else RED
        sc.rect(f'it-{k}', tx, ty, 31, 24, fill=c_fill, stroke=c_strk, sw=1.2, rx=4, o=0)
        sc.text(f'itt-{k}', tx + 15.5, ty + 17, '+' if is_pos else '−',
                size=14, color=c_strk, weight=700, o=0)

    # AUC readout on right
    sc.rect('auc-card', 214, 130, 168, 52, fill='#162136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('auc-t1', 298, 151, bi(f'Area (AUC) = {auc_hand:.3f}', f'曲线下面积 = {auc_hand:.3f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('auc-t2', 298, 172, bi(f'{good_pairs:.1f} / {tot_pairs} pairs right', f'{tot_pairs} 对中排对 {good_pairs:.1f} 对'),
            size=13, color=GREY, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 246, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 17 + 5,
            bi('AUC is the chance a positive outranks a negative',
               'AUC 就是随机正例得分高于随机负例的概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Sort 10 items; top two positives step straight UP to (0, 0.4)
    s1 = ax.show(1)
    s1.update({
        'diag': {'o': 1}, 'list-hdr': {'o': 1},
        'seg-1': {'o': 1, 'stroke': YELLOW},
        'pt-2': {'o': 1, 'fill': YELLOW},
    })
    for k in range(10):
        s1[f'it-{k}'] = {'o': 1, 'stroke': YELLOW if k < 2 else (TEAL if items[k][1] else RED)}
        s1[f'itt-{k}'] = {'o': 1, 'fill': YELLOW if k < 2 else (TEAL if items[k][1] else RED)}
    sc.change(bi(f'Sort {len(pos_h)} positives (+) and {len(neg_h)} negatives (−) by score. Passing the top two positives steps straight up to 0.4.',
                 f'把 {len(pos_h)} 个正例（+）和 {len(neg_h)} 个负例（−）按分数排好。跨过前两个正例，曲线垂直升到 0.4。'), s1)

    # Step 2: 0.7 negative steps right, tied pair at 0.6 steps diagonally to (0.4, 0.6)
    s2 = {
        'seg-1': {'stroke': TEAL}, 'pt-2': {'fill': TEAL},
        'seg-2': {'o': 1, 'stroke': YELLOW}, 'pt-4': {'o': 1, 'fill': YELLOW},
        'it-0': {'stroke': TEAL}, 'itt-0': {'fill': TEAL},
        'it-1': {'stroke': TEAL}, 'itt-1': {'fill': TEAL},
    }
    for k in (2, 3, 4):
        s2[f'it-{k}'] = {'stroke': YELLOW}
        s2[f'itt-{k}'] = {'fill': YELLOW}
    sc.change(bi('A negative next steps right (a false alarm), and a positive–negative tie at 0.6 steps diagonally to (0.4, 0.6).',
                 '接下来的负例让曲线右移（一次误报），0.6 处的正负并列则沿斜线走到 (0.4, 0.6)。'), s2)

    # Step 3: Sweep remaining 5 items to (1.0, 1.0)
    s3 = {
        'seg-2': {'stroke': TEAL}, 'pt-4': {'fill': TEAL},
        'seg-3': {'o': 1, 'stroke': YELLOW}, 'pt-9': {'o': 1, 'fill': YELLOW},
    }
    for k in (2, 3, 4):
        c_restore = TEAL if items[k][1] else RED
        s3[f'it-{k}'] = {'stroke': c_restore}
        s3[f'itt-{k}'] = {'fill': c_restore}
    for k in range(5, 10):
        s3[f'it-{k}'] = {'stroke': YELLOW}
        s3[f'itt-{k}'] = {'fill': YELLOW}
    sc.change(bi('Sweeping through the remaining scores finishes the staircase at (1, 1): up on every positive, right on every negative.',
                 '扫完余下分数即抵达 (1, 1) 完成阶梯：每遇正例向上走，每遇负例向右走。'), s3)

    # Step 4: Shade area = 0.700 = 17.5 / 25 pairs
    s4 = {
        'seg-3': {'stroke': TEAL}, 'pt-9': {'fill': TEAL},
        'auc-fill': {'o': 1, 'fill': YELLOW},
        'auc-card': {'o': 1, 'stroke': YELLOW},
        'auc-t1': {'o': 1, 'fill': YELLOW},
        'auc-t2': {'o': 1},
    }
    for k in range(5, 10):
        c_restore = TEAL if items[k][1] else RED
        s4[f'it-{k}'] = {'stroke': c_restore}
        s4[f'itt-{k}'] = {'fill': c_restore}
    sc.change(bi(f'The shaded area under the curve is {auc_hand:.3f}—the exact share ({good_pairs:.1f} of {tot_pairs}) of positive–negative pairs ranked right.',
                 f'曲线下的阴影面积为 {auc_hand:.3f}，恰好等于 {tot_pairs} 对正负样本中排对顺序的占比（{good_pairs:.1f} 对）。'), s4)

    # Step 5: Takeaway
    sc.change(bi('AUC measures ranking across every cutoff, not probability accuracy—pick your real operating cutoff from error costs.',
                 'AUC 衡量所有阈值下的排序能力，不管概率准不准；实际部署仍须按错误代价另选阈值。'), {
        'auc-fill': {'fill': TEAL},
        'auc-card': {'stroke': DIM},
        'auc-t1': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('roc-staircase-and-ranking', scene_roc_staircase_and_ranking)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
