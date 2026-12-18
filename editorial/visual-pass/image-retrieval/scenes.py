import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('image-retrieval')
res = ns['demo']()

p1_hit = res['coarse_probe1'][0][0]   # 0 (gallery value 0.0)
p2_hit = res['coarse_probe2'][0][0]   # 1 (gallery value 1.01)
gal = [0.0, 1.01]
q_val = 0.99

OUT = R / 'public' / 'anim' / 'image-retrieval'
dims = {}


def scene_coarse_boundary_miss():
    sc = Scene(bi('How a bucket edge hides the nearest match',
                  '粗索引分桶边界如何漏掉最近邻'), h=308)

    # 1D number line from -0.1 to 2.2
    x0, x1, y_ax = 34, 366, 150
    def X(v):
        return x0 + (v - (-0.1)) / 2.3 * (x1 - x0)

    # Two bucket regions: left [-0.1, 1.0], right [1.0, 2.2]
    sc.rect('bk-0', x0, 82, X(1.0) - x0, 68, fill=BLUE, fill_opacity=0.14, stroke=BLUE, sw=1.4, rx=6, o=0)
    sc.rect('bk-1', X(1.0), 82, x1 - X(1.0), 68, fill=PURPLE, fill_opacity=0.14, stroke=PURPLE, sw=1.4, rx=6, o=0)
    sc.line('split', X(1.0), 74, X(1.0), 160, color=RED, sw=2, dash='4 3', o=0)
    sc.text('sp-lbl', X(1.0), 66, bi('boundary 1.0', '边界 1.0'), size=13, color=RED, weight=700, o=0)

    # Number line & center ticks
    sc.line('axis', x0, y_ax, x1, y_ax, color=GREY, sw=1.8, o=0)
    sc.text('c0-lbl', X(0.0), y_ax + 22, bi('Center 0', '中心 0'), size=13, color=BLUE, anchor='start', o=0)
    sc.text('c2-lbl', X(2.0), y_ax + 22, bi('Center 2', '中心 2'), size=13, color=PURPLE, anchor='end', o=0)

    # Gallery points (0.0 and 1.01) and Query (0.99)
    sc.circle('g0', X(gal[0]), 124, 6, fill=BLUE, o=0)
    sc.text('g0-t', X(gal[0]) + 10, 112, '0', size=13, color=BLUE, anchor='start', weight=700, o=0)

    sc.circle('g1', X(gal[1]), 124, 6, fill=TEAL, o=0)
    sc.text('g1-t', X(gal[1]) + 12, 112, '1.01', size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.circle('qpt', X(q_val), 138, 6, fill=YELLOW, o=0)
    sc.text('q-t', X(q_val) - 10, 128, 'q=0.99', size=13, color=YELLOW, anchor='end', weight=700, o=0)

    # Top status badge
    sc.text('stat', 200, 30, bi('2 coarse buckets: centers 0 and 2', '两个粗索引桶：中心 0 与中心 2'),
            size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Reranking cannot recover a neighbor the index skipped',
               '候选筛选漏掉的近邻，后续精排也无法找回'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show two coarse buckets and gallery items 0 and 1.01
    sc.change(bi('In this one-dimensional example, centers 0 and 2 split the line at their midpoint, so gallery items 0 and 1.01 land in different buckets.',
                 '在这个一维例子里，粗中心 0 与 2 从中点切开直线，图库点 0 和 1.01 因此落进不同的桶。'), {
        'stat': {'o': 1}, 'axis': {'o': 1}, 'bk-0': {'o': 1}, 'bk-1': {'o': 1},
        'split': {'o': 1, 'stroke': YELLOW}, 'sp-lbl': {'o': 1, 'fill': YELLOW},
        'c0-lbl': {'o': 1}, 'c2-lbl': {'o': 1},
        'g0': {'o': 1}, 'g0-t': {'o': 1}, 'g1': {'o': 1}, 'g1-t': {'o': 1},
    })

    # Step 2: Query 0.99 lands just left of boundary 1.0
    sc.change(bi(f'Query {q_val} lands just left of the boundary, so its nearest coarse center is 0—even though {gal[1]} is much closer.',
                 f'查询 {q_val} 刚好落在边界左侧，所以离它最近的粗中心是 0——尽管真正最近的图库点是 {gal[1]}。'), {
        'split': {'stroke': RED}, 'sp-lbl': {'fill': RED},
        'qpt': {'o': 1, 'fill': YELLOW}, 'q-t': {'o': 1, 'fill': YELLOW},
        'stat': {'text': bi('Query 0.99 sits just left of 1.0', '查询 0.99 刚好落在边界左侧'), 'fill': YELLOW},
    })

    # Step 3: 1 probe opens only bucket 0 -> returns 0 (misses 1.01!)
    sc.change(bi(f'Probing only 1 list opens bucket 0 and returns item {gal[p1_hit]:.0f}, missing true neighbor {gal[1]} completely.',
                 f'只探查 1 个列表时，系统只打开中心 0 的桶并返回 {gal[p1_hit]:.0f}，完全漏掉了真正近邻 {gal[1]}。'), {
        'bk-0': {'stroke': YELLOW, 'fill_opacity': 0.28},
        'bk-1': {'stroke': DIM, 'fill_opacity': 0.06},
        'g0': {'fill': YELLOW}, 'g0-t': {'fill': YELLOW},
        'g1': {'fill': GREY}, 'g1-t': {'fill': GREY},
        'stat': {'text': bi('1 probe: returns 0 (misses 1.01)', '探查 1 个桶：返回 0（漏掉 1.01）'), 'fill': YELLOW},
    })

    # Step 4: 2 probes open both buckets -> recovers 1.01!
    sc.change(bi(f'Probing 2 lists inspects both buckets and recovers the true nearest match {gal[p2_hit]}.',
                 f'改探 2 个列表后，系统同时检查两个桶，成功找回真正最近的匹配点 {gal[p2_hit]}。'), {
        'bk-0': {'stroke': BLUE, 'fill_opacity': 0.14},
        'bk-1': {'stroke': YELLOW, 'fill_opacity': 0.28},
        'g0': {'fill': BLUE}, 'g0-t': {'fill': BLUE},
        'g1': {'fill': YELLOW}, 'g1-t': {'fill': YELLOW},
        'stat': {'text': bi('2 probes: recovers 1.01', '探查 2 个桶：找回 1.01'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small boundary case, raising probe count fixes candidate omission, which exact reranking of the wrong candidates cannot repair.',
                 '在这个边界例子里，增加探查桶数才能修复候选遗漏，单靠在错误候选里精排补不回漏掉的近邻。'), {
        'bk-1': {'stroke': TEAL, 'fill_opacity': 0.18},
        'g1': {'fill': TEAL}, 'g1-t': {'fill': TEAL}, 'stat': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'coarse-index-boundary-miss'
dims[name] = scene_coarse_boundary_miss().write(OUT, name)
print(json.dumps(dims))
