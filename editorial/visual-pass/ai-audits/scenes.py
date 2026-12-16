import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np

ns = article_ns('ai-audits')
make_service = ns['make_service']
perm_p_paired = ns['perm_p_paired']
perm_p_unpaired = ns['perm_p_unpaired']
N_FEAT = int(ns['N_FEAT'])

probes = [10, 20, 40, 80, 160]
p_pair, p_unp, p_fair = [], [], []
sim = np.random.default_rng(2)
for n in probes:
    hits = np.zeros(3)
    for r in range(200):
        biased = make_service(0.4, 1000 + r)
        fair = make_service(0.0, 5000 + r)
        x = sim.normal(0.0, 1.0, (n, N_FEAT))
        hits[0] += perm_p_paired(biased(x, 1.0) - biased(x, 0.0), sim, 500) < 0.05
        xa = sim.normal(0.0, 1.0, (n, N_FEAT))
        xb = sim.normal(0.0, 1.0, (n, N_FEAT))
        hits[1] += perm_p_unpaired(biased(xb, 1.0), biased(xa, 0.0), sim, 500) < 0.05
        hits[2] += perm_p_paired(fair(x, 1.0) - fair(x, 0.0), sim, 500) < 0.05
    p_pair.append(float(hits[0] / 200.0) * 100.0)
    p_unp.append(float(hits[1] / 200.0) * 100.0)
    p_fair.append(float(hits[2] / 200.0) * 100.0)

min_fair, max_fair = min(p_fair), max(p_fair)

OUT = R / 'public' / 'anim' / 'ai-audits'
dims = {}


def scene_paired_audit_power():
    sc = Scene(bi('Why matched pairs catch bias faster',
                  '为什么配对测试能更快抓出隐藏偏差'), h=252)

    # Evenly spaced log2 axis: i = 0, 1, 2, 3, 4 correspond to 10, 20, 40, 80, 160 probes
    ax = Axes(sc, 'ax', x=46, y=20, w=196, h=166,
              xlim=(-0.15, 4.15), ylim=(0, 104),
              xticks=[], yticks=[0, 50, 100],
              xlabel=bi('profiles tested per group', '每组测试的画像份数'),
              shown=False)

    xt_ids = []
    for idx, n_val in enumerate(probes):
        xt_ids.append(sc.text(f'xt-{n_val}', ax.X(idx), 20 + 166 + 17, str(n_val), size=13, color=GREY, o=0))

    # 5% false-alarm reference line
    sc.line('ln-5', ax.X(-0.15), ax.Y(5.0), ax.X(4.15), ax.Y(5.0),
            color=DIM, sw=1.4, dash='4 3', o=0)

    pts_pair = [(ax.X(i), ax.Y(v)) for i, v in enumerate(p_pair)]
    pts_unp = [(ax.X(i), ax.Y(v)) for i, v in enumerate(p_unp)]
    pts_fair = [(ax.X(i), ax.Y(v)) for i, v in enumerate(p_fair)]

    sc.polyline('cur-pair', pts_pair, color=TEAL, sw=2.6, o=0)
    sc.polyline('cur-unp', pts_unp, color=BLUE, sw=2.4, dash='5 3', o=0)
    sc.polyline('cur-fair', pts_fair, color=GREY, sw=2.0, o=0)

    for i, (px, py) in enumerate(pts_pair):
        sc.circle(f'pp-{i}', px, py, 4.5, fill=TEAL, o=0)
    for i, (px, py) in enumerate(pts_unp):
        sc.circle(f'pu-{i}', px, py, 4.3, fill=BLUE, o=0)
    for i, (px, py) in enumerate(pts_fair):
        sc.circle(f'pf-{i}', px, py, 3.6, fill=GREY, o=0)

    # Right-margin labels (x = 250..394, zero plot collisions)
    sc.text('lbl-pair', 250, 34,
            bi(f'✓ paired: {p_pair[-1]:.1f}%', f'✓ 配对测试：{p_pair[-1]:.1f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-unp', 250, 68,
            bi(f'unpaired: {p_unp[-1]:.1f}%', f'非配对：{p_unp[-1]:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-small', 250, 128,
            bi(f'✗ 10 pairs: {p_pair[0]:.1f}%', f'✗ 仅10对：{p_pair[0]:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-fair', 250, 178,
            bi('fair service: ~5%', '公平服务：约 5%'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    # Step 1: Tiny 10-profile audit misses the hidden penalty most of the time
    s1 = ax.show(1)
    for tid in xt_ids:
        s1[tid] = {'o': 1}
    s1.update({
        'pp-0': {'o': 1, 'fill': YELLOW},
        'pu-0': {'o': 1, 'fill': YELLOW},
        'lbl-small': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Invented scoring service with a hidden penalty. With 10 profiles per group, matched pairs catch it {p_pair[0]:.1f}% of the time ({p_unp[0]:.1f}% unmatched).',
                 f'虚构的打分服务藏着一个惩罚。每组只测 10 份画像时，配对测试只有 {p_pair[0]:.1f}% 的概率抓到（非配对 {p_unp[0]:.1f}%）。'), s1)

    # Step 2: Matched pairs climb fast to 90.5% at 40 and 100.0% at 80+
    s2 = {'pu-0': {'fill': BLUE}, 'lbl-small': {'fill': RED},
          'cur-pair': {'o': 1, 'stroke': YELLOW}, 'lbl-pair': {'o': 1, 'fill': YELLOW}}
    for i in range(len(pts_pair)):
        s2[f'pp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Send each profile twice, once as group A and once as B. Differences between profiles cancel: {p_pair[2]:.1f}% caught at 40 pairs, {p_pair[3]:.1f}% at 80.',
                 f'同一份画像分别以 A 组、B 组各测一次，画像之间的差异互相抵消：40 对时抓到 {p_pair[2]:.1f}%，80 对时 {p_pair[3]:.1f}%。'), s2)

    # Step 3: Unmatched profiles with same total call count lag behind
    s3 = {'cur-pair': {'stroke': TEAL}, 'lbl-pair': {'fill': TEAL},
          'cur-unp': {'o': 1, 'stroke': YELLOW}, 'lbl-unp': {'o': 1, 'fill': YELLOW}}
    for i in range(len(pts_pair)):
        s3[f'pp-{i}'] = {'fill': TEAL}
        s3[f'pu-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Same number of calls, but a different profile for each group: profile differences blur the gap. {p_unp[2]:.1f}% caught at 40, {p_unp[4]:.1f}% at 160.',
                 f'调用次数相同，但两组用不同的画像：画像之间的差异会掩盖偏差。40 份抓到 {p_unp[2]:.1f}%，160 份 {p_unp[4]:.1f}%。'), s3)

    # Step 4: Control check on a fair service stays near 5% false-alarm line
    s4 = {'cur-unp': {'stroke': BLUE}, 'lbl-unp': {'fill': BLUE},
          'ln-5': {'o': 1, 'stroke': YELLOW},
          'cur-fair': {'o': 1, 'stroke': YELLOW},
          'lbl-fair': {'o': 1, 'fill': YELLOW}}
    for i in range(len(pts_unp)):
        s4[f'pu-{i}'] = {'fill': BLUE}
        s4[f'pf-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'On a fair service with no penalty, the matched-pair test raises a false alarm only {min_fair:.1f}% to {max_fair:.1f}% of the time, near the expected 5%.',
                 f'在没有惩罚的公平服务上，配对测试的误报率只有 {min_fair:.1f}% 到 {max_fair:.1f}%，接近预期的 5%。'), s4)

    # Step 5: Takeaway frame
    s5 = {'ln-5': {'stroke': DIM}, 'cur-fair': {'stroke': GREY}, 'lbl-fair': {'fill': GREY}}
    for i in range(len(pts_fair)):
        s5[f'pf-{i}'] = {'fill': GREY}
    sc.change(bi('In this small example, matched pairs find a hidden penalty with far fewer calls than separate profiles, but tiny audits often miss it.',
                 '在这个小例子里，配对测试能用少得多的调用抓出隐藏偏差，而样本太小的审计常常漏检。'), s5)

    return sc


dims['paired-audit-power'] = scene_paired_audit_power().write(OUT, 'paired-audit-power')
print(json.dumps(dims))
