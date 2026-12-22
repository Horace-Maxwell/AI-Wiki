import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('speaker-recognition')
d = ns['demo']()

pts = {row['threshold']: row for row in d['curve']['points']}
p_low = pts[0.2]
p_eer = pts[0.5]
p_dcf = pts[0.9]
eer_rate = d['curve']['eer']['rate']
min_dcf = d['curve']['min_dcf']

tgt_scores = [0.9, 0.8, 0.5, 0.2]
non_scores = [0.8, 0.4, 0.3, 0.1]

OUT = R / 'public' / 'anim' / 'speaker-recognition'


def scene_threshold_eer_vs_cost():
    sc = Scene(bi('Where to set the pass mark for a voice',
                  '声音验证的及格线该定在哪'), h=304)

    # Top score line (0.0 to 1.0)
    X0, X1 = 58, 368
    def sx(v):
        return X0 + v * (X1 - X0)

    sc.text('s-hdr', 18, 18, bi('8 trial scores (accept ≥ threshold)', '8 个试验分数（≥ 阈值则接受）'),
            size=13, fill=GREY, anchor='start', o=0)
    sc.line('s-ax', X0, 80, X1, 80, stroke=GREY, sw=1.4, o=0)
    for tv in (0.0, 0.5, 1.0):
        sc.text(f'st-{int(tv*10)}', sx(tv), 97, f'{tv:.1f}', size=13, fill=GREY, o=0)

    # Target dots (top row y=58) & Non-target dots (bottom row y=72)
    sc.text('t-tag', 50, 61, bi('Same', '本人'), size=13, fill=TEAL, anchor='end', weight=700, o=0)
    sc.text('n-tag', 50, 79, bi('Other', '他人'), size=13, fill=RED, anchor='end', weight=700, o=0)
    for i, v in enumerate(tgt_scores):
        sc.circle(f'td-{i}', sx(v), 58, 5.5, fill=TEAL, o=0)
    for i, v in enumerate(non_scores):
        sc.circle(f'nd-{i}', sx(v), 72, 5.5, fill=RED, o=0)

    # Moving vertical threshold line + label
    sc.line('thr', sx(0.2), 44, sx(0.2), 86, stroke=YELLOW, sw=2.2, o=0)
    sc.text('thr-t', sx(0.2), 38, bi('threshold 0.2', '阈值 0.2'), size=13, fill=YELLOW, weight=700, o=0)

    # Two live error bars + normalized cost readout
    BX, BW = 126, 190
    sc.text('l-m', 18, 134, bi('True refused', '本人被拒'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('t-m', BX, 118, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-m', BX, 118, max(2.0, BW * p_low['miss']), 22, fill=BLUE, rx=4, o=0)
    sc.text('v-m', BX + BW + 10, 134, f"{p_low['miss']:.2f}", size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('l-f', 18, 170, bi('Other let in', '他人通过'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('t-f', BX, 154, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-f', BX, 154, max(2.0, BW * p_low['false_alarm']), 22, fill=RED, rx=4, o=0)
    sc.text('v-f', BX + BW + 10, 170, f"{p_low['false_alarm']:.2f}", size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.text('cost-t', 200, 212,
            bi(f"Cost score (1% are true): {p_low['normalized']:.2f}",
               f"成本分（本人占 1%）：{p_low['normalized']:.2f}"),
            size=13, fill=PURPLE, weight=700, o=0)

    # Takeaway bar
    sc.rect('take-box', 18, 244, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 267,
            bi('Here: same scores, new goal, new threshold',
               '本例：分数不变，目标变了，阈值也变'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Low threshold 0.2
    s1 = {
        's-hdr': {'o': 1}, 's-ax': {'o': 1}, 'st-0': {'o': 1}, 'st-5': {'o': 1}, 'st-10': {'o': 1},
        't-tag': {'o': 1}, 'n-tag': {'o': 1},
        'thr': {'o': 1}, 'thr-t': {'o': 1},
        'l-m': {'o': 1}, 't-m': {'o': 1}, 'b-m': {'o': 1}, 'v-m': {'o': 1},
        'l-f': {'o': 1}, 't-f': {'o': 1}, 'b-f': {'o': 1, 'fill': YELLOW}, 'v-f': {'o': 1, 'fill': YELLOW},
        'cost-t': {'o': 1},
    }
    for i in range(4):
        s1[f'td-{i}'] = {'o': 1}; s1[f'nd-{i}'] = {'o': 1}
    sc.change(
        bi("Made-up example: 8 voice clips each get a match score. At threshold 0.2, no true speaker is refused, but 3 of 4 others get in.",
           "虚构例子：8 段语音各得一个匹配分。阈值 0.2 时，本人一个没拒，4 个他人却放进了 3 个。"),
        s1,
    )

    # Step 2: Slide to 0.5 -> EER = 0.25
    sc.change(
        bi("Raise the threshold to 0.5: now 1 in 4 of each kind is judged wrongly. This point, where both error rates match, is the EER.",
           "阈值提到 0.5：两类都是 4 个里错 1 个。两种错误率相等的这一点，叫等错误率。"),
        {
            'thr': {'x1': sx(0.5), 'x2': sx(0.5), 'stroke': YELLOW},
            'thr-t': {'x': sx(0.5), 'text': bi('threshold 0.5', '阈值 0.5'), 'fill': YELLOW},
            'b-m': {'width': max(2.0, BW * p_eer['miss']), 'fill': YELLOW},
            'v-m': {'text': f"{p_eer['miss']:.2f}", 'fill': YELLOW},
            'b-f': {'width': max(2.0, BW * p_eer['false_alarm']), 'fill': YELLOW},
            'v-f': {'text': f"{p_eer['false_alarm']:.2f}", 'fill': YELLOW},
            'cost-t': {'text': bi(f"Cost score (1% are true): {p_eer['normalized']:.2f}",
                                  f"成本分（本人占 1%）：{p_eer['normalized']:.2f}")},
        },
    )

    # Step 3: Under rare-target cost (prior 0.01), 0.5 still costs 2.73
    sc.change(
        bi(f"Now suppose only 1 try in 100 is the true speaker. Threshold 0.5 then gets a cost score of {p_eer['normalized']:.2f}; lower is better.",
           f"现在假设 100 次尝试里只有 1 次是本人。这时阈值 0.5 的成本分是 {p_eer['normalized']:.2f}，越低越好。"),
        {
            'b-m': {'fill': BLUE}, 'v-m': {'fill': BLUE},
            'b-f': {'fill': RED}, 'v-f': {'fill': RED},
            'cost-t': {'fill': YELLOW},
        },
    )

    # Step 4: Slide to 0.9 -> false accept drops to 0.00, cost drops to min 0.75
    sc.change(
        bi(f"Raise it to 0.9: no one else gets in, though 3 of 4 true speakers are refused. The cost score falls to {min_dcf:.2f}, the lowest here.",
           f"提到 0.9：他人一个也进不来，但本人 4 次被拒 3 次。成本分降到 {min_dcf:.2f}，是这里最低的。"),
        {
            'thr': {'x1': sx(0.9), 'x2': sx(0.9), 'stroke': YELLOW},
            'thr-t': {'x': sx(0.9), 'text': bi('threshold 0.9', '阈值 0.9'), 'fill': YELLOW},
            'b-m': {'width': max(2.0, BW * p_dcf['miss']), 'fill': BLUE},
            'v-m': {'text': f"{p_dcf['miss']:.2f}", 'fill': BLUE},
            'b-f': {'width': max(2.0, BW * p_dcf['false_alarm']), 'fill': YELLOW},
            'v-f': {'text': f"{p_dcf['false_alarm']:.2f}", 'fill': YELLOW},
            'cost-t': {'text': bi(f"Cost score (1% are true): {min_dcf:.2f} (min)",
                                  f"成本分（本人占 1%）：{min_dcf:.2f}（最低）"),
                       'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi("In this small example, equal error rates point to 0.5, but with rare true speakers and these costs, 0.9 is cheaper.",
           "在这个小例子里，两种错误率在 0.5 处相等；但本人很少时，按这组代价 0.9 更划算。"),
        {
            'thr': {'stroke': TEAL}, 'thr-t': {'fill': TEAL},
            'b-f': {'fill': RED}, 'v-f': {'fill': RED},
            'cost-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'threshold-eer-vs-cost': scene_threshold_eer_vs_cost().write(OUT, 'threshold-eer-vs-cost')}
print(json.dumps(dims))
