import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ann-search')
d = ns['demo']()
by_p = {r['probes']: r for r in d['rows']}
r1, r2, r4, r8 = by_p[1], by_p[2], by_p[4], by_p[8]
N_TOTAL = d['exact_vector_distances']

OUT = R / 'public' / 'anim' / 'ann-search'


def scene_probing_more_cells():
    sc = Scene(bi('Opening more cells: recall vs work',
                  '多探查分区：召回率与计算量的取舍'), h=298)

    # Top row: 8 coarse cells (sorted by distance to query)
    sc.text('c-hdr', 18, 22, bi('8 coarse cells (nearest first)', '8 个粗分区（按距查询由近到远）'),
            size=13, fill=GREY, anchor='start', o=0)
    CW, GAP, X0 = 40, 5, 22
    for i in range(8):
        x = X0 + i * (CW + GAP)
        sc.rect(f'c-{i}', x, 34, CW, 34, fill='#172136', stroke=DIM, sw=1.4, rx=5, o=0)
        sc.text(f'ct-{i}', x + CW / 2, 56, str(i + 1), size=13, fill=GREY, weight=700, o=0)

    # Probe status readout
    sc.text('p-stat', 200, 92,
            bi('Probing 1 of 8 cells (+8 center checks)', '探查 1 / 8 个分区（另比 8 个中心）'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Two live bars: Vectors scored (out of 160) & Top-5 recall (0..1)
    BX, BW = 128, 190
    sc.text('l-w', 18, 136, bi('Vectors scored', '评分向量数'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.rect('t-w', BX, 120, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-w', BX, 120, BW * (r1['mean_vector_distances'] / N_TOTAL), 24, fill=BLUE, rx=4, o=0)
    sc.text('v-w', BX + BW + 10, 137, f"{r1['mean_vector_distances']:.1f}", size=13, fill=BLUE, anchor='start', weight=700, o=0)

    sc.text('l-r', 18, 180, bi('Top-5 recall', '前 5 召回率'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('t-r', BX, 164, BW, 24, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-r', BX, 164, BW * r1['recall_at5'], 24, fill=TEAL, rx=4, o=0)
    sc.text('v-r', BX + BW + 10, 181, f"{r1['recall_at5']:.3f}", size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 240, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 263,
            bi('More cells probed → higher recall, more work',
               '探查分区越多，召回越高，但计算量也越大'),
            size=13, fill=YELLOW, weight=700, o=0)

    def cell_updates(n_open, highlight_from=0):
        u = {}
        for i in range(8):
            if i < n_open:
                hi = i >= highlight_from
                u[f'c-{i}'] = {'o': 1, 'fill': '#2b3b5c', 'stroke': YELLOW if hi else BLUE}
                u[f'ct-{i}'] = {'o': 1, 'fill': YELLOW if hi else WHITE}
            else:
                u[f'c-{i}'] = {'o': 1, 'fill': '#172136', 'stroke': DIM}
                u[f'ct-{i}'] = {'o': 1, 'fill': GREY}
        return u

    # Step 1: 1 probe
    s1 = cell_updates(1, 0)
    s1.update({
        'c-hdr': {'o': 1}, 'p-stat': {'o': 1, 'fill': YELLOW},
        'l-w': {'o': 1}, 't-w': {'o': 1}, 'b-w': {'o': 1, 'fill': YELLOW}, 'v-w': {'o': 1, 'fill': YELLOW},
        'l-r': {'o': 1}, 't-r': {'o': 1}, 'b-r': {'o': 1}, 'v-r': {'o': 1},
    })
    sc.change(
        bi(f"With synthetic data, opening 1 cell scores {r1['mean_vector_distances']:.1f} vectors on average and finds {r1['recall_at5']:.3f} of the true top 5.",
           f"在合成数据上只打开 1 个分区，平均比较 {r1['mean_vector_distances']:.1f} 个向量，找回真正前 5 名的 {r1['recall_at5']:.3f}。"),
        s1,
    )

    # Step 2: 2 probes
    s2 = cell_updates(2, 1)
    s2.update({
        'p-stat': {'text': bi('Probing 2 of 8 cells (+8 center checks)', '探查 2 / 8 个分区（另比 8 个中心）'), 'fill': PURPLE},
        'b-w': {'width': BW * (r2['mean_vector_distances'] / N_TOTAL), 'fill': BLUE},
        'v-w': {'text': f"{r2['mean_vector_distances']:.1f}", 'fill': BLUE},
        'b-r': {'width': BW * r2['recall_at5'], 'fill': YELLOW},
        'v-r': {'text': f"{r2['recall_at5']:.2f}", 'fill': YELLOW},
    })
    sc.change(
        bi(f"Open a 2nd nearest cell: scored vectors rise to {r2['mean_vector_distances']:.1f}, and recall climbs to {r2['recall_at5']:.2f}.",
           f"多开第 2 个最近分区：评分向量升到 {r2['mean_vector_distances']:.1f}，召回率提升到 {r2['recall_at5']:.2f}。"),
        s2,
    )

    # Step 3: 4 probes
    s3 = cell_updates(4, 2)
    s3.update({
        'p-stat': {'text': bi('Probing 4 of 8 cells (+8 center checks)', '探查 4 / 8 个分区（另比 8 个中心）'), 'fill': PURPLE},
        'b-w': {'width': BW * (r4['mean_vector_distances'] / N_TOTAL), 'fill': BLUE},
        'v-w': {'text': f"{r4['mean_vector_distances']:.1f}", 'fill': BLUE},
        'b-r': {'width': BW * r4['recall_at5'], 'fill': YELLOW},
        'v-r': {'text': f"{r4['recall_at5']:.2f}", 'fill': YELLOW},
    })
    sc.change(
        bi(f"Open 4 cells: scored vectors reach {r4['mean_vector_distances']:.1f}, and on these queries recall hits {r4['recall_at5']:.2f}.",
           f"探查 4 个分区：评分向量达 {r4['mean_vector_distances']:.1f}，在这批查询上召回率达到 {r4['recall_at5']:.2f}。"),
        s3,
    )

    # Step 4: All 8 probes (exact scan)
    s4 = cell_updates(8, 4)
    s4.update({
        'p-stat': {'text': bi('Probing all 8 cells (same as exact scan)', '探查全部 8 个分区（等价于精确扫描）'), 'fill': YELLOW},
        'b-w': {'width': BW * (r8['mean_vector_distances'] / N_TOTAL), 'fill': YELLOW},
        'v-w': {'text': f"{int(r8['mean_vector_distances'])}", 'fill': YELLOW},
        'b-r': {'width': BW * r8['recall_at5'], 'fill': TEAL},
        'v-r': {'text': f"{r8['recall_at5']:.2f}", 'fill': TEAL},
    })
    sc.change(
        bi(f"Opening all 8 cells scores all {N_TOTAL} vectors, matching an exact scan with {r8['recall_at5']:.2f} recall.",
           f"打开全部 8 个分区就会评分全部 {N_TOTAL} 个向量，与精确扫描一致，召回率为 {r8['recall_at5']:.2f}。"),
        s4,
    )

    # Step 5: Takeaway
    s5 = cell_updates(8, 8)
    s5.update({
        'p-stat': {'fill': PURPLE},
        'b-w': {'fill': BLUE}, 'v-w': {'fill': BLUE},
        'take-box': {'o': 1}, 'take-txt': {'o': 1},
    })
    sc.change(
        bi(f"In this small run, probing 1 to 8 cells trades {r1['mean_vector_distances']:.1f} to {N_TOTAL} vector checks for higher recall.",
           f"在这个小例子里，探查 1 到 8 个分区以 {r1['mean_vector_distances']:.1f} 到 {N_TOTAL} 次检查换取更高召回。"),
        s5,
    )

    return sc


dims = {'probing-more-cells': scene_probing_more_cells().write(OUT, 'probing-more-cells')}
print(json.dumps(dims))
