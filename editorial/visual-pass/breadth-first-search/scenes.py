import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('breadth-first-search')
graph = ns['graph']
bfs = ns['bfs']

path = bfs(graph, 'S', 'G')
n_edges = len(path) - 1
d0, d1, d2 = 0, 1, 2
assert path == ['S', 'A', 'G'] and n_edges == 2

OUT = R / 'public' / 'anim' / 'breadth-first-search'
dims = {}


def scene_fifo_distance_layers():
    sc = Scene(bi('Check one step away before two steps away',
                  '先查一步能到的，再查两步能到的'), h=274)

    # Layer labels (0 steps, 1 step, 2 steps)
    sc.text('l0', 68, 20, bi(f'{d0} steps', f'{d0} 步'), size=13, color=GREY, weight=600, o=0)
    sc.text('l1', 196, 20, bi(f'{d1} step', f'{d1} 步'), size=13, color=GREY, weight=600, o=0)
    sc.text('l2', 324, 20, bi(f'{d2} steps', f'{d2} 步'), size=13, color=GREY, weight=600, o=0)

    # Graph edges for {'S':['A','B'], 'A':['S','G'], 'B':['G'], 'G':[]}
    sc.arrow('e-SA', 94, 82, 170, 58, color=DIM, width=2, o=0)
    sc.arrow('e-SB', 94, 100, 170, 124, color=DIM, width=2, o=0)
    sc.path('e-AS', 'M 172 46 Q 128 32 90 74', stroke=DIM, width=1.8,
            marker_end=arrow_marker(DIM), o=0)
    sc.arrow('e-AG', 222, 58, 298, 82, color=DIM, width=2, o=0)
    sc.arrow('e-BG', 222, 124, 298, 100, color=DIM, width=2, o=0)

    # Graph nodes (drawn as pill boxes so text stays cleanly inside)
    sc.rect('n-S', 42, 74, 52, 34, fill='#172136', stroke=BLUE, sw=2, rx=17, o=0)
    sc.rect('n-A', 170, 38, 52, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-B', 170, 110, 52, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-G', 298, 74, 52, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)

    sc.text('t-S', 68, 96, 'S', size=14, color=BLUE, weight=700, o=0)
    sc.text('t-A', 196, 60, 'A', size=14, color=GREY, weight=700, o=0)
    sc.text('t-B', 196, 132, 'B', size=14, color=GREY, weight=700, o=0)
    sc.text('t-G', 324, 96, 'G', size=14, color=GREY, weight=700, o=0)

    # Queue track and sliding tokens
    sc.rect('q-track', 18, 158, 364, 42, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('q-lbl', 74, 184, bi('Queue:', '排队队列：'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('q-S', 128, 166, 42, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('q-A', 128, 166, 42, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('q-B', 178, 166, 42, 26, fill='#223252', stroke=BLUE, sw=1.6, rx=6, o=0)

    sc.text('qt-S', 149, 184, 'S', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-A', 149, 184, 'A', size=13, color=WHITE, weight=700, o=0)
    sc.text('qt-B', 199, 184, 'B', size=13, color=WHITE, weight=700, o=0)

    sc.text('t-res', 298, 184, bi(f'Start: {d0} steps', f'起点：{d0} 步'),
            size=13, color=BLUE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 216, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240,
            bi('First in, first out checks 1 step out before 2',
               '先进先出：查完一步能到的，再查两步能到的'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Enqueue S at 0 steps
    sc.change(bi(f'Put start S into a queue (first in, first out) at {d0} steps, and remember that S has already been seen.',
                 f'把起点 S 放进队列（先进先出，站在 {d0} 步处），并记下 S 已经见过了。'), {
        'l0': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 0.5}, 'l2': {'o': 0.5},
        'e-SA': {'o': 0.5}, 'e-SB': {'o': 0.5}, 'e-AS': {'o': 0.45},
        'e-AG': {'o': 0.5}, 'e-BG': {'o': 0.5},
        'n-S': {'o': 1, 'stroke': YELLOW}, 't-S': {'o': 1, 'fill': YELLOW},
        'n-A': {'o': 1}, 't-A': {'o': 1},
        'n-B': {'o': 1}, 't-B': {'o': 1},
        'n-G': {'o': 1}, 't-G': {'o': 1},
        'q-track': {'o': 1}, 'q-lbl': {'o': 1},
        'q-S': {'o': 1, 'stroke': YELLOW}, 'qt-S': {'o': 1, 'fill': YELLOW},
        't-res': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Take S from front, add 1-step neighbors A and B to back
    sc.change(bi(f'Take S from the front of the queue. Its {d1}-step neighbors A and B join the back and are marked seen right away.',
                 '从队首取出 S，一步能到的邻居 A 和 B 排到队尾，并立刻标为“已见过”。'), {
        'l0': {'fill': GREY}, 'l1': {'o': 1, 'fill': YELLOW},
        'n-S': {'stroke': BLUE}, 't-S': {'fill': BLUE},
        'q-S': {'o': 0}, 'qt-S': {'o': 0},
        'e-SA': {'o': 1, 'stroke': YELLOW}, 'e-SB': {'o': 1, 'stroke': YELLOW},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'n-B': {'stroke': YELLOW}, 't-B': {'fill': YELLOW},
        'q-A': {'o': 1, 'stroke': YELLOW}, 'qt-A': {'o': 1, 'fill': YELLOW},
        'q-B': {'o': 1, 'stroke': YELLOW}, 'qt-B': {'o': 1, 'fill': YELLOW},
        't-res': {'text': bi('Seen: S, A, B', '已记录：S, A, B'), 'fill': BLUE},
    })

    # Step 3: Take A (B moves to front), skip arrow back to S
    sc.change(bi('Next, take A from the front while B moves up. The arrow back to S leads to a place already seen, so skip it.',
                 '接着取出队首的 A（B 往前移）；指回 S 的箭头通向已经见过的地方，直接跳过，不会绕圈。'), {
        'l1': {'fill': GREY},
        'e-SA': {'stroke': BLUE}, 'e-SB': {'stroke': BLUE},
        'n-B': {'stroke': BLUE}, 't-B': {'fill': BLUE},
        'q-A': {'o': 0}, 'qt-A': {'o': 0},
        'q-B': {'x': 128, 'stroke': BLUE}, 'qt-B': {'x': 149, 'fill': WHITE},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'e-AS': {'o': 1, 'stroke': YELLOW},
        't-res': {'text': bi('A → S already seen ✗', 'A → S 已见过，跳过 ✗'), 'fill': YELLOW},
    })

    # Step 4: A discovers goal G at 2 steps -> route S -> A -> G (2 steps)
    sc.change(bi(f'A’s other arrow reaches goal G at {d2} steps, giving the {n_edges}-step route S → A → G before B even needs to be checked.',
                 f'A 的另一条箭头在 {d2} 步处找到目标 G，还没轮到检查 B 就已得出 {n_edges} 步路线 S → A → G。'), {
        'e-AS': {'stroke': RED},
        'l2': {'o': 1, 'fill': YELLOW},
        'e-SA': {'stroke': YELLOW}, 'e-AG': {'o': 1, 'stroke': YELLOW},
        'n-S': {'stroke': YELLOW}, 't-S': {'fill': YELLOW},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'n-G': {'stroke': YELLOW}, 't-G': {'fill': YELLOW},
        't-res': {'text': bi('Route: S → A → G ✓', '路线：S → A → G ✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Because the queue finishes closer places before farther ones, the first time G appears uses the fewest steps ({n_edges} here).',
                 f'因为先进先出总是先查完更近的一圈再去更远的一圈，第一次遇到 G 时一定步数最少（这里是 {n_edges} 步）。'), {
        'l2': {'fill': GREY},
        'e-SA': {'stroke': TEAL}, 'e-AG': {'stroke': TEAL},
        'n-S': {'stroke': TEAL}, 't-S': {'fill': TEAL},
        'n-A': {'stroke': TEAL}, 't-A': {'fill': TEAL},
        'n-G': {'stroke': TEAL}, 't-G': {'fill': TEAL},
        't-res': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['fifo-distance-layers'] = scene_fifo_distance_layers().write(OUT, 'fifo-distance-layers')
print(json.dumps(dims))
