import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('human-evaluation')
names = ns['names']
bt = ns['bt']
finals = ns['finals']
wrong_share = float(ns['wrong'])
boot = ns['boot']
n_votes = int(ns['T'])

elo_sds = finals.std(0)
elo_run = finals[0]
# Find one ordering from finals where B and C (or A, B, C) flip relative to Bradley-Terry
flip_idx = next(i for i, f in enumerate(finals) if f[1] > f[2])
elo_flip = finals[flip_idx]

wrong_pct = int(round(wrong_share * 100))
cb_lo, cb_hi = [int(round(v)) for v in np.percentile(boot[:, 2] - boot[:, 1], [2.5, 97.5])]
sd_hi = int(round(elo_sds.max()))

OUT = R / 'public' / 'anim' / 'human-evaluation'
dims = {}


def scene_bradley_terry_vs_elo():
    sc = Scene(bi('Why vote order shakes Elo ratings',
                  '为什么投票顺序会摇晃 Elo 排名'), h=290)

    # Horizontal rating axis from 840 to 1220 for systems A..E
    x0_ax, w_ax = 62, 306
    r_lo, r_hi = 840.0, 1220.0

    def X(v):
        return x0_ax + (v - r_lo) / (r_hi - r_lo) * w_ax

    sc.line('ax-ln', x0_ax, 198, x0_ax + w_ax, 198, color=GREY, sw=1.4, o=0)
    for tv in (900, 1000, 1100, 1200):
        sc.text(f'xt-{tv}', X(tv), 215, str(tv), size=13, color=GREY, o=0)

    # 5 rows from top (E, strongest) to bottom (A, weakest)
    order_rows = [4, 3, 2, 1, 0]
    for row_k, idx in enumerate(order_rows):
        ry = 44 + row_k * 32
        nm = names[idx]
        sc.text(f'nm-{idx}', 38, ry + 5, nm, size=14, color=WHITE, weight=700, o=0)
        # Elo +/- 1 SD spread bar across 200 vote orders (K=32)
        m_v, s_v = float(finals[:, idx].mean()), float(elo_sds[idx])
        sc.line(f'sp-{idx}', X(m_v - s_v), ry, X(m_v + s_v), ry, color=RED, sw=3.2, o=0)
        # Bradley-Terry fixed point dot
        sc.circle(f'bt-{idx}', X(float(bt[idx])), ry, 5.2, fill=TEAL, o=0)
        # Elo single-order dot
        sc.circle(f'el-{idx}', X(float(bt[idx])), ry, 4.6, fill=RED, o=0)

    # Tie bracket / highlight box around C and B (row_k = 2 and 3 -> y = 108 and 140)
    sc.rect('tie-box', X(float(bt[1])) - 18, 96, X(float(bt[2])) - X(float(bt[1])) + 36, 58,
            fill='none', stroke=YELLOW, sw=1.8, rx=6, o=0)
    sc.text('tie-lbl', X(float(bt[2])) + 26, 129,
            bi(f'C−B: {cb_lo} to +{cb_hi} (tie)', f'C−B：{cb_lo} 至 +{cb_hi}（并列）'),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('top-note', 215, 22,
            bi(f'Elo ranking differs in {wrong_pct}% of shuffles ✗', f'打乱顺序后 Elo 名次有 {wrong_pct}% 不同 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Fit all votes together and report intervals',
               '把全部成对投票一起拟合，并报告置信区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fit Bradley-Terry to all 2,000 pairwise votes at once
    s1 = {'ax-ln': {'o': 1}}
    for tv in (900, 1000, 1100, 1200):
        s1[f'xt-{tv}'] = {'o': 1}
    for idx in range(5):
        s1[f'nm-{idx}'] = {'o': 1}
        s1[f'bt-{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Five chatbots get {n_votes} simulated side-by-side votes. Fitting all votes together (Bradley–Terry) gives one fixed score each.',
                 f'五个模型得到 {n_votes} 张模拟的成对选票。把所有选票合在一起拟合（Bradley–Terry），各自得出唯一固定的分数。'), s1)

    # Step 2: Replay the SAME 2,000 votes one by one with Elo (K=32) -> C and B swap!
    s2 = {}
    for idx in range(5):
        s2[f'bt-{idx}'] = {'fill': TEAL}
        s2[f'el-{idx}'] = {'o': 1, 'cx': X(float(elo_flip[idx])), 'fill': YELLOW}
    sc.change(bi('Replaying the same votes one by one with Elo shifts the scores; in this one order it puts B ahead of C.',
                 '把完全相同的选票按某一种顺序逐张用 Elo 更新，分数就会偏移——这里仅因顺序就把 B 排到了 C 前面。'), s2)

    # Step 3: Show spread across 200 shuffles (SD up to 50, flips order 78% of the time)
    s3 = {'top-note': {'o': 1, 'fill': YELLOW}}
    for idx in range(5):
        s3[f'el-{idx}'] = {'cx': X(float(elo_run[idx])), 'fill': RED}
        s3[f'sp-{idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Across 200 shuffles of the same votes, Elo scores wander by tens of points, and its ranking differs from the fixed one {wrong_pct}% of the time.',
                 f'把同一批选票重排 200 次，Elo 分数会摇晃几十分，名次在 {wrong_pct}% 的顺序下与固定结果不同。'), s3)

    # Step 4: Bootstrap uncertainty on Bradley-Terry shows C and B (-13 to +46) are tied
    s4 = {'top-note': {'fill': RED}, 'tie-box': {'o': 1, 'stroke': YELLOW}, 'tie-lbl': {'o': 1, 'fill': YELLOW}}
    for idx in range(5):
        s4[f'sp-{idx}'] = {'o': 0.35, 'stroke': RED}
        s4[f'el-{idx}'] = {'o': 0}
    sc.change(bi(f'Order-free fitting still needs error bars: the gap C minus B spans {cb_lo} to +{cb_hi}, crossing zero, so B and C are tied.',
                 f'不挑顺序的拟合仍需看误差范围：C 减 B 的区间为 {cb_lo} 到 +{cb_hi}（跨过零），应报为并列。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this simulation, side-by-side votes avoid each rater’s private scale; fit all votes at once and call overlapping intervals ties.',
                 '在这个模拟里，成对比较绕开了评分者各自的标尺；应整体拟合全部选票，并把区间重叠的模型视作并列。'), {
        'tie-box': {'stroke': TEAL},
        'tie-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('bradley-terry-vs-elo', scene_bradley_terry_vs_elo)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
