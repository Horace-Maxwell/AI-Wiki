import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('heuristic-search')
graph = ns['graph']
h = ns['h']
h_star = ns['exact_remaining']
consistent = ns['consistent']
greedy_cost = ns['greedy_cost']

c_sa = dict(graph['S'])['A']
c_sb = dict(graph['S'])['B']
c_ag = dict(graph['A'])['G']
c_bg = dict(graph['B'])['G']
g_bad = greedy_cost(graph, h, 'S', 'G')
g_opt = c_sb + c_bg
assert consistent(graph, h, {'G'})
assert all(h[s] <= h_star[s] for s in h)
assert (c_sa, c_sb, c_ag, c_bg, g_bad, g_opt) == (1, 2, 100, 2, 101, 4)

OUT = R / 'public' / 'anim' / 'heuristic-search'
dims = {}


def scene_consistent_heuristic_greedy_trap():
    sc = Scene(bi('Looking only ahead can miss a cheap route',
                  '只看剩余距离，为何会漏掉便宜路线'), h=276)

    # Diamond graph edges: S -> A (1), A -> G (100), S -> B (2), B -> G (2)
    sc.arrow('e-SA', 102, 66, 161, 42, color=DIM, width=2.2, o=0)
    sc.arrow('e-AG', 239, 42, 298, 66, color=DIM, width=2.2, o=0)
    sc.arrow('e-SB', 102, 84, 161, 108, color=DIM, width=2.2, o=0)
    sc.arrow('e-BG', 239, 108, 298, 84, color=DIM, width=2.2, o=0)

    sc.text('w-SA', 126, 40, f'{c_sa}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-AG', 278, 40, f'{c_ag}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-SB', 124, 116, f'{c_sb}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-BG', 276, 116, f'{c_bg}', size=13, color=GREY, weight=700, o=0)

    # Vertex pills showing h values
    sc.rect('n-S', 24, 58, 78, 34, fill='#172136', stroke=BLUE, sw=2, rx=17, o=0)
    sc.rect('n-A', 161, 18, 78, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-B', 161, 98, 78, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-G', 298, 58, 78, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)

    sc.text('t-S', 63, 80, f'S: h={h["S"]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('t-A', 200, 40, f'A: h={h["A"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('t-B', 200, 120, f'B: h={h["B"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('t-G', 337, 80, f'G: h={h["G"]}', size=13, color=GREY, weight=700, o=0)

    # Greedy frontier bar ranked by h alone
    sc.rect('fq-box', 16, 144, 368, 42, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('fq-lbl', 68, 170, bi('Only by h:', '只按 h 排：'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('q-A', 120, 152, 108, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('q-G', 120, 152, 118, 26, fill='#223252', stroke=RED, sw=1.6, rx=6, o=0)
    sc.rect('q-B', 236, 152, 108, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)

    sc.text('qt-A', 174, 170, f'A (h={h["A"]}, g={c_sa})', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-G', 179, 170, f'G (h={h["G"]}, g={g_bad})', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-B', 290, 170, f'B (h={h["B"]}, g={c_sb})', size=13, color=WHITE, weight=700, o=0)

    # Status line
    sc.text('t-st', 200, 206,
            bi(f'Safe guesses h: never too high (best cost is {g_opt})',
               f'安全估计 h：从不高估（最便宜总价为 {g_opt}）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 222, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246,
            bi('Looking only at cost left h ignores cost paid g',
               '只看剩余估计 h，会忽略已经付出的花费 g'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Verify h is admissible and consistent on this diamond graph
    sc.change(bi(f'Each node shows a safe guess h of cost left to G—never too high, and smooth across every edge. The cheapest true route costs {g_opt}.',
                 f'每个节点标出到终点 G 的剩余花费估计 h：从不高估，且每走一步都自洽。真正最便宜的路线只需 {g_opt}。'), {
        'e-SA': {'o': 0.75}, 'e-AG': {'o': 0.75}, 'e-SB': {'o': 0.75}, 'e-BG': {'o': 0.75},
        'w-SA': {'o': 1}, 'w-AG': {'o': 1}, 'w-SB': {'o': 1}, 'w-BG': {'o': 1},
        'n-S': {'o': 1, 'stroke': YELLOW}, 't-S': {'o': 1, 'fill': YELLOW},
        'n-A': {'o': 1, 'stroke': YELLOW}, 't-A': {'o': 1, 'fill': YELLOW},
        'n-B': {'o': 1, 'stroke': YELLOW}, 't-B': {'o': 1, 'fill': YELLOW},
        'n-G': {'o': 1, 'stroke': YELLOW}, 't-G': {'o': 1, 'fill': YELLOW},
        'fq-box': {'o': 1}, 'fq-lbl': {'o': 1},
        't-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Expand S -> greedy orders A (h=0) ahead of B (h=2)
    sc.change(bi(f'From S we reach A (cost paid g = {c_sa}) and B (g = {c_sb}). A greedy search looks only at h, so it puts A (h = {h["A"]}) ahead of B (h = {h["B"]}).',
                 f'从 S 可到 A（已花 g = {c_sa}）和 B（g = {c_sb}）。贪心搜索只比剩余估计 h，因为 {h["A"]} < {h["B"]} 而先选 A。'), {
        'n-S': {'stroke': BLUE}, 't-S': {'fill': BLUE},
        'n-G': {'stroke': DIM}, 't-G': {'fill': GREY},
        'e-SA': {'o': 1, 'stroke': YELLOW}, 'e-SB': {'o': 1, 'stroke': BLUE},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'n-B': {'stroke': BLUE}, 't-B': {'fill': BLUE},
        'q-A': {'o': 1, 'stroke': YELLOW}, 'qt-A': {'o': 1, 'fill': YELLOW},
        'q-B': {'o': 1}, 'qt-B': {'o': 1},
        't-st': {'text': bi(f'Smallest h first: A (h={h["A"]}) ahead of B (h={h["B"]})',
                            f'只看最小 h：A (h={h["A"]}) 排在 B (h={h["B"]}) 前面'), 'fill': YELLOW},
    })

    # Step 3: Pop A -> follow expensive edge A -> G (cost 100), pushing G (h=0, g=101) ahead of B (h=2)
    sc.change(bi(f'From A, the road to G costs {c_ag}! Total cost paid reaches g = {g_bad}, yet G has h = {h["G"]}, so it still jumps ahead of B (h = {h["B"]}).',
                 f'从 A 走到 G 要花 {c_ag}，累计已花 g = {g_bad}；但 G 的剩余估计 h = {h["G"]}，仍排在 B（h = {h["B"]}）前面。'), {
        'e-SA': {'stroke': RED}, 'n-A': {'stroke': RED}, 't-A': {'fill': RED},
        'q-A': {'o': 0}, 'qt-A': {'o': 0},
        'e-AG': {'o': 1, 'stroke': YELLOW}, 'w-AG': {'fill': YELLOW},
        'n-G': {'stroke': YELLOW}, 't-G': {'fill': YELLOW},
        'q-G': {'o': 1, 'stroke': YELLOW}, 'qt-G': {'o': 1, 'fill': YELLOW},
        'q-B': {'x': 248}, 'qt-B': {'x': 302},
        't-st': {'text': bi(f'A → G costs {c_ag}, yet G (h={h["G"]}) beats B (h={h["B"]})',
                            f'A → G 花了 {c_ag}，但 G (h={h["G"]}) 仍排在 B (h={h["B"]}) 前'), 'fill': YELLOW},
    })

    # Step 4: Pop G -> greedy returns 101 while S -> B -> G costs 4
    sc.change(bi(f'Greedy search picks G next and stops with cost {g_bad}, missing the {g_opt}-cost bottom route S → B → G still waiting at B.',
                 f'贪心搜索接着取出 G 并以总价 {g_bad} 结束，错过了还在 B 处等待、总价只要 {g_opt} 的下路 S → B → G。'), {
        'w-AG': {'fill': RED},
        'e-AG': {'stroke': RED},
        'n-G': {'stroke': RED}, 't-G': {'fill': RED},
        'q-G': {'stroke': RED}, 'qt-G': {'text': bi(f'G: cost {g_bad} ✗', f'G：总价 {g_bad} ✗'), 'fill': RED},
        'e-SB': {'stroke': YELLOW}, 'e-BG': {'o': 1, 'stroke': YELLOW},
        'n-B': {'stroke': YELLOW}, 't-B': {'fill': YELLOW},
        'q-B': {'stroke': YELLOW}, 'qt-B': {'fill': YELLOW},
        't-st': {'text': bi(f'Stops at cost {g_bad} ✗ — misses S → B → G at {g_opt} ✓',
                            f'以总价 {g_bad} 结束 ✗，漏掉总价 {g_opt} 的 S → B → G ✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Even a reliable guess of remaining cost cannot find the cheapest route alone; you must also count what you already paid, using g + h.',
                 '就算对剩余路程的估计再可靠，只看它也会走冤枉路；必须把已付花费也算进来，按 g + h 排序。'), {
        'e-SB': {'stroke': TEAL}, 'e-BG': {'stroke': TEAL},
        'n-B': {'stroke': TEAL}, 't-B': {'fill': TEAL},
        'q-B': {'stroke': TEAL}, 'qt-B': {'fill': TEAL},
        't-st': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['consistent-heuristic-greedy-trap'] = scene_consistent_heuristic_greedy_trap().write(
    OUT, 'consistent-heuristic-greedy-trap'
)
print(json.dumps(dims))
