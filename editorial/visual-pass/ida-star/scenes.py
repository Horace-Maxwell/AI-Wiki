import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ida-star')
graph = ns['graph']
result = ns['result']

t0, t1, t2 = result['thresholds']     # 2, 3, 4
best_cost = result['cost']            # 4
c_sa = graph['S'][0][1]               # 3
c_sb = graph['S'][1][1]               # 1
c_ba = graph['B'][0][1]               # 1
c_ag = graph['A'][0][1]               # 2

h_map = {'S': 2, 'A': 1, 'B': 1, 'G': 0}
f_direct_a = c_sa + h_map['A']        # 4
f_detour_a = c_sb + c_ba + h_map['A'] # 3
direct_g = c_sa + c_ag                # 5

OUT = R / 'public' / 'anim' / 'ida-star'
dims = {}


def _trim(p, q, r=19):
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    return (p[0] + dx / d * r, p[1] + dy / d * r,
            q[0] - dx / d * r, q[1] - dy / d * r)


def scene_threshold_passes():
    sc = Scene(bi('Raising a cost limit instead of storing a queue',
                  '用逐步抬高的代价上限代替大队列'), h=304)

    pos = {'S': (56, 126), 'A': (232, 84), 'B': (152, 190), 'G': (346, 126)}

    # Top-left threshold badge
    sc.rect('lim-b', 16, 16, 136, 32, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
    sc.text('lim-t', 84, 16 + 16 + 5,
            bi(f'cost limit: {t0}', f'代价上限：{t0}'),
            size=13, color=BLUE, weight=700, o=0)

    # Directed edges (trimmed to node circles)
    for eid, u, v in [('e-sa', 'S', 'A'), ('e-sb', 'S', 'B'),
                      ('e-ba', 'B', 'A'), ('e-ag', 'A', 'G')]:
        x1, y1, x2, y2 = _trim(pos[u], pos[v], 19)
        sc.arrow(eid, x1, y1, x2, y2, color=GREY, width=2.2, o=0)

    # Edge costs placed well away from segments
    sc.text('w-sa', 138, 86, f'{c_sa}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-sb', 90, 174, f'{c_sb}', size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('w-ba', 206, 154, f'{c_ba}', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('w-ag', 296, 86, f'{c_ag}', size=13, color=GREY, weight=700, o=0)

    # Node pills (using rounded rect rx=17 so centered labels sit cleanly inside boxes)
    for nid, (cx, cy) in pos.items():
        col = BLUE if nid == 'S' else GREY
        sc.rect(f'n-{nid}', cx - 18, cy - 17, 36, 34, fill='#172136', stroke=col, sw=1.8, rx=17, o=0)
        sc.text(f'nt-{nid}', cx, cy + 5, nid, size=14, color=WHITE, weight=700, o=0)

    # Score / cutoff callouts
    sc.text('cut-a', 232, 54,
            bi(f'direct: ✕ {f_direct_a}', f'直达：✕ {f_direct_a}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('cut-ba', 152, 224,
            bi(f'via B to A: ✕ {f_detour_a}', f'经 B 到 A：✕ {f_detour_a}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('cut-g', 346, 162,
            bi(f'✕ score {best_cost}', f'✕ 总分 {best_cost}'),
            size=13, color=RED, weight=700, anchor='middle', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 252 + 18 + 5,
            bi('Raise limit to smallest cut-off score; keep only one path',
               '每次升到最小超限分数，只保存当前一条路径'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Map and starting cost limit 2
    s1 = {'lim-b': {'o': 1, 'stroke': YELLOW}, 'lim-t': {'o': 1, 'fill': YELLOW}}
    for eid in ('e-sa', 'e-sb', 'e-ba', 'e-ag'):
        s1[eid] = {'o': 1}
    for wid in ('w-sa', 'w-sb', 'w-ba', 'w-ag'):
        s1[wid] = {'o': 1}
    for nid in ('S', 'A', 'B', 'G'):
        s1[f'n-{nid}'] = {'o': 1}
        s1[f'nt-{nid}'] = {'o': 1}
    s1['n-S'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Start at S with cost limit {t0}, the estimated remaining cost from S to G.',
                 f'从 S 出发，初始代价上限设为 {t0}（S 到 G 的估计剩余代价）。'), s1)

    # Step 2: Pass 1 (limit 2) cuts off scores 4 and 3 -> smallest exceeded is 3
    sc.change(bi(f'Under limit {t0}, reaching A scores {f_direct_a} directly or {f_detour_a} via B. Both exceed the limit, so the smallest ({f_detour_a}) is next.',
                 f'上限 {t0} 下，直达 A 总分 {f_direct_a}、经 B 到 A 总分 {f_detour_a}，均超限；最小超限值 {f_detour_a} 成为下一轮上限。'), {
        'lim-b': {'stroke': BLUE}, 'lim-t': {'fill': BLUE},
        'n-S': {'stroke': BLUE}, 'n-B': {'stroke': BLUE}, 'e-sb': {'stroke': BLUE},
        'e-sa': {'stroke': YELLOW, 'dash': '4 3'},
        'e-ba': {'stroke': YELLOW, 'dash': '4 3'},
        'cut-a': {'o': 1, 'fill': YELLOW},
        'cut-ba': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Pass 2 (limit 3) reaches A via B, cuts off G at score 4
    sc.change(bi(f'Raise the limit to {t1}: route S–B–A now fits, and G is cut off at score {best_cost}, setting the next limit to {t2}.',
                 f'上限升至 {t1}：路线 S–B–A 得以通过，G 因总分 {best_cost} 超限被截断，下一轮上限设为 {t2}。'), {
        'lim-b': {'stroke': YELLOW},
        'lim-t': {'fill': YELLOW, 'text': bi(f'cost limit: {t1}', f'代价上限：{t1}')},
        'e-sa': {'stroke': RED}, 'cut-a': {'fill': RED},
        'cut-ba': {'o': 0},
        'e-ba': {'stroke': BLUE, 'dash': 'none'}, 'n-A': {'stroke': BLUE},
        'e-ag': {'stroke': YELLOW, 'dash': '4 3'},
        'cut-g': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Pass 3 (limit 4) explores direct S->A->G first, rejects G at cost 5
    sc.change(bi(f'At limit {t2}, depth-first search tries direct S–A–G first, reaching G with cost {direct_g}—over the limit, so it is rejected.',
                 f'上限 {t2} 时，深度优先先走直达路线 S–A–G，到 G 代价为 {direct_g}，因超限被拒绝。'), {
        'lim-b': {'stroke': YELLOW},
        'lim-t': {'fill': YELLOW, 'text': bi(f'cost limit: {t2}', f'代价上限：{t2}')},
        'e-sb': {'stroke': GREY}, 'e-ba': {'stroke': GREY}, 'n-B': {'stroke': GREY},
        'e-sa': {'stroke': YELLOW, 'dash': 'none'},
        'e-ag': {'stroke': YELLOW, 'dash': '4 3'},
        'cut-a': {'text': bi(f'direct G: ✕ {direct_g}', f'直达 G：✕ {direct_g}'), 'fill': YELLOW},
        'cut-g': {'o': 0},
    })

    # Step 5: Backtrack to S->B->A->G, accept G at cost 4
    sc.change(bi(f'Backtracking along S–B–A–G reaches G with total cost {best_cost}, fitting limit {t2} and returning the cheapest route.',
                 f'回溯改走 S–B–A–G 后，到达 G 的总代价为 {best_cost}，符合上限 {t2}，返回最优路线。'), {
        'lim-b': {'stroke': BLUE}, 'lim-t': {'fill': BLUE},
        'e-sa': {'stroke': RED, 'dash': '4 3'}, 'cut-a': {'fill': RED},
        'n-S': {'stroke': YELLOW}, 'n-B': {'stroke': YELLOW},
        'n-A': {'stroke': YELLOW}, 'n-G': {'stroke': YELLOW},
        'e-sb': {'stroke': YELLOW, 'stroke_width': 2.8},
        'e-ba': {'stroke': YELLOW, 'stroke_width': 2.8},
        'e-ag': {'stroke': YELLOW, 'dash': 'none', 'stroke_width': 2.8},
        'cut-g': {'o': 1, 'x': 332, 'text': bi(f'✓ cost {best_cost}', f'✓ 代价 {best_cost}'), 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Raising the limit to the smallest cut-off score each pass, IDA* found the cheapest route here without a large queue.',
                 '每轮把上限抬到最小超限分数，IDA* 在这里不用大队列就找到了最便宜路线。'), {
        'n-S': {'stroke': TEAL}, 'n-B': {'stroke': TEAL},
        'n-A': {'stroke': TEAL}, 'n-G': {'stroke': TEAL},
        'e-sb': {'stroke': TEAL}, 'e-ba': {'stroke': TEAL}, 'e-ag': {'stroke': TEAL},
        'cut-g': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['threshold-passes'] = scene_threshold_passes().write(OUT, 'threshold-passes')
print(json.dumps(dims))
