import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('auctions')
exact_moments = ns['exact_moments']
reserve_revenue = ns['reserve_revenue']
fpa_utility = ns['fpa_utility']

n3 = 3
val = F(3, 5)                                            # 0.60
fpa_bid = F(n3 - 1, n3) * val                            # 0.40
v_num, b_num = float(val), float(fpa_bid)                # 0.6, 0.4

sm3, sv3, fm3, fv3 = exact_moments(n3)
mean3 = float(sm3)                                       # 0.50
sd_spa = round(math.sqrt(float(sv3)), 2)                 # 0.22
sd_fpa = round(math.sqrt(float(fv3)), 2)                 # 0.13
var_ratio = int(sv3 / fv3)                               # 3

rev_2_no = round(float(reserve_revenue(2, 0)), 2)        # 0.33
rev_2_res = round(float(reserve_revenue(2, F(1, 2))), 2) # 0.42
rev_3_no = round(float(reserve_revenue(3, 0)), 2)        # 0.50

OUT = R / 'public' / 'anim' / 'auctions'
dims = {}


def scene_revenue_equivalence_and_shading():
    sc = Scene(bi('Different bidding rules, same average revenue',
                  '出价策略迥异，卖方期望收入却相同'), h=262)

    # Shared horizontal price/value ruler [0 .. 1.0] -> x = 144 .. 344 (200 px)
    bx, scale = 144, 200.0

    def X(v):
        return bx + v * scale

    # Group 1: Bidder with true value 0.60 (3 bidders)
    sc.text('l-spa', bx - 8, 36, bi('2nd-price bid', '次价拍卖出价'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('b-spa', bx, 20, v_num * scale, 20, fill=YELLOW, rx=3, o=0)
    sc.text('v-spa', X(v_num) + 8, 36, f'{v_num:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('l-fpa', bx - 8, 72, bi('1st-price bid', '首价拍卖出价'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('b-fpa', bx, 56, v_num * scale, 20, fill=YELLOW, rx=3, o=0)
    sc.text('v-fpa', X(b_num) + 8, 72, f'{b_num:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Group 2: Seller average revenue (0.50 in both!) + +/- 1 SD spread bars
    sc.text('l-rs', bx - 8, 122, bi('2nd-price rev', '次价卖方收入'), size=13, color=WHITE, anchor='end', o=0)
    sc.line('w-rs', X(mean3 - sd_spa), 117, X(mean3 + sd_spa), 117, stroke=YELLOW, width=3.0, o=0)
    sc.circle('d-rs', X(mean3), 117, 5.5, fill=YELLOW, o=0)
    sc.text('v-rs', X(mean3 + sd_spa) + 8, 122, f'{mean3:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    sc.text('l-rf', bx - 8, 156, bi('1st-price rev', '首价卖方收入'), size=13, color=WHITE, anchor='end', o=0)
    sc.line('w-rf', X(mean3 - sd_fpa), 151, X(mean3 + sd_fpa), 151, stroke=YELLOW, width=3.0, o=0)
    sc.circle('d-rf', X(mean3), 151, 5.5, fill=YELLOW, o=0)
    sc.text('v-rf', X(mean3 + sd_fpa) + 8, 156, f'{mean3:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Group 3: 2 bidders + reserve 0.50 (0.42) vs 3rd bidder (0.50)
    sc.text('l-res', bx - 8, 204, bi('2 bidders + floor', '两人设保留价'), size=13, color=WHITE, anchor='end', o=0)
    sc.rect('b-res', bx, 188, rev_2_no * scale, 20, fill=YELLOW, rx=3, o=0)
    sc.text('v-res', X(rev_2_res) + 8, 204, f'{rev_2_res:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Bottom 0 .. 1.0 ruler
    sc.line('ax', bx, 226, bx + scale, 226, stroke=DIM, width=1.4, o=0)
    for idx, tv in enumerate((0.0, 0.5, 1.0)):
        sc.text(f'tk-{idx}', X(tv), 244, f'{tv:.1f}', size=13, color=GREY, o=0)

    # Step 1: Second-price truthful bid = 0.60
    sc.change(bi(f'With 3 bidders and uniform values, someone valuing the item at {v_num:.2f} bids truthfully ({v_num:.2f}) in a second-price auction.',
                 f'3 名竞拍者估值均匀分布时，估值为 {v_num:.2f} 的买家在次价拍卖中直接如实出价 {v_num:.2f}。'), {
        'ax': {'o': 1}, 'tk-0': {'o': 1}, 'tk-1': {'o': 1}, 'tk-2': {'o': 1},
        'l-spa': {'o': 1, 'fill': YELLOW}, 'b-spa': {'o': 1, 'fill': YELLOW}, 'v-spa': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: First-price bid shades down from 0.60 to 0.40 (2/3 of value)
    sc.change(bi(f'In a first-price auction, winners pay their own bid, so the same bidder shades down to two-thirds: {b_num:.2f}.',
                 f'在赢家付自己出价的首价拍卖中，同一买家会把出价压低到真实价值的三分之二：{b_num:.2f}。'), {
        'l-spa': {'fill': WHITE}, 'b-spa': {'fill': BLUE}, 'v-spa': {'fill': BLUE},
        'l-fpa': {'o': 1, 'fill': YELLOW},
        'b-fpa': {'o': 1, 'width': b_num * scale, 'fill': YELLOW},
        'v-fpa': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Revenue equivalence — both formats average 0.50, though 2nd-price variance is 3x wider
    sc.change(bi(f'Shading offsets paying the top bid: both rules average {mean3:.2f} seller revenue, though second-price spread is {var_ratio}x wider in variance.',
                 f'压价恰好抵消付最高价：两种规则卖方平均收入同为 {mean3:.2f}，但次价拍卖的收入方差大 {var_ratio} 倍。'), {
        'l-fpa': {'fill': WHITE}, 'b-fpa': {'fill': PURPLE}, 'v-fpa': {'fill': PURPLE},
        'l-rs': {'o': 1, 'fill': YELLOW}, 'w-rs': {'o': 1, 'stroke': YELLOW}, 'd-rs': {'o': 1, 'fill': YELLOW}, 'v-rs': {'o': 1, 'fill': YELLOW},
        'l-rf': {'o': 1, 'fill': YELLOW}, 'w-rf': {'o': 1, 'stroke': YELLOW}, 'd-rf': {'o': 1, 'fill': YELLOW}, 'v-rf': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reserve price with 2 bidders lifts 0.33 -> 0.42, still below adding a 3rd bidder (0.50)
    sc.change(bi(f'With two bidders, a 0.50 floor price lifts revenue from {rev_2_no:.2f} to {rev_2_res:.2f}—still less than adding a third bidder ({rev_3_no:.2f}).',
                 f'若只有两人竞拍，设 0.50 保留价能把均收从 {rev_2_no:.2f} 提到 {rev_2_res:.2f}，但仍不如吸引第三名买家（{rev_3_no:.2f}）。'), {
        'l-rs': {'fill': WHITE}, 'w-rs': {'stroke': TEAL}, 'd-rs': {'fill': TEAL}, 'v-rs': {'fill': TEAL},
        'l-rf': {'fill': WHITE}, 'w-rf': {'stroke': TEAL}, 'd-rf': {'fill': TEAL}, 'v-rf': {'fill': TEAL},
        'l-res': {'o': 1, 'fill': YELLOW},
        'b-res': {'o': 1, 'width': rev_2_res * scale, 'fill': YELLOW},
        'v-res': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Bidders adapt to the payment rule: compare auctions at their equilibria, and check risk and competition as well as the average.',
                 '买家会随规则调整出价：比较拍卖须看均衡表现，除了均值还要看收入波动与竞争人数。'), {
        'l-res': {'fill': WHITE}, 'b-res': {'fill': TEAL}, 'v-res': {'fill': TEAL},
    })

    return sc


dims['revenue-equivalence-and-shading'] = scene_revenue_equivalence_and_shading().write(OUT, 'revenue-equivalence-and-shading')
print(json.dumps(dims))
