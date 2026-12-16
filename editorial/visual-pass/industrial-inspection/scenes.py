import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('industrial-inspection')
img_norm = ns['img_norm']
img_bad = ns['img_bad']
t99 = float(ns['t99'])
t_norm = float(ns['t_norm'])
auroc_fn = ns['auroc']

OUT = R / 'public' / 'anim' / 'industrial-inspection'


def scene_threshold_tradeoff_on_the_line():
    auc_val = float(auroc_fn(img_norm, img_bad))   # 0.988

    frr_99 = float(np.mean(img_norm >= t99))       # 0.234
    rec_99 = float(np.mean(img_bad >= t99))        # 0.99
    fr_cnt_99 = int(round(9900 * frr_99))          # 2314
    esc_cnt_99 = int(round(100 * (1 - rec_99)))    # 1
    cost_99 = int(round(fr_cnt_99 + 50 * esc_cnt_99))   # 2364

    frr_nm = float(np.mean(img_norm >= t_norm))    # 0.004
    rec_nm = float(np.mean(img_bad >= t_norm))     # 0.84
    fr_cnt_nm = int(round(9900 * frr_nm))          # 37
    esc_cnt_nm = int(round(100 * (1 - rec_nm)))    # 16
    cost_nm = int(round(fr_cnt_nm + 50 * esc_cnt_nm))   # 837

    frr_pct_99 = frr_99 * 100.0   # 23.4%

    sc = Scene(bi('High inspection score, hard reject cut-off',
                  '质检排序分很高，产线剔除线却难划'), h=256)

    # Anomaly-score axis from 0.44 to 0.84
    smin, smax = 0.44, 0.84
    gx0, gx1 = 38.0, 366.0

    def Xs(s):
        s_cl = min(max(float(s), smin), smax)
        return gx0 + (s_cl - smin) / (smax - smin) * (gx1 - gx0)

    y_axis = 178.0
    sc.line('s-ax', gx0, y_axis, gx1, y_axis, color=GREY, sw=1.4, o=0)
    for ti, tv in enumerate((0.5, 0.6, 0.7, 0.8)):
        tx = Xs(tv)
        sc.line(f'stk-{ti}', tx, y_axis, tx, y_axis + 5, color=GREY, sw=1.4, o=0)
        sc.text(f'stl-{ti}', tx, y_axis + 20, f'{tv:.1f}', size=13, color=GREY, o=0)
    sc.text('xl', 202, 244, bi('anomaly score (distance from good patches)', '异常分（与合格图像块的最近距离）'),
            size=13, color=GREY, o=0)

    # Smooth histogram bars for 800 good parts (blue) and 100 defective parts (red)
    edges = np.linspace(smin, smax, 21)
    h_good, _ = np.histogram(np.clip(img_norm, smin, smax - 1e-6), bins=edges)
    h_bad, _ = np.histogram(np.clip(img_bad, smin, smax - 1e-6), bins=edges)
    # Normalise each group's peak height for clear visual overlap on the score axis
    g_scale = 88.0 / max(int(h_good.max()), 1)
    b_scale = 68.0 / max(int(h_bad.max()), 1)
    bw = (gx1 - gx0) / 20.0 - 2.0

    good_ids, bad_ids = [], []
    for i in range(20):
        bx = gx0 + i * ((gx1 - gx0) / 20.0) + 1.0
        if h_good[i] > 0:
            gh = max(2.0, float(h_good[i]) * g_scale)
            gid = f'hg-{i}'
            sc.rect(gid, bx, y_axis - gh, bw, gh, fill=BLUE, rx=2, o=0)
            good_ids.append((gid, float(0.5 * (edges[i] + edges[i + 1]))))
        if h_bad[i] > 0:
            bh = max(2.0, float(h_bad[i]) * b_scale)
            bid = f'hb-{i}'
            sc.rect(bid, bx, y_axis - bh, bw, bh, fill=RED, rx=2, o=0)
            bad_ids.append((bid, float(0.5 * (edges[i] + edges[i + 1]))))

    sc.text('lbl-good', 20, 72, bi('good (99%)', '合格品 (99%)'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('lbl-bad', 292, 92, bi('defects (1%)', '次品（占 1%）'),
            size=13, color=RED, weight=700, o=0)

    # Vertical threshold cut-off line + top live cost readout
    sc.line('thr-ln', Xs(t99), 48, Xs(t99), y_axis + 4, color=YELLOW, sw=2.4, dash='4 3', o=0)
    sc.text('badge', 202, 26,
            bi(f'ranking AUROC = {auc_val:.3f} across all cut-offs',
               f'整体排序指标 AUROC = {auc_val:.3f}'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Good vs defective score distributions overlap in the tail despite 0.988 AUROC
    s1 = {'s-ax': {'o': 1}, 'xl': {'o': 1},
          'lbl-good': {'o': 1, 'fill': YELLOW}, 'lbl-bad': {'o': 1, 'fill': YELLOW},
          'badge': {'o': 1, 'fill': YELLOW}}
    for ti in range(4):
        s1[f'stk-{ti}'] = {'o': 1}
        s1[f'stl-{ti}'] = {'o': 1}
    for gid, _ in good_ids:
        s1[gid] = {'o': 0.72}
    for bid, _ in bad_ids:
        s1[bid] = {'o': 0.72}
    sc.change(bi(f'In this invented line, comparing patches against good parts gives {auc_val:.3f} ranking AUROC, yet subtle defects overlap the tail of good parts.',
                 f'在这条虚构产线上，与合格图像块比对能拿到 {auc_val:.3f} 的排序 AUROC，但细微缺陷的分值仍与合格品尾部重叠。'), s1)

    # Step 2: Low threshold t = 0.568 catches 99% of defects, but falsely rejects 23.4% of good parts (2,314 of 10,000!)
    s2 = {'lbl-good': {'fill': BLUE}, 'lbl-bad': {'fill': RED},
          'thr-ln': {'o': 1, 'stroke': YELLOW},
          'badge': {'fill': YELLOW,
                    'text': bi(f'✗ cut-off {t99:.3f}: {fr_cnt_99} false rejects, {esc_cnt_99} escape (cost {cost_99})',
                               f'✗ 阈值 {t99:.3f}：误拒 {fr_cnt_99} 件，漏检 {esc_cnt_99} 件（成本 {cost_99}）')}}
    for gid, mid in good_ids:
        s2[gid] = {'fill': YELLOW if mid >= t99 else BLUE, 'o': 0.88 if mid >= t99 else 0.55}
    sc.change(bi(f'Setting the cut-off at {t99:.3f} catches 99% of defects, but rejects {frr_pct_99:.1f}% of good parts.',
                 f'把剔除线设在 {t99:.3f} 能拦住 99% 的次品，却会误拒 {frr_pct_99:.1f}% 的合格品。'), s2)

    # Step 3: Sliding cut-off up to normal-only 99.5% quantile (0.625) slashes false rejects to 37, trading 16 escapes
    s3 = {'thr-ln': {'x1': Xs(t_norm), 'x2': Xs(t_norm), 'stroke': YELLOW},
          'badge': {'fill': YELLOW,
                    'text': bi(f'✓ cut-off {t_norm:.3f}: {fr_cnt_nm} false rejects, {esc_cnt_nm} escapes (cost {cost_nm})',
                               f'✓ 阈值 {t_norm:.3f}：误拒 {fr_cnt_nm} 件，漏检 {esc_cnt_nm} 件（成本 {cost_nm}）')}}
    for gid, mid in good_ids:
        s3[gid] = {'fill': BLUE, 'o': 0.72}
    for bid, mid in bad_ids:
        s3[bid] = {'fill': YELLOW if mid < t_norm else RED, 'o': 0.9 if mid < t_norm else 0.72}
    sc.change(bi(f'Raising the cut-off to {t_norm:.3f} cuts false rejects to {fr_cnt_nm} per 10,000 parts, while {esc_cnt_nm} subtle defects escape.',
                 f'把剔除线移高到 {t_norm:.3f} 后，误拒骤降至 {fr_cnt_nm} 件，但会放过 {esc_cnt_nm} 件细微缺陷。'), s3)

    # Step 4: Takeaway
    s4 = {'thr-ln': {'stroke': TEAL}, 'badge': {'fill': TEAL}}
    for bid, _ in bad_ids:
        s4[bid] = {'fill': RED, 'o': 0.72}
    sc.change(bi('A high ranking score is not a line decision: when good parts are 99% of output, threshold choice rules real cost.',
                 '高排序分不等于产线决策：当合格品占到 99% 时，阈值划在哪里直接决定误拒与漏检的真实成本。'), s4)

    return sc


dims = {'threshold-tradeoff-on-the-line': scene_threshold_tradeoff_on_the_line().write(OUT, 'threshold-tradeoff-on-the-line')}
print(json.dumps(dims))
