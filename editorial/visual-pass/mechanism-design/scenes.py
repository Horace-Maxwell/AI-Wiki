import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mechanism-design')
proj = ns['proj']
values = ns['values']
vcg = ns['vcg']
utilities = ns['utilities']
collude = ns['collude']

v1, v2, v3 = values[0]['build'], values[1]['build'], values[2]['skip']  # 120, 70, 160
tot_build = v1 + v2                                                     # 190
chosen, pay = vcg(proj, values)                                         # [90, 40, 0]
utils = utilities(values, chosen, pay)                                  # [30, 30, 0]
_, pay_col = vcg(proj, collude)                                         # [0, 0, 0]

OUT = R / 'public' / 'anim' / 'mechanism-design'
dims = {}


def scene_footbridge_vcg():
    sc = Scene(bi('Paying the harm your vote causes others',
                  '只按给他人造成的损失付费，诚实最优'), h=256)

    # Top comparison: Build (120 + 70 = 190) vs Skip (160)
    bx, scale = 92, 1.05  # 190 -> ~200 px
    sc.text('l-bld', bx - 8, 34, bi('Build', '建桥'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-n1', bx, 18, v1 * scale, 22, fill=BLUE, rx=3, o=0)
    sc.rect('b-n2', bx + v1 * scale + 2, 18, v2 * scale - 2, 22, fill=TEAL, rx=3, o=0)
    sc.text('v-bld', bx + tot_build * scale + 8, 34, str(tot_build),
            size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('l-skp', bx - 8, 66, bi('Skip', '不建'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-n3', bx, 50, v3 * scale, 22, fill=PURPLE, rx=3, o=0)
    sc.text('v-skp', bx + v3 * scale + 8, 66, str(v3),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Bottom: Three neighbor payment & net-gain cards
    cards = [
        ('1', 20, bi('Neighbor 1', '邻居 1'), pay[0], utils[0]),
        ('2', 146, bi('Neighbor 2', '邻居 2'), pay[1], utils[1]),
        ('3', 272, bi('Neighbor 3', '邻居 3'), pay[2], utils[2]),
    ]
    for k, x, title, p_val, u_val in cards:
        sc.rect(f'c-{k}', x, 102, 108, 122, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)
        sc.text(f'h-{k}', x + 54, 126, title, size=13, color=GREY, weight=600, o=0)
        sc.text(f'p-{k}', x + 54, 162, bi(f'Pays {p_val}', f'付费 {p_val}'),
                size=14, color=WHITE, weight=700, o=0)
        sc.text(f'u-{k}', x + 54, 198, bi(f'Net +{u_val}', f'净得 +{u_val}'),
                size=13, color=TEAL, weight=600, o=0)

    # Step 1: Total benefit 120 + 70 = 190 beats harm 160 -> Build wins
    sc.change(bi(f'Made-up example: two neighbors value a bridge at {v1} and {v2} ({tot_build} in all); the third values skipping it at {v3}. Build wins.',
                 f'虚构例子：两户邻居对建桥估值 {v1} 和 {v2}（共 {tot_build}），第三户对不建估值 {v3}；总收益更高，决定建桥。'), {
        'l-bld': {'o': 1, 'fill': YELLOW}, 'b-n1': {'o': 1}, 'b-n2': {'o': 1}, 'v-bld': {'o': 1, 'fill': YELLOW},
        'l-skp': {'o': 1}, 'b-n3': {'o': 1}, 'v-skp': {'o': 1},
    })

    # Step 2: Neighbor 1 is pivotal — without them 70 < 160, so they pay 160 - 70 = 90 (net +30)
    sc.change(bi(f'Without the first neighbor, skip wins ({v3} vs {v2}). That neighbor tips the vote and pays the {pay[0]} gap, keeping {utils[0]}.',
                 f'若去掉第一位邻居，不建会胜出（{v3} 对 {v2}）；该户扭转了结果，只需支付差额 {pay[0]}，净得 {utils[0]}。'), {
        'l-bld': {'fill': WHITE}, 'v-bld': {'fill': TEAL},
        'c-1': {'o': 1, 'stroke': YELLOW}, 'h-1': {'o': 1},
        'p-1': {'o': 1, 'fill': YELLOW}, 'u-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Neighbor 2 pays 160 - 120 = 40; Neighbor 3 pays 0 -> solo truth-telling cannot be beaten
    sc.change(bi(f'Neighbor 2 similarly pays {pay[1]} and neighbor 3 pays {pay[2]}. Since your fee uses only others\' reports, solo lying never helps.',
                 f'同理邻居 2 付 {pay[1]}，未改变结果的邻居 3 付 {pay[2]}。因费用只取决于他人报价，单独撒谎无利可图。'), {
        'c-1': {'stroke': TEAL}, 'p-1': {'fill': WHITE}, 'u-1': {'fill': TEAL},
        'c-2': {'o': 1, 'stroke': YELLOW}, 'h-2': {'o': 1},
        'p-2': {'o': 1, 'fill': YELLOW}, 'u-2': {'o': 1, 'fill': YELLOW},
        'c-3': {'o': 1, 'stroke': YELLOW}, 'h-3': {'o': 1},
        'p-3': {'o': 1, 'fill': YELLOW}, 'u-3': {'o': 1, 'fill': GREY},
    })

    # Step 4: Collusion trap — if neighbors 1 & 2 both inflate by +100, neither is pivotal and both pay 0!
    sc.change(bi('Truthfulness covers only solo moves: if neighbors 1 and 2 collude and both add 100, neither looks decisive and both pay 0.',
                 '防操纵只防单人偏离：若邻居 1 和 2 合谋各虚报高 100，两人都不再显得关键，付费双双降为 0。'), {
        'c-2': {'stroke': YELLOW}, 'c-1': {'stroke': YELLOW},
        'c-3': {'stroke': DIM}, 'p-3': {'fill': GREY},
        'p-1': {'fill': YELLOW, 'text': bi(f'Pays {pay_col[0]} !', f'付费 {pay_col[0]} !')},
        'u-1': {'fill': YELLOW, 'text': bi(f'Net +{v1}', f'净得 +{v1}')},
        'p-2': {'fill': YELLOW, 'text': bi(f'Pays {pay_col[1]} !', f'付费 {pay_col[1]} !')},
        'u-2': {'fill': YELLOW, 'text': bi(f'Net +{v2}', f'净得 +{v2}')},
    })

    # Step 5: Takeaway — restore honest VCG fees in Teal and mark collusion caveat
    sc.change(bi('Well-chosen payment rules make solo honesty the best play, yet designers must still guard against group collusion.',
                 '精巧的支付规则能让单人如实报价成为最优策略，但设计者仍须防范群体合谋。'), {
        'c-1': {'stroke': TEAL}, 'c-2': {'stroke': TEAL},
        'p-1': {'fill': WHITE, 'text': bi(f'Pays {pay[0]}', f'付费 {pay[0]}')},
        'u-1': {'fill': TEAL, 'text': bi(f'Net +{utils[0]}', f'净得 +{utils[0]}')},
        'p-2': {'fill': WHITE, 'text': bi(f'Pays {pay[1]}', f'付费 {pay[1]}')},
        'u-2': {'fill': TEAL, 'text': bi(f'Net +{utils[1]}', f'净得 +{utils[1]}')},
    })

    return sc


dims['footbridge-vcg'] = scene_footbridge_vcg().write(OUT, 'footbridge-vcg')
print(json.dumps(dims))
