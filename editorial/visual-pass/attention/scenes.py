import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('attention')
attend = ns['attend']

keys = [[0], [1]]
values = [[2], [10]]
k0, k1 = keys[0][0], keys[1][0]
v0, v1 = values[0][0], values[1][0]

q_even = 0
out_even_list, w_even = attend([q_even], keys, values)
out_even = int(round(out_even_list[0]))
w_even_0 = F(w_even[0]).limit_denominator(16)
w_even_1 = F(w_even[1]).limit_denominator(16)

q_skew = math.log(3)
out_skew_list, w_skew = attend([q_skew], keys, values)
out_skew = int(round(out_skew_list[0]))
w_skew_0 = F(w_skew[0]).limit_denominator(16)
w_skew_1 = F(w_skew[1]).limit_denominator(16)

OUT = R / 'public' / 'anim' / 'attention'


def scene_query_weighted_blend():
    sc = Scene(bi('How attention blends stored values',
                  '注意力如何按权重混合存储值'), h=256)

    def X(v):
        return 44.0 + (v / 12.0) * 312.0

    # Top query badge and arrows to keys
    sc.rect('q-box', 134, 14, 132, 30, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('q-txt', 200, 34, bi(f'query: {q_even}', f'查询: {q_even}'),
            size=14, fill=YELLOW, weight=700, o=0)
    sc.arrow('q-a0', 164, 48, 106, 74, stroke=GREY, width=1.6, o=0)
    sc.arrow('q-a1', 236, 48, 294, 74, stroke=GREY, width=1.6, o=0)

    # Keys above weight bars
    sc.text('k0-txt', X(v0), 90, bi(f'key {k0}', f'键 {k0}'), size=13, fill=GREY, weight=600, o=0)
    sc.text('k1-txt', X(v1), 90, bi(f'key {k1}', f'键 {k1}'), size=13, fill=GREY, weight=600, o=0)

    # Vertical weight bars (baseline y = 164, full weight 1.0 = 56 px)
    base_y = 164.0
    max_h = 56.0
    h_even_0 = max_h * w_even[0]
    h_even_1 = max_h * w_even[1]
    h_skew_0 = max_h * w_skew[0]
    h_skew_1 = max_h * w_skew[1]

    sc.line('w-base', 64, base_y, 336, base_y, stroke=DIM, width=1.3, o=0)
    sc.rect('wb0', X(v0) - 18, base_y - 1, 36, 1, fill=PURPLE, rx=4, o=0)
    sc.rect('wb1', X(v1) - 18, base_y - 1, 36, 1, fill=PURPLE, rx=4, o=0)
    sc.text('wt0', X(v0), base_y - h_even_0 - 7, f'{w_even_0}', size=14, fill=YELLOW, weight=700, o=0)
    sc.text('wt1', X(v1), base_y - h_even_1 - 7, f'{w_even_1}', size=14, fill=YELLOW, weight=700, o=0)

    # Bottom value number line
    line_y = 216.0
    sc.line('v-axis', 44, line_y, 356, line_y, stroke=DIM, width=1.8, o=0)
    sc.line('v-hull', X(v0), line_y, X(v1), line_y, stroke=GREY, width=3.2, o=0)

    sc.circle('v0-dot', X(v0), line_y, 5.5, fill=BLUE, o=0)
    sc.circle('v1-dot', X(v1), line_y, 5.5, fill=BLUE, o=0)
    sc.text('v0-lbl', X(v0), 240, bi(f'value {v0}', f'值 {v0}'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('v1-lbl', X(v1), 240, bi(f'value {v1}', f'值 {v1}'), size=13, fill=BLUE, weight=700, o=0)

    # Ghost marker left at midpoint 6 after sliding to 8
    sc.circle('v-mid', X(out_even), line_y, 4.0, fill=DIM, o=0)
    sc.text('v-mid-lbl', X(out_even), 240, f'{out_even}', size=13, fill=GREY, o=0)

    # Blended output dot & label above the number line
    sc.circle('out-dot', X(out_even), line_y, 7.0, fill=YELLOW, o=0)
    sc.text('out-lbl', X(out_even), 197, bi(f'output {out_even}', f'输出 {out_even}'),
            size=14, fill=YELLOW, weight=700, o=0)

    # Step 1: Show two stored records (values 2 and 10, keys 0 and 1)
    sc.change(bi(f'Two stored records hold values {v0} and {v1}, tagged with keys {k0} and {k1}.',
                 f'两条记录分别存着值 {v0} 和 {v1}，配有键 {k0} 和 {k1}。'), {
        'v-axis': {'o': 1},
        'v-hull': {'o': 1},
        'v0-dot': {'o': 1, 'fill': YELLOW},
        'v1-dot': {'o': 1, 'fill': YELLOW},
        'v0-lbl': {'o': 1, 'fill': YELLOW},
        'v1-lbl': {'o': 1, 'fill': YELLOW},
        'k0-txt': {'o': 1, 'fill': YELLOW},
        'k1-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Query 0 matches both keys equally -> weights 1/2, 1/2 -> output 6
    sc.change(bi(f'With query {q_even}, both keys tie at weight {w_even_0}, placing the blended output halfway at {out_even}.',
                 f'查询为 {q_even} 时，两个键平分权重 {w_even_0}，混合输出落在正中间的 {out_even}。'), {
        'v0-dot': {'fill': BLUE},
        'v1-dot': {'fill': BLUE},
        'v0-lbl': {'fill': BLUE},
        'v1-lbl': {'fill': BLUE},
        'k0-txt': {'fill': GREY},
        'k1-txt': {'fill': GREY},
        'q-box': {'o': 1, 'stroke': YELLOW},
        'q-txt': {'o': 1, 'fill': YELLOW},
        'q-a0': {'o': 1},
        'q-a1': {'o': 1},
        'w-base': {'o': 1},
        'wb0': {'o': 1, 'y': base_y - h_even_0, 'height': h_even_0, 'fill': YELLOW},
        'wb1': {'o': 1, 'y': base_y - h_even_1, 'height': h_even_1, 'fill': YELLOW},
        'wt0': {'o': 1, 'fill': YELLOW},
        'wt1': {'o': 1, 'fill': YELLOW},
        'out-dot': {'o': 1, 'fill': YELLOW},
        'out-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Change query to log(3) ≈ 1.10 -> weights rebalance to 1/4 and 3/4
    sc.change(bi(f'Change the query to {q_skew:.2f}: the second key scores higher, shifting weights to {w_skew_0} and {w_skew_1}.',
                 f'把查询改为 {q_skew:.2f}：第二个键得分更高，权重变成 {w_skew_0} 和 {w_skew_1}。'), {
        'q-box': {'stroke': YELLOW},
        'q-txt': {'text': bi(f'query: {q_skew:.2f}', f'查询: {q_skew:.2f}'), 'fill': YELLOW},
        'q-a1': {'stroke': YELLOW},
        'k1-txt': {'fill': YELLOW},
        'wb0': {'y': base_y - h_skew_0, 'height': h_skew_0, 'fill': YELLOW},
        'wb1': {'y': base_y - h_skew_1, 'height': h_skew_1, 'fill': YELLOW},
        'wt0': {'y': base_y - h_skew_0 - 7, 'text': f'{w_skew_0}', 'fill': YELLOW},
        'wt1': {'y': base_y - h_skew_1 - 7, 'text': f'{w_skew_1}', 'fill': YELLOW},
        'out-dot': {'fill': TEAL},
        'out-lbl': {'fill': TEAL},
    })

    # Step 4: Output dot slides from 6 to 8 along the [2, 10] segment
    sc.change(bi(f'Those new weights pull the output from {out_even} to {out_skew}, while stored values {v0} and {v1} never change.',
                 f'新权重把输出从 {out_even} 拉向 {out_skew}，而存储值 {v0} 和 {v1} 始终未变。'), {
        'q-box': {'stroke': BLUE},
        'q-txt': {'fill': BLUE},
        'q-a1': {'stroke': GREY},
        'k1-txt': {'fill': GREY},
        'wb0': {'fill': PURPLE},
        'wb1': {'fill': PURPLE},
        'wt0': {'fill': PURPLE},
        'wt1': {'fill': PURPLE},
        'v-mid': {'o': 1},
        'v-mid-lbl': {'o': 1},
        'out-dot': {'cx': X(out_skew), 'fill': YELLOW},
        'out-lbl': {'x': X(out_skew), 'text': bi(f'output {out_skew}', f'输出 {out_skew}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Attention turns key scores into weights that sum to one, retrieving a weighted blend of values.',
                 '注意力把键的匹配分变成和为一的权重，取出存储值的加权混合。'), {
        'out-dot': {'fill': TEAL},
        'out-lbl': {'fill': TEAL},
        'v-hull': {'stroke': TEAL},
    })

    return sc


dims = {'query-weighted-blend': scene_query_weighted_blend().write(OUT, 'query-weighted-blend')}
print(json.dumps(dims))
