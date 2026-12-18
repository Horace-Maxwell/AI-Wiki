import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('collaborative-filtering')
info = ns['demo']()

r0 = info['ratings'][0]
raw = info['raw_similarities']
shrunk = info['shrunk_similarities']
sup = info['support']
pred = info['prediction']['value']
n_shared = sup[0]

OUT = R / 'public' / 'anim' / 'collaborative-filtering'
dims = {}


def scene_neighbor_prediction():
    sc = Scene(bi('Predicting an unseen rating from similar items',
                  '用相似物品预测未看过的评分'), h=282)

    # Top row: User 0's 5 items
    xs = [24, 96, 168, 240, 312]
    cw, ch, cy_box = 64, 38, 26
    for j, x in enumerate(xs):
        cx = x + cw / 2
        sc.text(f'ih-{j}', cx, 19, bi(f'item {j}', f'物品 {j}'), size=13, fill=GREY, o=0)
        is_target = (j == 2)
        sc.rect(f'ic-{j}', x, cy_box, cw, ch,
                fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        val = '?' if is_target else ('—' if r0[j] is None else f'{int(r0[j])}')
        col = WHITE if is_target else (GREY if r0[j] is None else BLUE)
        sc.text(f'iv-{j}', cx, cy_box + ch / 2 + 5, val, size=15, fill=col, weight=700, o=0)

    # Middle panel: similarity of item 2 with rated items 0, 1, 3
    x0, scale = 196, 88
    sc.text('zlbl', x0, 86, '0', size=13, fill=GREY, o=0)
    sc.line('zline', x0, 92, x0, 188, stroke=GREY, width=1.5, o=0)

    rows = [(0, 100), (1, 132), (3, 164)]
    for j, ry in rows:
        rating_j = int(r0[j])
        sc.text(f'rl-{j}', 16, ry + 15, bi(f'item {j} ({rating_j})', f'物品 {j} ({rating_j})'),
                size=13, fill=BLUE, anchor='start', weight=600, o=0)
        rv = raw[j]
        if rv >= 0:
            rw = rv * scale
            sw_px = shrunk[j] * scale
            sc.rect(f'rg-{j}', x0, ry, rw, 20, fill='none', stroke=DIM, sw=1.2, dash='3 3', rx=3, o=0)
            sc.rect(f'rb-{j}', x0, ry, rw, 20, fill=TEAL, rx=3, o=0)
            sc.text(f'rv-{j}', x0 + rw + 7, ry + 15, f'{rv:.2f}',
                    size=13, fill=TEAL, anchor='start', weight=700, o=0)
        else:
            rw = abs(rv) * scale
            sc.rect(f'rb-{j}', x0 - rw, ry, rw, 20, fill=RED, rx=3, o=0)
            sc.text(f'rv-{j}', x0 + 8, ry + 15,
                    bi(f'{rv:.2f} ✗ drop', f'{rv:.2f} ✗ 剔除'),
                    size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom scale: 1 to 5 weighted blend
    lx0, lx1, ly = 56, 344, 242
    def rx_pos(v):
        return lx0 + (v - 1.0) / 4.0 * (lx1 - lx0)

    sc.line('sline', lx0, ly, lx1, ly, stroke=GREY, width=2, o=0)
    for mark in (1, 4, 5):
        mx = rx_pos(mark)
        sc.text(f'st-{mark}', mx, ly + 23, f'{mark}', size=13, fill=GREY, o=0)
    sc.circle('nd-4', rx_pos(4), ly, 5.5, fill=BLUE, o=0)
    sc.circle('nd-5', rx_pos(5), ly, 5.5, fill=BLUE, o=0)
    px = rx_pos(pred)
    sc.circle('pdot', px, ly, 7, fill=TEAL, o=0)
    sc.text('plbl', px, ly - 16, bi(f'predicted {pred:.2f}', f'预测 {pred:.2f}'),
            size=14, fill=TEAL, weight=700, o=0)

    # Step 1: User 0's row, blank cell highlighted
    s1 = {}
    for j in range(5):
        s1[f'ih-{j}'] = {'o': 1}
        s1[f'ic-{j}'] = {'o': 1}
        s1[f'iv-{j}'] = {'o': 1}
    s1['ic-2'] = {'o': 1, 'stroke': YELLOW}
    s1['iv-2'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up example, a reader rated three items ({int(r0[0])}, {int(r0[1])}, and {int(r0[3])}) and left item 2 blank.',
                 f'在这个虚构例子里，一位读者评了三件物品（{int(r0[0])}、{int(r0[1])}、{int(r0[3])}），物品 2 留空。'), s1)

    # Step 2: Raw similarities on shared raters
    sc.change(bi(f'Across shared raters, two rated items match positively ({raw[0]:.2f} and {raw[1]:.2f}), while the opposite one ({raw[3]:.2f}) is dropped.',
                 f'在共同评分者中，两件已评物品呈正相似（{raw[0]:.2f} 与 {raw[1]:.2f}），反向的一件（{raw[3]:.2f}）被剔除。'), {
        'ic-2': {'stroke': DIM}, 'iv-2': {'fill': WHITE},
        'zlbl': {'o': 1}, 'zline': {'o': 1},
        'rl-0': {'o': 1}, 'rb-0': {'o': 1, 'fill': YELLOW}, 'rv-0': {'o': 1, 'fill': YELLOW},
        'rl-1': {'o': 1}, 'rb-1': {'o': 1, 'fill': YELLOW}, 'rv-1': {'o': 1, 'fill': YELLOW},
        'rl-3': {'o': 0.55}, 'rb-3': {'o': 0.55}, 'rv-3': {'o': 1},
    })

    # Step 3: Shrink positive similarities by support 4/(4+2)
    sw0, sw1 = shrunk[0] * scale, shrunk[1] * scale
    sc.change(bi(f'Because only {n_shared} people rated each pair, we shrink those match scores into cautious weights: {shrunk[0]:.2f} and {shrunk[1]:.2f}.',
                 f'因为每对只有 {n_shared} 人共同评分，我们把相似度收缩成更稳妥的权重：{shrunk[0]:.2f} 和 {shrunk[1]:.2f}。'), {
        'rg-0': {'o': 1}, 'rg-1': {'o': 1},
        'rb-0': {'width': sw0, 'fill': YELLOW},
        'rv-0': {'text': f'{raw[0]:.2f} → {shrunk[0]:.2f} ✓', 'fill': YELLOW},
        'rb-1': {'width': sw1, 'fill': YELLOW},
        'rv-1': {'text': f'{raw[1]:.2f} → {shrunk[1]:.2f} ✓', 'fill': YELLOW},
        'rv-3': {'o': 0.55},
    })

    # Step 4: Weighted blend of 5 and 4 gives 4.60
    sc.change(bi(f'Blending the reader\'s ratings {int(r0[0])} and {int(r0[1])} by those weights predicts {pred:.2f}, closer to the stronger match.',
                 f'按上述权重混合该读者的评分 {int(r0[0])} 和 {int(r0[1])}，预测分为 {pred:.2f}，更偏向更相似的那件。'), {
        'rb-0': {'fill': TEAL}, 'rv-0': {'fill': TEAL},
        'rb-1': {'fill': TEAL}, 'rv-1': {'fill': TEAL},
        'sline': {'o': 1}, 'st-1': {'o': 1}, 'st-4': {'o': 1}, 'st-5': {'o': 1},
        'nd-4': {'o': 1}, 'nd-5': {'o': 1},
        'pdot': {'o': 1, 'fill': YELLOW}, 'plbl': {'o': 1, 'fill': YELLOW},
        'ic-2': {'stroke': YELLOW}, 'iv-2': {'text': f'{pred:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, the {pred:.2f} prediction stays between neighbors {int(r0[1])} and {int(r0[0])}, without treating blanks as zero.',
                 f'在这个小例子里，预测分 {pred:.2f} 落在邻居评分 {int(r0[1])} 与 {int(r0[0])} 之间，且不会把空白当成零分。'), {
        'pdot': {'fill': TEAL}, 'plbl': {'fill': TEAL},
        'ic-2': {'stroke': TEAL}, 'iv-2': {'fill': TEAL},
    })

    return sc


dims['neighbor-prediction'] = scene_neighbor_prediction().write(OUT, 'neighbor-prediction')
print(json.dumps(dims))
