import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('depth-first-search')
graph = ns['graph']
dfs = ns['dfs']

path = dfs(graph, 'S', 'G')
n_edges = len(path) - 1
rev_graph = dict(graph, S=list(reversed(graph['S'])))
short_path = dfs(rev_graph, 'S', 'G')
n_short = len(short_path) - 1
assert path == ['S', 'A', 'B', 'G'] and n_edges == 3
assert short_path == ['S', 'G'] and n_short == 1

OUT = R / 'public' / 'anim' / 'depth-first-search'
dims = {}


def scene_lifo_branch_before_sibling():
    sc = Scene(bi('Follow one path deep before trying the next',
                  '先把一条分支走到底，再试下一条'), h=272)

    # Directed edges of {'S': ['A', 'G'], 'A': ['S', 'B'], 'B': ['G'], 'G': []}
    sc.arrow('e-SA', 82, 51, 176, 51, color=DIM, width=2.2, o=0)
    sc.path('e-AS', 'M 178 36 Q 129 14 80 36', stroke=DIM, width=1.8,
            marker_end=arrow_marker(DIM), o=0)
    sc.arrow('e-AB', 202, 68, 202, 132, color=DIM, width=2.2, o=0)
    sc.arrow('e-BG', 176, 149, 82, 149, color=DIM, width=2.2, o=0)
    sc.arrow('e-SG', 56, 68, 56, 132, color=DIM, width=2, dash='4 3', o=0)

    # Graph vertex pills (square layout: S top-left, A top-right, B bottom-right, G bottom-left)
    sc.rect('n-S', 30, 34, 52, 34, fill='#172136', stroke=BLUE, sw=2, rx=17, o=0)
    sc.rect('n-A', 176, 34, 52, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-B', 176, 132, 52, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)
    sc.rect('n-G', 30, 132, 52, 34, fill='#172136', stroke=DIM, sw=1.8, rx=17, o=0)

    sc.text('t-S', 56, 56, 'S', size=14, color=BLUE, weight=700, o=0)
    sc.text('t-A', 202, 56, 'A', size=14, color=GREY, weight=700, o=0)
    sc.text('t-B', 202, 154, 'B', size=14, color=GREY, weight=700, o=0)
    sc.text('t-G', 56, 154, 'G', size=14, color=GREY, weight=700, o=0)

    # Right path stack tower (grows bottom -> top)
    sc.rect('st-box', 266, 22, 114, 156, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('st-h', 323, 42, bi('Path stack', '当前路径栈'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('s-0', 284, 142, 78, 24, fill='#223252', stroke=BLUE, sw=1.5, rx=5, o=0)
    sc.rect('s-1', 284, 114, 78, 24, fill='#223252', stroke=BLUE, sw=1.5, rx=5, o=0)
    sc.rect('s-2', 284, 86, 78, 24, fill='#223252', stroke=BLUE, sw=1.5, rx=5, o=0)
    sc.rect('s-3', 284, 58, 78, 24, fill='#223252', stroke=TEAL, sw=1.5, rx=5, o=0)

    sc.text('st-0', 323, 159, 'S', size=13, color=WHITE, weight=700, o=0)
    sc.text('st-1', 323, 131, 'A', size=13, color=WHITE, weight=700, o=0)
    sc.text('st-2', 323, 103, 'B', size=13, color=WHITE, weight=700, o=0)
    sc.text('st-3', 323, 75, 'G ✓', size=13, color=TEAL, weight=700, o=0)

    # Status line
    sc.text('t-info', 200, 198,
            bi('From S: A is listed before G',
               '从 S 出发：A 排在 G 前面'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 216, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240,
            bi('Going deep finds a valid route, not the shortest',
               '先把一条路走到底：能找到路，但不一定最短'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Put S onto stack (last in, first out)
    sc.change(bi('Put start S onto a stack (last in, first out) and mark S as seen. From S, corridor A is listed ahead of G.',
                 '把起点 S 放进栈（后进先出）并标为“已见过”。从 S 出发，出口列表里 A 排在 G 前面。'), {
        'e-SA': {'o': 0.55}, 'e-AS': {'o': 0.45}, 'e-AB': {'o': 0.55},
        'e-BG': {'o': 0.55}, 'e-SG': {'o': 0.55},
        'n-S': {'o': 1, 'stroke': YELLOW}, 't-S': {'o': 1, 'fill': YELLOW},
        'n-A': {'o': 1}, 't-A': {'o': 1},
        'n-B': {'o': 1}, 't-B': {'o': 1},
        'n-G': {'o': 1}, 't-G': {'o': 1},
        'st-box': {'o': 1}, 'st-h': {'o': 1},
        's-0': {'o': 1, 'stroke': YELLOW}, 'st-0': {'o': 1, 'fill': YELLOW},
        't-info': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Take first neighbor A, put A on top of S, deferring S -> G
    sc.change(bi('Take the first choice, A, and place it on top of the stack. The direct shortcut S → G stays waiting underneath.',
                 '先选排在前面的 A 叠到栈顶；直接通向目标的 S → G 暂时留在底下等待。'), {
        'n-S': {'stroke': BLUE}, 't-S': {'fill': BLUE},
        's-0': {'stroke': BLUE}, 'st-0': {'fill': WHITE},
        'e-SA': {'o': 1, 'stroke': YELLOW},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        's-1': {'o': 1, 'stroke': YELLOW}, 'st-1': {'o': 1, 'fill': YELLOW},
        't-info': {'text': bi('Put A on top; S → G waits',
                              '把 A 叠到栈顶；S → G 留着等'), 'fill': YELLOW},
    })

    # Step 3: Top of stack is A: skip arrow A -> S, place B on top
    sc.change(bi('Always check the newest item on top (A): its arrow back to S hits a place already seen, so skip it and place B on top.',
                 '接着只看刚放到栈顶的 A：指回 S 的箭头已经见过，直接跳过，继续往前把 B 叠上栈顶。'), {
        'e-SA': {'stroke': BLUE}, 'n-A': {'stroke': BLUE}, 't-A': {'fill': BLUE},
        's-1': {'stroke': BLUE}, 'st-1': {'fill': WHITE},
        'e-AS': {'o': 1, 'stroke': RED},
        'e-AB': {'o': 1, 'stroke': YELLOW},
        'n-B': {'stroke': YELLOW}, 't-B': {'fill': YELLOW},
        's-2': {'o': 1, 'stroke': YELLOW}, 'st-2': {'o': 1, 'fill': YELLOW},
        't-info': {'text': bi('Skip A → S (seen) ✗; add B on top',
                              '跳过已见过的 S ✗；继续叠上 B'), 'fill': YELLOW},
    })

    # Step 4: Top of stack B reaches G -> returns 3-step route S -> A -> B -> G
    sc.change(bi(f'From B on top, the search reaches goal G and returns S → A → B → G ({n_edges} steps), never even checking the {n_short}-step shortcut S → G.',
                 f'从栈顶 B 走到目标 G，返回 {n_edges} 步路线 S → A → B → G，而 {n_short} 步直达的 S → G 还没轮到检查。'), {
        's-2': {'stroke': BLUE}, 'st-2': {'fill': WHITE},
        'e-SA': {'stroke': YELLOW}, 'e-AB': {'stroke': YELLOW}, 'e-BG': {'o': 1, 'stroke': YELLOW},
        'n-S': {'stroke': YELLOW}, 't-S': {'fill': YELLOW},
        'n-A': {'stroke': YELLOW}, 't-A': {'fill': YELLOW},
        'n-B': {'stroke': YELLOW}, 't-B': {'fill': YELLOW},
        'n-G': {'stroke': YELLOW}, 't-G': {'fill': YELLOW},
        's-3': {'o': 1, 'stroke': YELLOW}, 'st-3': {'o': 1, 'fill': YELLOW},
        't-info': {'text': bi(f'Found S → A → B → G ({n_edges} steps vs {n_short}-step shortcut) ✓',
                              f'找到 S → A → B → G（{n_edges} 步，未走 {n_short} 步捷径）✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Following the newest branch first while skipping seen places guarantees finishing a finite map, not finding the shortest route.',
                 '优先沿着最新分支走到底并跳过已见过的地方，能保证在有限地图上走完，但不保证路线最短。'), {
        'e-SA': {'stroke': TEAL}, 'e-AB': {'stroke': TEAL}, 'e-BG': {'stroke': TEAL},
        'n-S': {'stroke': TEAL}, 't-S': {'fill': TEAL},
        'n-A': {'stroke': TEAL}, 't-A': {'fill': TEAL},
        'n-B': {'stroke': TEAL}, 't-B': {'fill': TEAL},
        'n-G': {'stroke': TEAL}, 't-G': {'fill': TEAL},
        's-0': {'stroke': TEAL}, 's-1': {'stroke': TEAL},
        's-2': {'stroke': TEAL}, 's-3': {'stroke': TEAL}, 'st-3': {'fill': TEAL},
        't-info': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['lifo-branch-before-sibling'] = scene_lifo_branch_before_sibling().write(OUT, 'lifo-branch-before-sibling')
print(json.dumps(dims))
