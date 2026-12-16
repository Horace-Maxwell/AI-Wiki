import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('embedding-evaluation')
DOCS = ns['DOCS']
QUERIES = ns['QUERIES']
DOMAINS = ns['DOMAINS']
evaluate = ns['evaluate']

rows_dot, micro_dot, macro_dot = evaluate(False)
rows_cos, micro_cos, macro_cos = evaluate(True)

ndcg_dot_q = float(micro_dot[2])
ndcg_cos_q = float(micro_cos[2])
ndcg_cos_d = float(macro_cos[2])
score_a_cos = float(rows_cos[0, 2])
score_b_cos = float(rows_cos[3, 2])

d4_raw = DOCS[4]
d4_unit = d4_raw / np.linalg.norm(d4_raw)
n_a = sum(1 for d in DOMAINS if d == 'A')
n_b = sum(1 for d in DOMAINS if d == 'B')
n_q = len(QUERIES)
n_dom = len(set(DOMAINS))

OUT = R / 'public' / 'anim' / 'embedding-evaluation'


def scene_norms_and_domains():
    sc = Scene(bi('How vector length and averages hide errors',
                  '向量长度与平均方式如何掩盖错误'), h=256)

    cx, cy, u = 90, 134, 30
    bx, bmax, bh = 204, 168.0, 20
    y_b1, y_b2, y_b3 = 66, 118, 170

    def px(v):
        return cx + u * float(v[0])

    def py(v):
        return cy - u * float(v[1])

    # All rects first
    for k, yb in enumerate((y_b1, y_b2, y_b3)):
        sc.rect(f'bg-{k}', bx, yb, bmax, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-0', bx, y_b1, bmax * ndcg_dot_q, bh, fill=RED, rx=4, o=0)
    sc.rect('bar-1', bx, y_b2, bmax * ndcg_cos_q, bh, fill=BLUE, rx=4, o=0)
    sc.rect('bar-2', bx, y_b3, bmax * ndcg_cos_d, bh, fill=PURPLE, rx=4, o=0)

    # Equal-scale 2D space with unit circle (radius u = 30) and outlier d4 at (2, 2)
    sc.circle('ring', cx, cy, u, fill='none', stroke=DIM, sw=1.5, dash='3 2', o=0)
    sc.line('ax-h', cx - 42, cy, cx + 68, cy, stroke=DIM, width=1.1, o=0)
    sc.line('ax-v', cx, cy - 68, cx, cy + 38, stroke=DIM, width=1.1, o=0)

    # 3 Domain-A query vectors on unit circle: (1,0), (0.9,0.1), (0,1)
    for i in range(3):
        qu = QUERIES[i] / np.linalg.norm(QUERIES[i])
        sc.circle(f'qa-{i}', px(qu), py(qu), 4.0, fill=TEAL, o=0)

    # Lone Domain-B query at (-1, 0)
    sc.circle('qb', px(QUERIES[3]), py(QUERIES[3]), 4.8, fill=BG, stroke=RED, sw=2.2, o=0)
    sc.line('miss-ln', px(QUERIES[3]), py(QUERIES[3]), px(d4_unit), py(d4_unit),
            stroke=RED, width=1.5, dash='3 3', o=0)

    # Long outlier document d4 = (2, 2) shrinking onto unit circle
    sc.arrow('d4-vec', cx, cy, px(d4_raw), py(d4_raw), stroke=RED, width=2.2, o=0)
    sc.circle('d4-pt', px(d4_raw), py(d4_raw), 4.5, fill=RED, o=0)

    # 6 short labels total, strictly clear of left plot [66..172] and bar rects
    sc.text('l-hdr', 100, 32, bi('Vectors & unit circle', '向量与单位圆'), size=14, fill=GREY, weight=600, o=0)
    sc.text('r-hdr', 288, 32, bi('Ranking score (nDCG@2)', '排序得分 (nDCG@2)'), size=14, fill=GREY, weight=600, o=0)
    sc.text('lbl-0', 288, y_b1 - 7,
            bi(f'dot product: {ndcg_dot_q:.3f} ✗', f'点积平均：{ndcg_dot_q:.3f} ✗'),
            size=13, fill=RED, weight=600, o=0)
    sc.text('lbl-1', 288, y_b2 - 7,
            bi(f'cosine ({n_q} queries): {ndcg_cos_q:.2f}', f'余弦（按 {n_q} 查询）：{ndcg_cos_q:.2f}'),
            size=13, fill=BLUE, weight=600, o=0)
    sc.text('lbl-2', 288, y_b3 - 7,
            bi(f'cosine ({n_dom} domains): {ndcg_cos_d:.2f} ✓', f'余弦（按 {n_dom} 领域）：{ndcg_cos_d:.2f} ✓'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('bot', 200, 236,
            bi(f'domain A ({n_a} queries): {score_a_cos:.0f} ✓ · domain B ({n_b} query): {score_b_cos:.0f} ✗',
               f'领域 A（{n_a} 查询）得 {score_a_cos:.0f} ✓ · 领域 B（{n_b} 查询）得 {score_b_cos:.0f} ✗'),
            size=13, fill=GREY, weight=600, o=0)

    # Step 1: Long document (2, 2) hijacks dot-product ranking -> 0.304
    sc.change(bi(f'One long vector at ({int(d4_raw[0])}, {int(d4_raw[1])}) hijacks dot-product ranking across domain A, dragging average score to {ndcg_dot_q:.3f}.',
                 f'位于 ({int(d4_raw[0])}, {int(d4_raw[1])}) 的长向量抢走点积榜首，把平均排序得分拉低到 {ndcg_dot_q:.3f}。'), {
        'ring': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'l-hdr': {'o': 1}, 'r-hdr': {'o': 1},
        'qa-0': {'o': 1}, 'qa-1': {'o': 1}, 'qa-2': {'o': 1},
        'd4-vec': {'o': 1, 'stroke': YELLOW},
        'd4-pt': {'o': 1, 'fill': YELLOW},
        'bg-0': {'o': 1}, 'bar-0': {'o': 1, 'fill': YELLOW},
        'lbl-0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Cosine shrinks (2, 2) onto unit circle -> all 3 Domain-A queries hit 1.0
    sc.change(bi(f'Cosine scales every vector to length 1: the long outlier shrinks onto the circle, fixing all {n_a} domain-A queries.',
                 f'余弦把所有向量缩回长度 1：长向量回到单位圆上，领域 A 的 {n_a} 个查询全部排对。'), {
        'bar-0': {'fill': RED}, 'lbl-0': {'fill': RED},
        'd4-vec': {'x2': px(d4_unit), 'y2': py(d4_unit), 'stroke': YELLOW},
        'd4-pt': {'cx': px(d4_unit), 'cy': py(d4_unit), 'fill': YELLOW},
        'qa-0': {'fill': YELLOW}, 'qa-1': {'fill': YELLOW}, 'qa-2': {'fill': YELLOW},
    })

    # Step 3: Domain B's lone query at (-1, 0) still misses -> query-average 0.75
    sc.change(bi(f'Yet domain B has {n_b} query on the opposite side that still scores {score_b_cos:.0f}; averaging all {n_q} queries reports {ndcg_cos_q:.2f}.',
                 f'但领域 B 在反方向的 {n_b} 个查询仍得 {score_b_cos:.0f} 分；直接按 {n_q} 个查询取平均会报出 {ndcg_cos_q:.2f}。'), {
        'd4-vec': {'stroke': TEAL}, 'd4-pt': {'fill': TEAL},
        'qa-0': {'fill': TEAL}, 'qa-1': {'fill': TEAL}, 'qa-2': {'fill': TEAL},
        'qb': {'o': 1, 'stroke': YELLOW},
        'miss-ln': {'o': 1, 'stroke': YELLOW},
        'bg-1': {'o': 1}, 'bar-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1, 'fill': YELLOW},
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Equal-domain average (2 domains: 1.0 and 0.0) drops to 0.50, exposing the failed domain
    sc.change(bi(f'Weighting the {n_dom} domains equally averages {score_a_cos:.0f} and {score_b_cos:.0f} to {ndcg_cos_d:.2f}, exposing the failed domain.',
                 f'若按 {n_dom} 个领域等权平均，把 {score_a_cos:.0f} 与 {score_b_cos:.0f} 平均后降为 {ndcg_cos_d:.2f}，暴露失败领域。'), {
        'qb': {'stroke': RED}, 'miss-ln': {'stroke': RED},
        'bar-1': {'fill': BLUE}, 'lbl-1': {'fill': BLUE},
        'bot': {'fill': GREY},
        'bg-2': {'o': 1}, 'bar-2': {'o': 1, 'fill': YELLOW},
        'lbl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Evaluating embeddings means checking vector length effects and reporting each domain so big groups never hide failures.',
                 '评测嵌入既要检查向量长度对排序的影响，也要分领域报告，避免大领域掩盖局部失败。'), {
        'bar-2': {'fill': PURPLE},
        'lbl-2': {'fill': PURPLE},
    })

    return sc


dims = {'norms-and-domain-averaging': scene_norms_and_domains().write(OUT, 'norms-and-domain-averaging')}
print(json.dumps(dims))
