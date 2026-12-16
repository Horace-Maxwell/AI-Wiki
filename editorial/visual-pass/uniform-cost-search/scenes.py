import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('uniform-cost-search')
graph = ns['graph']
ucs = ns['ucs']

best_cost, best_path = ucs(graph, 'S', 'G')
c_sg = dict(graph['S'])['G']
c_sa = dict(graph['S'])['A']
c_ag = dict(graph['A'])['G']
c_as = dict(graph['A'])['S']
cand_back = c_sa + c_as
assert (c_sg, c_sa, c_ag, c_as) == (8, 1, 1, 0)
assert best_cost == 2 and best_path == ['S', 'A', 'G']

OUT = R / 'public' / 'anim' / 'uniform-cost-search'
dims = {}


def scene_priority_queue_goal_on_pop():
    sc = Scene(bi('Why seeing the goal first is not enough',
                  '为什么刚看到终点还不能马上收工'), h=272)

    # Weighted directed edges for {'S':[('G',8),('A',1)], 'A':[('G',1),('S',0)]}
    sc.arrow('e-SA', 102, 72, 162, 46, color=DIM, width=2.2, o=0)
    sc.path('e-AS', 'M 168 58 Q 140 76 110 82', stroke=DIM, width=1.8,
            marker_end=arrow_marker(DIM), o=0)
    sc.arrow('e-AG', 238, 46, 298, 72, color=DIM, width=2.2, o=0)
    sc.arrow('e-SG', 110, 94, 290, 94, color=DIM, width=2.2, o=0)

    sc.text('w-SA', 124, 48, f'{c_sa}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-AS', 146, 82, f'{c_as}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-AG', 276, 48, f'{c_ag}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-SG', 200, 114, f'{c_sg}', size=13, color=GREY, weight=700, o=0)

    # Vertex pills showing best known cost
    sc.rect('n-S', 32, 72, 78, 36, fill='#172136', stroke=BLUE, sw=2, rx=18, o=0)
    sc.rect('n-A', 161, 20, 78, 36, fill='#172136', stroke=DIM, sw=1.8, rx=18, o=0)
    sc.rect('n-G', 290, 72, 78, 36, fill='#172136', stroke=DIM, sw=1.8, rx=18, o=0)

    sc.text('t-S', 71, 95, bi('S: cost 0', 'S：代价 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-A', 200, 43, bi('A: —', 'A：—'), size=13, color=GREY, weight=700, o=0)
    sc.text('t-G', 329, 95, bi('G: —', 'G：—'), size=13, color=GREY, weight=700, o=0)

    # Cheapest-first waiting list bar
    sc.rect('pq-box', 18, 136, 364, 42, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('pq-lbl', 68, 162, bi('Waiting:', '待查队列：'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('h-A', 118, 144, 72, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('h-G2', 118, 144, 72, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('h-G8', 200, 144, 80, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)

    sc.text('ht-A', 154, 162, f'A: {c_sa}', size=13, color=WHITE, weight=700, o=0)
    sc.text('ht-G2', 154, 162, f'G: {best_cost}', size=13, color=WHITE, weight=700, o=0)
    sc.text('ht-G8', 240, 162, f'G: {c_sg}', size=13, color=WHITE, weight=700, o=0)

    # Status line
    sc.text('t-st', 200, 200,
            bi(f'From S: A (cost {c_sa}) waits ahead of G (cost {c_sg})',
               f'从 S 出发：代价 {c_sa} 的 A 排在代价 {c_sg} 的 G 前面'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 216, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240,
            bi('Check cheapest routes first; stop when G is cheapest',
               '每次先查最便宜的路；终点排到最便宜时才收工'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: From S, queue A: 1 and tentative G: 8 — do NOT return G yet
    sc.change(bi(f'From start S, the direct road to G costs {c_sg} while going to A costs {c_sa}. Do not stop at G yet—A is cheaper and goes first.',
                 f'从起点 S 直达 G 要花 {c_sg}，去 A 只需 {c_sa}。刚看到 G 还不能停——A 更便宜，排在前面先查。'), {
        'e-SA': {'o': 1, 'stroke': YELLOW}, 'e-SG': {'o': 1, 'stroke': YELLOW},
        'e-AS': {'o': 0.45}, 'e-AG': {'o': 0.45},
        'w-SA': {'o': 1}, 'w-AS': {'o': 0.55}, 'w-AG': {'o': 0.55}, 'w-SG': {'o': 1},
        'n-S': {'o': 1}, 't-S': {'o': 1},
        'n-A': {'o': 1, 'stroke': YELLOW},
        't-A': {'o': 1, 'text': bi(f'A: cost {c_sa}', f'A：代价 {c_sa}'), 'fill': YELLOW},
        'n-G': {'o': 1, 'stroke': YELLOW},
        't-G': {'o': 1, 'text': bi(f'G: cost {c_sg}', f'G：代价 {c_sg}'), 'fill': YELLOW},
        'pq-box': {'o': 1}, 'pq-lbl': {'o': 1},
        'h-A': {'o': 1, 'stroke': YELLOW}, 'ht-A': {'o': 1, 'fill': YELLOW},
        'h-G8': {'o': 1}, 'ht-G8': {'o': 1},
        't-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Take cheapest A: 1; 0-cost road A -> S gives 1 + 0 = 1 (not < 0), skipped
    sc.change(bi(f'Take the cheapest waiting route, A (cost {c_sa}). Its 0-cost road back to S totals {cand_back}, which is no cheaper than 0 at S, so skip it.',
                 f'先取出最便宜的 A（代价 {c_sa}）。它指回 S 的 0 代价路合计为 {cand_back}，不比起点原有的 0 更省，直接跳过。'), {
        'e-SA': {'stroke': BLUE}, 'e-SG': {'stroke': GREY},
        'n-G': {'stroke': BLUE}, 't-G': {'fill': BLUE},
        'h-A': {'o': 0}, 'ht-A': {'o': 0},
        'h-G8': {'x': 118}, 'ht-G8': {'x': 158},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'e-AS': {'o': 1, 'stroke': YELLOW},
        't-st': {'text': bi(f'Check A (cost {c_sa}); A → S (cost {cand_back}) does not beat 0 ✗',
                            f'先查 A（代价 {c_sa}）；回 S 代价 {cand_back} 不比 0 便宜，跳过 ✗'), 'fill': YELLOW},
    })

    # Step 3: Road A -> G lowers G from 8 to 2: put G: 2 ahead of outdated G: 8
    sc.change(bi(f'A’s other road reaches G for total cost {best_cost}, beating {c_sg}. Put G: {best_cost} at the front of the waiting list and leave G: {c_sg} outdated.',
                 f'从 A 去 G 总代价只要 {best_cost}，比刚才的 {c_sg} 更便宜。把 G: {best_cost} 排到最前，旧的 G: {c_sg} 留在后面作废。'), {
        'e-AS': {'stroke': RED},
        'n-A': {'stroke': BLUE}, 't-A': {'fill': BLUE},
        'e-AG': {'o': 1, 'stroke': YELLOW}, 'w-AG': {'o': 1},
        'n-G': {'stroke': YELLOW},
        't-G': {'text': bi(f'G: cost {best_cost}', f'G：代价 {best_cost}'), 'fill': YELLOW},
        'h-G2': {'o': 1, 'stroke': YELLOW}, 'ht-G2': {'o': 1, 'fill': YELLOW},
        'h-G8': {'x': 200, 'stroke': DIM, 'o': 0.6},
        'ht-G8': {'x': 240, 'text': f'G: {c_sg} ✗', 'fill': GREY, 'o': 0.7},
        't-st': {'text': bi(f'Via A, G drops from {c_sg} to {best_cost}; old {c_sg} is outdated ✗',
                            f'经由 A 到 G 只需 {best_cost}（优于 {c_sg}）；旧的 {c_sg} 作废 ✗'), 'fill': YELLOW},
    })

    # Step 4: Take G: 2 from front -> safely return (2, ['S', 'A', 'G'])
    sc.change(bi(f'Now G (cost {best_cost}) comes off the front as the cheapest route left, confirming S → A → G as the lowest-cost route.',
                 f'现在代价 {best_cost} 的 G 作为全场最便宜的一项排到最前被取出，确认最低代价路线是 S → A → G。'), {
        'e-SA': {'stroke': YELLOW}, 'e-AG': {'stroke': YELLOW},
        'n-S': {'stroke': YELLOW}, 't-S': {'fill': YELLOW},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'n-G': {'stroke': YELLOW}, 't-G': {'fill': YELLOW},
        'h-G2': {'stroke': YELLOW}, 'ht-G2': {'text': f'G: {best_cost} ✓', 'fill': YELLOW},
        't-st': {'text': bi(f'G (cost {best_cost}) comes out cheapest ✓ → S → A → G',
                            f'代价 {best_cost} 的 G 作为最便宜项取出 ✓ → S → A → G'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('When road costs are never negative, first spotting the goal is only a rough draft; wait until the goal is the cheapest option left.',
                 '只要每段路的代价都不是负数，第一次看到终点只是暂定值；等终点成为待查队列里最便宜的一项再停，才不会漏掉好路。'), {
        'e-SA': {'stroke': TEAL}, 'e-AG': {'stroke': TEAL},
        'n-S': {'stroke': TEAL}, 't-S': {'fill': TEAL},
        'n-A': {'stroke': TEAL}, 't-A': {'fill': TEAL},
        'n-G': {'stroke': TEAL}, 't-G': {'fill': TEAL},
        'h-G2': {'stroke': TEAL}, 'ht-G2': {'fill': TEAL},
        't-st': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['priority-queue-goal-on-pop'] = scene_priority_queue_goal_on_pop().write(OUT, 'priority-queue-goal-on-pop')
print(json.dumps(dims))
