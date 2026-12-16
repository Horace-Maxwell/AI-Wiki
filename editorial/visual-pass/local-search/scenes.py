import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('local-search')
graph = ns['graph']
start = ns['start']                   # (0, 0, 1, 1)
cut_value = ns['cut_value']
gain = ns['gain']
search = ns['search']

w_top = graph[1][0][2]                # 2 on (0,1)
w_right = graph[1][1][2]              # 3 on (1,2)
w_bot = graph[1][2][2]                # 2 on (2,3)
w_left = graph[1][3][2]               # 3 on (3,0)

c_start = cut_value(graph, start)     # 6
g_one, _ = gain(graph, start, (1,))   # -1
c_one = cut_value(graph, (0, 1, 1, 1))# 5
g_two, _ = gain(graph, start, (1, 2)) # +4

res1 = search(graph, start, k=1, budget=10)
res2 = search(graph, start, k=2, budget=10)
c_opt = res2['value']                 # 10
ev1 = res1['edge_visits']             # 8
ev2 = res2['edge_visits']             # 32

OUT = R / 'public' / 'anim' / 'local-search'
dims = {}


def scene_one_flip_vs_two_flip():
    sc = Scene(bi('How the move rule changes getting stuck',
                  '改变移动规则如何解开局部卡死'), h=304)

    # Edges of the 4-node cycle (drawn first)
    sc.line('e-01', 100, 58, 152, 58, color=DIM, width=1.8, dash='4 3', o=0)
    sc.line('e-23', 100, 162, 152, 162, color=DIM, width=1.8, dash='4 3', o=0)
    sc.line('e-30', 59, 74, 59, 146, color=TEAL, width=3.0, o=0)
    sc.line('e-12', 193, 74, 193, 146, color=TEAL, width=3.0, o=0)

    # Edge weights
    sc.text('w-01', 126, 46, f'{w_top}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-23', 126, 182, f'{w_bot}', size=13, color=GREY, weight=700, o=0)
    sc.text('w-30', 46, 115, f'{w_left}', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.text('w-12', 205, 115, f'{w_right}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Four vertex pills: 0 (top-left), 1 (top-right), 2 (bottom-right), 3 (bottom-left)
    coords = [(18, 43, 0), (152, 43, 1), (152, 147, 2), (18, 147, 3)]
    for x, y, idx in coords:
        g = start[idx]
        col = BLUE if g == 0 else PURPLE
        sc.rect(f'v-{idx}', x, y, 82, 30, fill='#172136', stroke=col, sw=1.7, rx=15, o=0)
        sc.text(f'vt-{idx}', x + 41, y + 15 + 5,
                bi(f'#{idx}: grp {g}', f'点{idx}：{g}组'),
                size=13, color=col, weight=700, o=0)

    sc.text('score', 126, 218,
            bi(f'crossing sum: {c_start}', f'跨组总分：{c_start}'),
            size=14, color=TEAL, weight=700, o=0)

    # Right comparison card (x=248..386, w=138)
    sc.rect('card', 248, 42, 138, 152, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('c1-h', 317, 66, bi('1-node move', '单点翻转'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('c1-v', 317, 88, bi(f'✕ stuck at {res1["value"]}', f'✕ 停在 {res1["value"]}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('c1-w', 317, 108, bi(f'{ev1} edge checks', f'{ev1} 次查边'),
            size=13, color=GREY, o=0)

    sc.text('c2-h', 317, 138, bi('2-node move', '双点同翻'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('c2-v', 317, 160, bi(f'✓ reaches {c_opt}', f'✓ 达到 {c_opt}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('c2-w', 317, 180, bi(f'{ev2} edge checks', f'{ev2} 次查边'),
            size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 250 + 18 + 5,
            bi('Wider moves escape traps, at a higher check cost',
               '更大的邻域能跳出局部卡死，但每轮查边成本也更高'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Initial partition 0011 -> crossing edges 3 + 3 = 6
    s1 = {
        'e-01': {'o': 1}, 'e-23': {'o': 1},
        'e-30': {'o': 1, 'stroke': YELLOW}, 'e-12': {'o': 1, 'stroke': YELLOW},
        'w-01': {'o': 1}, 'w-23': {'o': 1},
        'w-30': {'o': 1, 'fill': YELLOW}, 'w-12': {'o': 1, 'fill': YELLOW},
        'score': {'o': 1, 'fill': YELLOW},
    }
    for idx in range(4):
        s1[f'v-{idx}'] = {'o': 1}
        s1[f'vt-{idx}'] = {'o': 1}
    sc.change(bi(f'Divide four nodes into group 0 (top) and group 1 (bottom). Two weight-{w_left} edges cross groups, scoring {c_start}.',
                 f'把四个点分为 0 组（上）和 1 组（下）：两条权重 {w_left} 的边跨组，总分为 {c_start}。'), s1)

    # Step 2: Try flipping node 1 alone -> loses 3, gains 2 -> score 5 (-1)
    sc.change(bi(f'Flip the top-right node alone to group 1: you gain a weight-{w_top} edge and lose a weight-{w_right} one, dropping to {c_one}.',
                 f'单独把右上点翻到 1 组：多一条权重 {w_top} 的跨组边、少一条权重 {w_right} 的边，得分降为 {c_one}。'), {
        'e-30': {'stroke': TEAL}, 'w-30': {'fill': TEAL},
        'v-1': {'stroke': YELLOW},
        'vt-1': {'fill': YELLOW, 'text': bi('#1: grp 1', '点1：1组')},
        'e-01': {'stroke': YELLOW, 'width': 2.6, 'dash': 'none'}, 'w-01': {'fill': YELLOW},
        'e-12': {'stroke': RED, 'width': 1.8, 'dash': '4 3'}, 'w-12': {'fill': RED},
        'score': {'text': bi(f'crossing sum: {c_one} ({g_one})', f'跨组总分：{c_one}（{g_one}）'), 'fill': YELLOW},
    })

    # Step 3: Put node 1 back -> 1-node neighborhood is stuck at local optimum 6
    sc.change(bi(f'Undo that move: flipping any single node changes the score by {g_one}, so single-node search stops stuck at {c_start}.',
                 f'撤回该步：单独翻转任一点都会使分数变化 {g_one}，单点搜索只能停在 {c_start}。'), {
        'v-1': {'stroke': BLUE},
        'vt-1': {'fill': BLUE, 'text': bi('#1: grp 0', '点1：0组')},
        'e-01': {'stroke': DIM, 'width': 1.8, 'dash': '4 3'}, 'w-01': {'fill': GREY},
        'e-12': {'stroke': TEAL, 'width': 3.0, 'dash': 'none'}, 'w-12': {'fill': TEAL},
        'score': {'text': bi(f'✕ 1-move stuck: {c_start}', f'✕ 单点卡在：{c_start}'), 'fill': YELLOW},
        'card': {'o': 1}, 'c1-h': {'o': 1},
        'c1-v': {'o': 1, 'fill': YELLOW}, 'c1-w': {'o': 1},
    })

    # Step 4: Allow 2-node move: flip nodes 1 and 2 together -> all 4 edges cross -> score 10 (+4)
    sc.change(bi(f'Allow two nodes to flip together (nodes 1 and 2): their weight-{w_right} edge stays crossing, lifting the score to {c_opt}.',
                 f'允许两点同时翻转（点 1 与点 2）：它们之间权重 {w_right} 的边依然跨组，总分升至 {c_opt}。'), {
        'c1-v': {'fill': RED},
        'v-1': {'stroke': YELLOW},
        'vt-1': {'fill': YELLOW, 'text': bi('#1: grp 1', '点1：1组')},
        'v-2': {'stroke': YELLOW},
        'vt-2': {'fill': YELLOW, 'text': bi('#2: grp 0', '点2：0组')},
        'e-01': {'stroke': YELLOW, 'width': 2.8, 'dash': 'none'}, 'w-01': {'fill': YELLOW},
        'e-23': {'stroke': YELLOW, 'width': 2.8, 'dash': 'none'}, 'w-23': {'fill': YELLOW},
        'e-12': {'stroke': YELLOW}, 'w-12': {'fill': YELLOW},
        'score': {'text': bi(f'✓ all cross: {c_opt} (+{g_two})', f'✓ 全部跨组：{c_opt}（+{g_two}）'), 'fill': YELLOW},
    })

    # Step 5: Cost trade-off (8 vs 32 edge checks under budget 10)
    sc.change(bi(f'Flipping pairs reached {c_opt} after {ev2} edge checks; single flips stopped at 6 after only {ev1}. A larger move set costs more.',
                 f'同翻两点在 {ev2} 次查边后到达 {c_opt}；单点翻转只查了 {ev1} 次就停在 6。更大的邻域要查更多。'), {
        'v-1': {'stroke': PURPLE}, 'vt-1': {'fill': PURPLE},
        'v-2': {'stroke': BLUE}, 'vt-2': {'fill': BLUE},
        'e-01': {'stroke': TEAL}, 'w-01': {'fill': TEAL},
        'e-23': {'stroke': TEAL}, 'w-23': {'fill': TEAL},
        'e-12': {'stroke': TEAL}, 'w-12': {'fill': TEAL},
        'score': {'fill': TEAL},
        'c2-h': {'o': 1}, 'c2-v': {'o': 1, 'fill': YELLOW}, 'c2-w': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('What counts as "stuck" depends on which moves are allowed, and richer moves make each sweep cost more.',
                 '“走不动了”取决于允许什么样的移动；动作越丰富，每轮扫描的代价也越高。'), {
        'c2-v': {'fill': TEAL}, 'c2-w': {'fill': GREY},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['one-flip-vs-two-flip'] = scene_one_flip_vs_two_flip().write(OUT, 'one-flip-vs-two-flip')
print(json.dumps(dims))
