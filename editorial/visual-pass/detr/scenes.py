import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('detr')
minimum_assignment = ns['minimum_assignment']
result = ns['result']
assignment = ns['assignment'].tolist()
loss_before = round(float(ns['value']), 2)
loss_after = round(float(ns['updated']), 2)

# Verify greedy vs global Hungarian assignment on the article's [[1, 2], [2, 100]] matrix
trap = np.array([[1.0, 2.0], [2.0, 100.0]])
opt_idx, _, _ = minimum_assignment(trap)
greedy_sum = int(trap[0, 0] + trap[1, 1])
opt_sum = int(trap[0, opt_idx[0]] + trap[1, opt_idx[1]])
assert greedy_sum == 101 and opt_sum == 4 and opt_idx.tolist() == [1, 0]

# Verify 2 targets matched to queries [1, 2] out of 4 queries, and padded token 3 has 0 attention
cross_row = np.round(result['cross_attention'][0, 0], 2).tolist()
assert assignment == [1, 2] and cross_row[3] == 0.0
n_queries = len(result['logits'])
n_targets = len(assignment)
eos_w = 0.1

OUT = R / 'public' / 'anim' / 'detr'
dims = {}


def scene_set_queries_and_bipartite_match():
    sc = Scene(bi('One-to-one matching for parallel object slots',
                  '并行查询槽与全局一对一集合配对'), h=246)

    # Left: 2x2 encoded image tokens (3 valid tokens + 1 masked padded corner with weight 0)
    ix0, iy0, ts, gap = 18, 62, 34, 4
    for idx in range(4):
        r, c = divmod(idx, 2)
        is_pad = (idx == 3)
        sc.rect(f'im-{idx}', ix0 + c * (ts + gap), iy0 + r * (ts + gap), ts, ts,
                fill='#111724' if is_pad else '#182b49',
                stroke=DIM if is_pad else BLUE, sw=1.3,
                dash='3 3' if is_pad else '', rx=4, o=0)
    sc.text('im-lbl', 54, 42, bi('image + mask', '图像特征'), size=13, color=WHITE, weight=700, o=0)

    # Cross-attention arrows into 4 parallel object query slots (Q0, Q1, Q2, Q3)
    sc.arrow('a-mem', 96, 98, 128, 98, stroke=GREY, width=1.8, o=0)

    qy = [30, 74, 118, 162]
    for q in range(4):
        sc.rect(f'q-box-{q}', 132, qy[q], 78, 34, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
        sc.text(f'q-txt-{q}', 171, qy[q] + 17 + 5, bi(f'slot {q + 1}', f'查询槽 {q + 1}'),
                size=13, color=WHITE, weight=600, o=0)

    # Right: 2 true target objects + unmatched "no object" label
    ty = [58, 134]
    for t in range(2):
        sc.rect(f't-box-{t}', 288, ty[t], 94, 38, fill='#142c2e', stroke=TEAL, sw=1.6, rx=6, o=0)
        sc.text(f't-txt-{t}', 335, ty[t] + 19 + 5, bi(f'person {t + 1}', f'真实目标 {t + 1}'),
                size=13, color=TEAL, weight=700, o=0)

    # Greedy trap dashed edges vs Optimal one-to-one Hungarian edges (Q1->T0, Q2->T1)
    sc.line('bad-e1', 212, qy[0] + 17, 286, ty[0] + 19, stroke=RED, width=1.6, dash='4 3', o=0)
    sc.line('bad-e2', 212, qy[3] + 17, 286, ty[1] + 19, stroke=RED, width=1.6, dash='4 3', o=0)

    sc.arrow('opt-e0', 212, qy[1] + 17, 286, ty[0] + 19, stroke=TEAL, width=2.2, o=0)
    sc.arrow('opt-e1', 212, qy[2] + 17, 286, ty[1] + 19, stroke=TEAL, width=2.2, o=0)

    # Bottom banner
    sc.rect('ban', 16, 206, 368, 30, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ban-t', 200, 206 + 15 + 5,
            bi(f'{n_queries} parallel slots read valid image tokens (pad weight = 0)',
               f'{n_queries} 个查询槽并行读取有效图像特征（填充格权重为 0）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 4 learned object query slots read the encoded image in parallel (padded corner gets 0 weight)
    s1 = {'im-lbl': {'o': 1}, 'a-mem': {'o': 1, 'stroke': YELLOW},
          'ban': {'o': 1, 'stroke': YELLOW}, 'ban-t': {'o': 1, 'fill': YELLOW}}
    for idx in range(4):
        s1[f'im-{idx}'] = {'o': 1}
        s1[f'q-box-{idx}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'q-txt-{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'{n_queries} learned query slots read the image in parallel while ignoring padded pixels (weight 0).',
                 f'{n_queries} 个可学习查询槽并行读取图像特征，自动屏蔽填充像素（注意力权重为 0）。'), s1)

    # Step 2: Why global matching instead of greedy? Greedy [[1,2],[2,100]] pays 101 instead of 4!
    s2 = {'a-mem': {'stroke': GREY},
          't-box-0': {'o': 1}, 't-txt-0': {'o': 1},
          't-box-1': {'o': 1}, 't-txt-1': {'o': 1},
          'bad-e1': {'o': 1, 'stroke': YELLOW}, 'bad-e2': {'o': 1, 'stroke': YELLOW},
          'ban-t': {'fill': YELLOW,
                    'text': bi(f'greedy picks 1 first and pays {greedy_sum}; global best pays {opt_sum}',
                               f'贪心先抢最小边会付出总代价 {greedy_sum}；全局最优配对仅需 {opt_sum}')}}
    for q in range(4):
        s2[f'q-box-{q}'] = {'stroke': PURPLE}
        s2[f'q-txt-{q}'] = {'fill': WHITE}
    sc.change(bi(f'Picking the cheapest pair first can trap the other target (paying {greedy_sum} instead of {opt_sum}).',
                 f'若贪心先挑局部最便宜的一对，可能害另一目标付出高昂代价（总和 {greedy_sum} 而非 {opt_sum}）。'), s2)

    # Step 3: Global Hungarian matcher pairs slot 2 -> person 1 and slot 3 -> person 2 uniquely!
    sc.change(bi(f'Global matching pairs each of the {n_targets} targets with 1 distinct slot, preventing duplicate credit.',
                 f'全局匹配为 {n_targets} 个真实目标各分配 1 个互不相同的查询槽，从源头避免重复抢同一目标。'), {
        'bad-e1': {'o': 0}, 'bad-e2': {'o': 0},
        'q-box-1': {'stroke': YELLOW, 'fill': '#2b2818'}, 'q-txt-1': {'fill': YELLOW},
        'q-box-2': {'stroke': YELLOW, 'fill': '#2b2818'}, 'q-txt-2': {'fill': YELLOW},
        'opt-e0': {'o': 1, 'stroke': YELLOW}, 'opt-e1': {'o': 1, 'stroke': YELLOW},
        'ban-t': {'fill': YELLOW,
                  'text': bi('one-to-one pairing: slots 2 & 3 claim the 2 targets',
                             '全局一对一配对：槽 2 与槽 3 分别唯一认领两个目标')},
    })

    # Step 4: Unused slots 1 and 4 train on "no object" (weight 0.1)
    sc.change(bi(f'Unmatched slots 1 and 4 are trained to say no object (weighted by {eos_w}), avoiding extra NMS.',
                 f'未配对的槽 1 与槽 4 接受“无目标”监督（权重 {eos_w}），无需锚框和常规后处理抑制。'), {
        'q-box-1': {'stroke': TEAL, 'fill': '#142c2e'}, 'q-txt-1': {'fill': TEAL},
        'q-box-2': {'stroke': TEAL, 'fill': '#142c2e'}, 'q-txt-2': {'fill': TEAL},
        'opt-e0': {'stroke': TEAL}, 'opt-e1': {'stroke': TEAL},
        'q-box-0': {'stroke': YELLOW},
        'q-txt-0': {'fill': YELLOW, 'text': bi('∅ no object', '∅ 无目标')},
        'q-box-3': {'stroke': YELLOW},
        'q-txt-3': {'fill': YELLOW, 'text': bi('∅ no object', '∅ 无目标')},
        'ban-t': {'fill': YELLOW,
                  'text': bi(f'unused slots → no object (weight {eos_w})',
                             f'剩余空闲槽位 → 监督预测为“无目标”（权重 {eos_w}）')},
    })

    # Step 5: Takeaway
    sc.change(bi('DETR predicts a set in parallel and pairs targets one-to-one by minimum total cost.',
                 'DETR 并行输出一组预测槽，靠最小化全局总代价实现一对一配对与端到端集合监督。'), {
        'q-box-0': {'stroke': GREY}, 'q-txt-0': {'fill': GREY},
        'q-box-3': {'stroke': GREY}, 'q-txt-3': {'fill': GREY},
        'ban': {'stroke': TEAL, 'fill': '#142c2e'},
        'ban-t': {'fill': TEAL,
                  'text': bi('✓ parallel set queries + global one-to-one assignment',
                             '✓ 并行集合查询 + 全局一对一最优分配')},
    })

    return sc


dims['set-queries-and-bipartite-match'] = scene_set_queries_and_bipartite_match().write(OUT, 'set-queries-and-bipartite-match')
print(json.dumps(dims))
