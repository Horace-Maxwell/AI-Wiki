import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

own_f, own_i = 20, 80
seats_total = 5
a_f, a_i = 1, 4
b_f, b_i = 3, 2

OUT = R / 'public' / 'anim' / 'openai-history'
dims = {}


def scene_governance_vs_evidence():
    sc = Scene(bi('Ownership, board control, and evidence',
                  '经济权益、董事会控制与技术证据'), h=256)

    bar_x, bar_y, bar_w, bar_h = 24, 40, 352, 22
    wf = bar_w * own_f / (own_f + own_i)
    wi = bar_w - wf

    sc.text('lbl-f', bar_x, 30, bi(f'Foundation {own_f}%', f'基金会 {own_f}%'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-i', bar_x + bar_w, 30, bi(f'Investors {own_i}%', f'投资者 {own_i}%'),
            size=13, fill=PURPLE, anchor='end', weight=700, o=0)
    sc.rect('own-f', bar_x, bar_y, wf, bar_h, fill=BLUE, rx=4, o=0)
    sc.rect('own-i', bar_x + wf, bar_y, wi, bar_h, fill=PURPLE, rx=4, o=0)

    ya, yb = 102, 152
    cxs = [38 + k * 30 for k in range(seats_total)]
    for k, cx in enumerate(cxs):
        col_a = BLUE if k < a_f else PURPLE
        sc.circle(f'sa-{k}', cx, ya, 10, fill=col_a, o=0)
        sc.circle(f'sb-{k}', cx, ya, 10, fill=col_a, o=0)

    sc.text('txt-a', 190, ya + 5,
            bi(f'A ({a_f} vs {a_i}): investors ✓', f'A（{a_f} 对 {a_i}）：投资者多数 ✓'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    sc.text('txt-b', 190, yb + 5,
            bi(f'B ({b_f} vs {b_i}): foundation ✓', f'B（{b_f} 对 {b_i}）：基金会多数 ✓'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    sc.line('sep', 24, 184, 376, 184, stroke=DIM, width=1.4, dash='4 4', o=0)
    sc.rect('tech-box', 24, 198, 352, 40, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('tech-txt', 200, 223,
            bi('Model release well supported? Needs tests', '模型发布站得住脚吗？需看测试与文档'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Economic ownership split (20% vs 80%)
    sc.change(bi('In this invented example, a foundation owns 20% of the value and investors own 80%.',
                 '在这个虚构例子里，基金会拥有 20% 的价值，投资者拥有 80%。'), {
        'lbl-f': {'o': 1, 'fill': YELLOW},
        'lbl-i': {'o': 1, 'fill': YELLOW},
        'own-f': {'o': 1, 'fill': YELLOW},
        'own-i': {'o': 1},
    })

    # Step 2: Rule A -> 1 vs 4 directors (Investors appoint majority)
    s2 = {
        'lbl-f': {'fill': BLUE},
        'lbl-i': {'fill': PURPLE},
        'own-f': {'fill': BLUE},
        'txt-a': {'o': 1, 'fill': YELLOW},
    }
    for k in range(seats_total):
        s2[f'sa-{k}'] = {'o': 1, 'fill': BLUE if k < a_f else YELLOW}
    sc.change(bi('Arrangement A: the foundation picks 1 of the 5 board members and investors pick 4, so investors pick the majority.',
                 '安排 A：基金会选 5 名董事中的 1 名，投资者选 4 名，所以多数董事由投资者选出。'), s2)

    # Step 3: Rule B slides down and flips seats 2 & 3 -> 3 vs 2 (Foundation appoints majority)
    s3 = {'txt-a': {'fill': WHITE}, 'txt-b': {'o': 1, 'fill': YELLOW}}
    for k in range(seats_total):
        s3[f'sa-{k}'] = {'fill': BLUE if k < a_f else PURPLE}
        s3[f'sb-{k}'] = {'o': 1, 'cy': yb, 'fill': YELLOW if k < b_f else PURPLE}
    sc.change(bi('Arrangement B: with the same 20% and 80%, the foundation picks 3 of the 5 board members, the majority.',
                 '安排 B：持股比例同样是 20% 和 80%，基金会却能选 5 名董事中的 3 名，占多数。'), s3)

    # Step 4: Technical evidence is a separate question
    s4 = {
        'txt-b': {'fill': WHITE},
        'sep': {'o': 1},
        'tech-box': {'o': 1, 'stroke': YELLOW},
        'tech-txt': {'o': 1, 'fill': YELLOW},
    }
    for k in range(b_f):
        s4[f'sb-{k}'] = {'fill': BLUE}
    sc.change(bi('Neither ownership shares nor board seats show whether a model release is well supported. That needs tests and documents.',
                 '持股比例和董事席位都不能说明一次模型发布是否站得住脚。那需要测试结果和文档。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this invented example, who owns what, who picks the board and what the evidence says come from different records.',
                 '在这个虚构例子里，谁持有多少、谁选董事会、证据怎么说，要分别看不同的记录。'), {
        'tech-box': {'stroke': TEAL},
        'tech-txt': {'fill': TEAL},
    })

    return sc


dims['governance-vs-evidence'] = scene_governance_vs_evidence().write(OUT, 'governance-vs-evidence')
print(json.dumps(dims))
