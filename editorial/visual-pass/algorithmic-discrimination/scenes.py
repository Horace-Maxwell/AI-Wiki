import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('algorithmic-discrimination')
fit_logistic = ns['fit_logistic']
scores_fn = ns['scores']
feature_sets = ns['feature_sets']
a, past = ns['a'], ns['past']
tr, te = ns['tr'], ns['te']
SELECT = ns['SELECT']

import numpy as np

runs = []
for key in ("A: group, skill, zone, clubs",
            "B: drop group",
            "C: drop group and zone",
            "D: skill only"):
    X = feature_sets[key]
    w = fit_logistic(X[tr], past[tr])
    s = scores_fn(w, X[te])
    cut = np.quantile(s, 1 - SELECT)
    sel = s >= cut
    g = a[te]
    sr0 = float(sel[g == 0].mean())
    sr1 = float(sel[g == 1].mean())
    rat = min(sr0, sr1) / max(sr0, sr1)
    runs.append((sr0 * 100.0, sr1 * 100.0, rat))

(p0_a, p1_a, r_a), (p0_b, p1_b, r_b), (p0_c, p1_c, r_c), (p0_d, p1_d, r_d) = runs
GUIDE = 0.8

OUT = R / 'public' / 'anim' / 'algorithmic-discrimination'
dims = {}


def scene_proxies_keep_disparity():
    sc = Scene(bi('Why deleting the group column leaves bias',
                  '为什么只删掉群体列消除不了差距'), h=256)

    # Left: 4 input feature boxes
    bx, bw, bh = 16, 122, 34
    ys = [24, 72, 120, 168]
    feats = [
        ('grp', bi('✓ group', '✓ 群体列')),
        ('zon', bi('✓ zone', '✓ 居住区')),
        ('clb', bi('✓ 12 clubs', '✓ 12个社团')),
        ('skl', bi('✓ skill', '✓ 真实技能')),
    ]
    for (fid, label), y in zip(feats, ys):
        sc.rect(f'box-{fid}', bx, y, bw, bh, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
        sc.text(f'txt-{fid}', bx + bw / 2, y + bh / 2 + 5, label, size=13, color=WHITE, weight=700, o=0)

    # Right top: group 0 and group 1 selection-rate bars (0% to 50% maps to width 0..176)
    rx, rw = 162, 176

    def rate_w(pct):
        return max(2.0, (pct / 50.0) * rw)

    def ratio_w(r):
        return max(2.0, r * rw)

    sc.text('lbl-g0', rx, 34,
            bi(f'group 0 hired: {p0_a:.1f}%', f'群体 0 录用率：{p0_a:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.rect('trk-g0', rx, 42, rw, 16, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-g0', rx, 42, rate_w(p0_a), 16, fill=BLUE, rx=4, o=0)

    sc.text('lbl-g1', rx, 84,
            bi(f'group 1 hired: {p1_a:.1f}%', f'群体 1 录用率：{p1_a:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.rect('trk-g1', rx, 92, rw, 16, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-g1', rx, 92, rate_w(p1_a), 16, fill=RED, rx=4, o=0)

    # Right bottom: impact ratio bar (0.0 to 1.0 maps to width 0..176) + 0.8 four-fifths guideline
    gx = rx + GUIDE * rw
    sc.text('lbl-guide', gx, 144,
            bi('0.8 guideline', '0.8 参考线'),
            size=13, color=GREY, anchor='middle', weight=600, o=0)
    sc.rect('trk-rat', rx, 162, rw, 20, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-rat', rx, 162, ratio_w(r_a), 20, fill=RED, rx=4, o=0)
    sc.line('ln-guide', gx, 152, gx, 192, color=GREY, sw=1.6, dash='4 3', o=0)

    # Ghost ticks along the ratio bar recording A, B, C ratios as features are dropped
    for tag, rv in (('a', r_a), ('b', r_b), ('c', r_c)):
        tx = rx + rv * rw
        sc.line(f'mk-{tag}', tx, 160, tx, 184, color=GREY, sw=1.5, o=0)

    sc.text('lbl-rat', rx, 208,
            bi(f'✗ hiring ratio: {r_a:.3f}', f'✗ 录用率比值：{r_a:.3f}'),
            size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Model A with all inputs
    s1 = {
        'box-grp': {'o': 1, 'stroke': YELLOW}, 'txt-grp': {'o': 1, 'fill': YELLOW},
        'box-zon': {'o': 1}, 'txt-zon': {'o': 1},
        'box-clb': {'o': 1}, 'txt-clb': {'o': 1},
        'box-skl': {'o': 1}, 'txt-skl': {'o': 1},
        'lbl-g0': {'o': 1}, 'trk-g0': {'o': 1}, 'bar-g0': {'o': 1},
        'lbl-g1': {'o': 1, 'fill': YELLOW}, 'trk-g1': {'o': 1}, 'bar-g1': {'o': 1, 'fill': YELLOW},
        'lbl-guide': {'o': 1}, 'trk-rat': {'o': 1}, 'bar-rat': {'o': 1, 'fill': YELLOW},
        'ln-guide': {'o': 1}, 'lbl-rat': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Made-up data from biased past hires. With every column, the model hires {p0_a:.1f}% of one group but {p1_a:.1f}% of the other: a ratio of {r_a:.3f}.',
                 f'虚构数据，来自带偏见的旧录用记录。用上所有列时，模型录用一组的 {p0_a:.1f}%，另一组只有 {p1_a:.1f}%，比值 {r_a:.3f}。'), s1)

    # Step 2: Drop group -> Model B (ratio 0.641)
    s2 = {
        'box-grp': {'stroke': DIM, 'fill': '#121929'},
        'txt-grp': {'fill': GREY, 'text': bi('✗ group', '✗ 群体列')},
        'box-zon': {'stroke': YELLOW}, 'txt-zon': {'fill': YELLOW},
        'lbl-g0': {'text': bi(f'group 0 hired: {p0_b:.1f}%', f'群体 0 录用率：{p0_b:.1f}%')},
        'bar-g0': {'width': rate_w(p0_b)},
        'lbl-g1': {'fill': BLUE, 'text': bi(f'group 1 hired: {p1_b:.1f}%', f'群体 1 录用率：{p1_b:.1f}%')},
        'bar-g1': {'width': rate_w(p1_b), 'fill': RED},
        'mk-a': {'o': 1},
        'bar-rat': {'width': ratio_w(r_b), 'fill': YELLOW},
        'lbl-rat': {'fill': YELLOW, 'text': bi(f'✗ hiring ratio: {r_b:.3f}', f'✗ 录用率比值：{r_b:.3f}')},
    }
    sc.change(bi(f'Delete the group column and the ratio only rises to {r_b:.3f}. A common rule of thumb treats a ratio under {GUIDE:.1f} as a warning.',
                 f'删掉群体列，比值也只升到 {r_b:.3f}。常见的经验标准把低于 {GUIDE:.1f} 的比值当作警示。'), s2)

    # Step 3: Drop zone too -> Model C (ratio 0.769, 12 clubs still reconstruct group)
    s3 = {
        'box-zon': {'stroke': DIM, 'fill': '#121929'},
        'txt-zon': {'fill': GREY, 'text': bi('✗ zone', '✗ 居住区')},
        'box-clb': {'stroke': YELLOW}, 'txt-clb': {'fill': YELLOW},
        'lbl-g0': {'text': bi(f'group 0 hired: {p0_c:.1f}%', f'群体 0 录用率：{p0_c:.1f}%')},
        'bar-g0': {'width': rate_w(p0_c)},
        'lbl-g1': {'text': bi(f'group 1 hired: {p1_c:.1f}%', f'群体 1 录用率：{p1_c:.1f}%')},
        'bar-g1': {'width': rate_w(p1_c)},
        'mk-b': {'o': 1},
        'bar-rat': {'width': ratio_w(r_c), 'fill': YELLOW},
        'lbl-rat': {'fill': YELLOW, 'text': bi(f'✗ hiring ratio: {r_c:.3f}', f'✗ 录用率比值：{r_c:.3f}')},
    }
    sc.change(bi(f'Delete the zone column too. Twelve weak club columns remain, and together they still hint at the group: ratio {r_c:.3f}.',
                 f'再删掉居住区。还剩 12 个各自很弱的社团列，合起来仍能暗示群体：比值 {r_c:.3f}。'), s3)

    # Step 4: Drop 12 clubs -> Model D (skill only, ratio 0.973)
    s4 = {
        'box-clb': {'stroke': DIM, 'fill': '#121929'},
        'txt-clb': {'fill': GREY, 'text': bi('✗ 12 clubs', '✗ 12个社团')},
        'box-skl': {'stroke': YELLOW}, 'txt-skl': {'fill': YELLOW},
        'lbl-g0': {'text': bi(f'group 0 hired: {p0_d:.1f}%', f'群体 0 录用率：{p0_d:.1f}%')},
        'bar-g0': {'width': rate_w(p0_d)},
        'lbl-g1': {'text': bi(f'group 1 hired: {p1_d:.1f}%', f'群体 1 录用率：{p1_d:.1f}%')},
        'bar-g1': {'width': rate_w(p1_d), 'fill': TEAL},
        'mk-c': {'o': 1},
        'bar-rat': {'width': ratio_w(r_d), 'fill': YELLOW},
        'lbl-rat': {'fill': YELLOW, 'text': bi(f'✓ hiring ratio: {r_d:.3f}', f'✓ 录用率比值：{r_d:.3f}')},
    }
    sc.change(bi(f'Delete all 12 club columns, leaving only skill, and the ratio reaches {r_d:.3f}, above {GUIDE:.1f}.',
                 f'把 12 个社团列也全删掉，只留技能，比值才达到 {r_d:.3f}，高于 {GUIDE:.1f}。'), s4)

    # Step 5: Takeaway frame
    s5 = {
        'box-skl': {'stroke': BLUE}, 'txt-skl': {'fill': WHITE},
        'bar-rat': {'fill': TEAL}, 'lbl-rat': {'fill': TEAL},
    }
    sc.change(bi('In this small example, deleting the group column is not enough, because other columns rebuild it. Real audits do not know the true skill.',
                 '在这个小例子里，只删群体列不够，因为其他列会把它重新拼出来。真实的审计并不知道真实技能。'), s5)

    return sc


dims['proxies-keep-disparity'] = scene_proxies_keep_disparity().write(OUT, 'proxies-keep-disparity')
print(json.dumps(dims))
