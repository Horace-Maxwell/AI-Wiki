import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dense-retrieval')
res = ns['demo']()
VECTORS = ns['VECTORS']
RELEVANT = ns['RELEVANT']
unit_vecs = ns['unit'](VECTORS)
q_unit = ns['unit'](np.array([[1., 1.]]))[0]
rot = np.array([[0., -1.], [1., 0.]])
q_rot = ns['unit']((rot @ np.array([1., 1.])).reshape(1, -1))[0]

exact_rel = float(res['exact_relevance_recall'])          # 0.75
p1, p2, p3 = res['probes']
p1_ann = float(p1['exact_overlap'])                       # 0.5
p1_rel = float(p1['relevance_recall'])                    # 0.5
p2_ann = float(p2['exact_overlap'])                       # 1.0
p2_rel = float(p2['relevance_recall'])                    # 0.75

OUT = R / 'public' / 'anim' / 'dense-retrieval'
dims = {}


def scene_unit_circle_search_vs_relevance():
    sc = Scene(bi('Search recall vs relevance on a unit circle',
                  '单位圆上的索引一致率与相关性召回'), h=306)

    ax = Axes(sc, 'ax', x=38, y=30, w=194, h=182,
              xlim=(-1.15, 1.15), ylim=(-0.15, 1.15),
              xticks=[-1, 0, 1], yticks=[0, 1],
              xlabel=bi('coord 1', '第一坐标'),
              ylabel=bi('coord 2', '第二坐标'),
              shown=False, equal=True)

    # Cell boundary x = y separating cell 0 (x > y) and cell 1 (y > x)
    sc.line('cell-b', ax.X(0.0), ax.Y(0.0), ax.X(0.95), ax.Y(0.95),
            color=GREY, sw=1.3, dash='3 3', o=0)

    # Query ray (original [1,1]/sqrt2, later rotated to [-1,1]/sqrt2)
    sc.arrow('q-ray', ax.X(0.0), ax.Y(0.0), ax.X(q_unit[0]), ax.Y(q_unit[1]),
             stroke=BLUE, width=2.2, o=0)

    # Active documents (all except empty index 6)
    active_ids = [i for i in range(len(VECTORS)) if i != 6]
    for i in active_ids:
        ux, uy = float(unit_vecs[i, 0]), float(unit_vecs[i, 1])
        is_rel = i in RELEVANT
        col = TEAL if is_rel else RED
        sc.circle(f'doc-{i}', ax.X(ux), ax.Y(uy), 4.2,
                  fill=col if is_rel else 'none', stroke=col, sw=1.8, o=0)

    # Highlight ring around car-repair doc 3 (irrelevant neighbor inside exact top-4)
    sc.circle('car-ring', ax.X(float(unit_vecs[3, 0])), ax.Y(float(unit_vecs[3, 1])), 7.5,
              fill='none', stroke=RED, sw=1.8, o=0)

    # Right summary card
    sc.rect('card', 246, 36, 140, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 58, bi('Top-4 recalls', '前 4 项两种召回'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 86, bi(f'exact rel: {exact_rel:.2f}', f'精确相关率: {exact_rel:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 316, 114, bi(f'1 cell: {p1_ann:.2f} / {p1_rel:.2f}', f'探1区: {p1_ann:.2f} / {p1_rel:.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 142, bi(f'2 cells: {p2_ann:.2f} / {p2_rel:.2f}', f'探2区: {p2_ann:.2f} / {p2_rel:.2f}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 170, bi('stale rot: wrong ✗', '陈旧索引: 错排 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Index recall, embedding quality, and versions differ',
               '索引一致率、表示相关性与版本一致性需分别检查'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Query ray and 8 unit vectors (4 solid teal relevant, 4 open red non-relevant)
    s1 = ax.show(1)
    s1.update({'q-ray': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    for i in active_ids:
        s1[f'doc-{i}'] = {'o': 1}
    sc.change(bi('In this made-up 2D index, 8 non-empty vectors sit on the unit circle: 4 relevant (solid teal) and 4 not (open red).',
                 '在这个二维虚构索引中，8 个非空向量落在单位圆上：4 个相关（青色实心），4 个无关（红色空心）。'), s1)

    # Step 2: Exact top-4 includes car-repair doc 3 and misses bike doc 7 -> rel recall 0.75
    sc.change(bi(f'Exact search checks all 8 vectors, yet irrelevant car note 3 outranks relevant note 7, capping relevance recall at {exact_rel:.2f}.',
                 f'精确搜索遍查 8 个向量，但无关汽车记录 3 排在相关记录 7 之前，相关性召回上限停在 {exact_rel:.2f}。'), {
        'q-ray': {'stroke': BLUE},
        'car-ring': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cell probing (1 cell = 0.50/0.50; 2 cells = 1.00 exact overlap, still 0.75 relevance)
    sc.change(bi(f'Probing one cell gives {p1_ann:.2f} recall; probing two cells recovers exact top four ({p2_ann:.2f}) while relevance stays {p2_rel:.2f}.',
                 f'只探一个分区时双召回均为 {p1_ann:.2f}；探两个分区即可找回精确前四（{p2_ann:.2f}），相关性仍为 {p2_rel:.2f}。'), {
        'car-ring': {'stroke': RED}, 'r1': {'fill': TEAL},
        'cell-b': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Rotate query 90 degrees left against unrotated stale index -> points to wrong left quadrant
    sc.change(bi('Rotating only the query encoder shifts the arrow left while old document vectors stay put, returning wrong neighbors.',
                 '只旋转新查询编码器会让查询箭头左移，陈旧文档向量却留在原地，导致检索出错误邻居。'), {
        'cell-b': {'stroke': GREY}, 'r2': {'fill': BLUE}, 'r3': {'fill': PURPLE},
        'q-ray': {'x2': ax.X(q_rot[0]), 'y2': ax.Y(q_rot[1]), 'stroke': YELLOW},
        'doc-8': {'stroke': YELLOW}, 'doc-2': {'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, more probes fix search misses, but not bad neighbors; version checks block stale document vectors.',
                 '在这个小例子里，多探分区能补上漏搜，却修不好坏邻居；版本校验则防止混用陈旧的文档向量。'), {
        'q-ray': {'stroke': RED}, 'doc-8': {'stroke': RED}, 'doc-2': {'stroke': RED},
        'r4': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['unit-circle-search-vs-relevance'] = scene_unit_circle_search_vs_relevance().write(OUT, 'unit-circle-search-vs-relevance')
print(json.dumps(dims))
