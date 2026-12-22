import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bidirectional-search')
bidirectional_bfs = ns['bidirectional_bfs']

counter_graph = {
    'S': ['A', 'B'],
    'A': ['C'],
    'C': ['E'],
    'E': ['G'],
    'B': ['D'],
    'D': ['G'],
    'G': [],
}
short_path = bidirectional_bfs(counter_graph, 'S', 'G')
short_len = len(short_path) - 1   # 3
long_path = ['S', 'A', 'C', 'E', 'G']
long_len = len(long_path) - 1     # 4
assert short_path == ['S', 'B', 'D', 'G'] and short_len == 3

OUT = R / 'public' / 'anim' / 'bidirectional-search'
dims = {}


def edge_pts(p1, p2, pad=18):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    return (p1[0] + ux * pad, p1[1] + uy * pad, p2[0] - ux * pad, p2[1] - uy * pad)


def scene_premature_meeting():
    sc = Scene(bi('Why stopping at the first meeting can fail',
                  '为什么第一次相遇就停可能出错'), h=280)

    pos = {
        'S': (44, 108),
        'A': (118, 56),
        'C': (200, 56),
        'E': (282, 56),
        'B': (146, 158),
        'D': (254, 158),
        'G': (356, 108),
    }

    edges = [
        ('SA', 'S', 'A'), ('AC', 'A', 'C'), ('CE', 'C', 'E'), ('EG', 'E', 'G'),
        ('SB', 'S', 'B'), ('BD', 'B', 'D'), ('DG', 'D', 'G'),
    ]
    for eid, u, v in edges:
        x1, y1, x2, y2 = edge_pts(pos[u], pos[v], 18)
        sc.arrow(f'e-{eid}', x1, y1, x2, y2, stroke=DIM, width=2.2, o=0)

    for name, (cx, cy) in pos.items():
        sc.rect(f'n-{name}', cx - 15, cy - 15, 30, 30, fill='#172136', stroke=DIM, sw=2, rx=15, o=0)
        sc.text(f't-{name}', cx, cy + 5, name, size=14, fill=WHITE, weight=700, o=0)

    # Route length labels (kept clear of nodes and edges)
    sc.text('lbl-top', 200, 26, bi(f'top route: {long_len} edges', f'上方路线：{long_len} 条边'),
            size=13, fill=GREY, o=0)
    sc.text('lbl-bot', 200, 192, bi(f'bottom route: {short_len} edges', f'下方路线：{short_len} 条边'),
            size=13, fill=GREY, o=0)

    # Bottom comparison cards
    sc.rect('box-bad', 16, 214, 178, 48, fill='#172136', stroke=RED, sw=1.5, rx=7, o=0)
    sc.text('txt-bad', 105, 243, bi(f'one by one: {long_len} ✗', f'逐点交替：{long_len} ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.rect('box-ok', 206, 214, 178, 48, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('txt-ok', 295, 243, bi(f'full layer: {short_len} ✓', f'完整分层：{short_len} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Show graph and endpoints S, G
    s1 = {f'e-{eid}': {'o': 1} for eid, _, _ in edges}
    for name in pos:
        s1[f'n-{name}'] = {'o': 1}
        s1[f't-{name}'] = {'o': 1}
    s1['n-S'] = {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'}
    s1['n-G'] = {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'}
    s1['lbl-top'] = {'o': 1}
    s1['lbl-bot'] = {'o': 1}
    sc.change(bi(f'Start from S and G on this small example: a {long_len}-edge route on top and a {short_len}-edge route on the bottom.',
                 f'在这个小例子里从 S 和 G 两端出发：上方路线 {long_len} 条边，下方路线 {short_len} 条边。'), s1)

    # Step 2: Expand S forward to A, B and G backward to E, D
    sc.change(bi('One step from S reaches A and B. One step backward from G finds E and D, which point into G.',
                 '从 S 正向走一步到 A 和 B；从 G 倒着走一步，找到指向 G 的 E 和 D。'), {
        'n-S': {'stroke': BLUE, 'fill': '#162840'},
        'n-G': {'stroke': PURPLE, 'fill': '#251c3d'},
        'e-SA': {'stroke': YELLOW, 'sw': 2.6},
        'e-SB': {'stroke': YELLOW, 'sw': 2.6},
        'e-EG': {'stroke': YELLOW, 'sw': 2.6},
        'e-DG': {'stroke': YELLOW, 'sw': 2.6},
        'n-A': {'stroke': YELLOW, 'fill': '#2b2818'},
        'n-B': {'stroke': YELLOW, 'fill': '#2b2818'},
        'n-E': {'stroke': YELLOW, 'fill': '#2b2818'},
        'n-D': {'stroke': YELLOW, 'fill': '#2b2818'},
    })

    # Step 3: Pop A forward to C, then pop E backward to C -> first meeting at C
    sc.change(bi('Now go one node at a time: A leads forward to C, then E leads backward to C. The searches meet.',
                 '若两边每次只走一个点：A 正向走到 C，E 反向也走到 C，两边相遇了。'), {
        'e-SA': {'stroke': BLUE}, 'e-SB': {'stroke': BLUE},
        'e-EG': {'stroke': PURPLE}, 'e-DG': {'stroke': PURPLE},
        'n-A': {'stroke': BLUE, 'fill': '#162840'},
        'n-B': {'stroke': BLUE, 'fill': '#162840'},
        'n-E': {'stroke': PURPLE, 'fill': '#251c3d'},
        'n-D': {'stroke': PURPLE, 'fill': '#251c3d'},
        'e-AC': {'stroke': YELLOW, 'sw': 2.8},
        'e-CE': {'stroke': YELLOW, 'sw': 2.8},
        'n-C': {'stroke': YELLOW, 'fill': '#2b2818'},
    })

    # Step 4: Stopping at first meeting gives wrong length 4
    sc.change(bi(f'Stopping right there returns length {long_len} on top, missing the shorter route because B was never expanded.',
                 f'如果立刻停下，会返回上方长度 {long_len} 的路线，因为还没检查 B 就错过了更短路。'), {
        'e-SA': {'stroke': RED}, 'e-AC': {'stroke': RED}, 'e-CE': {'stroke': RED}, 'e-EG': {'stroke': RED},
        'n-C': {'stroke': RED, 'fill': '#331c20'},
        'lbl-top': {'fill': RED},
        'box-bad': {'o': 1, 'stroke': YELLOW},
        'txt-bad': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Complete full forward layer -> checks B, meets D for length 3
    sc.change(bi(f'Finishing the full forward layer checks B as well, meeting D for the shorter length-{short_len} route.',
                 f'改为扩展完整一层，就会同时检查 B 并与 D 相遇，找到长度 {short_len} 的更短路线。'), {
        'box-bad': {'stroke': RED}, 'txt-bad': {'fill': RED},
        'e-BD': {'stroke': YELLOW, 'sw': 3.0},
        'n-B': {'stroke': YELLOW, 'fill': '#2b2818'},
        'n-D': {'stroke': YELLOW, 'fill': '#2b2818'},
        'box-ok': {'o': 1, 'stroke': YELLOW},
        'txt-ok': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(f'Here the first one-node meeting was not the shortest; finishing the full layer found the {short_len}-edge path.',
                 f'本例中，逐点交替的首次相遇并非最短；走完整层才找到 {short_len} 条边的最短路。'), {
        'e-SB': {'stroke': TEAL, 'sw': 3.0},
        'e-BD': {'stroke': TEAL, 'sw': 3.0},
        'e-DG': {'stroke': TEAL, 'sw': 3.0},
        'n-B': {'stroke': TEAL, 'fill': '#14332d'},
        'n-D': {'stroke': TEAL, 'fill': '#14332d'},
        'lbl-bot': {'fill': TEAL},
        'box-ok': {'stroke': TEAL},
        'txt-ok': {'fill': TEAL},
    })

    return sc


dims['premature-meeting'] = scene_premature_meeting().write(OUT, 'premature-meeting')
print(json.dumps(dims))
