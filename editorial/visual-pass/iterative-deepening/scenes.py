import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('iterative-deepening')
graph = ns['graph']
status = ns['status']
path = ns['path']
trace = ns['trace']

(l0, v0, s0), (l1, v1, s1), (l2, v2, s2) = trace
v_tot = v0 + v1 + v2
n_edges = len(path) - 1
d_long = 3
assert status == 'found' and path == ['S', 'X', 'G']
assert (v0, v1, v2, v_tot, n_edges) == (1, 3, 5, 9, 2)

OUT = R / 'public' / 'anim' / 'iterative-deepening'
dims = {}


def scene_depth_fence_and_active_path():
    sc = Scene(bi('Search shallow first, then allow one more step',
                  '先浅搜，重来一次，再多走一步'), h=276)

    # Unfolded search tree edges for {'S': ['A', 'X'], 'A': ['X'], 'X': ['G'], 'G': []}
    sc.arrow('e-SA', 124, 46, 90, 64, color=DIM, width=2, o=0)
    sc.arrow('e-SX', 152, 46, 186, 64, color=DIM, width=2, o=0)
    sc.arrow('e-AX', 80, 92, 80, 110, color=DIM, width=2, o=0)
    sc.arrow('e-XG2', 196, 92, 196, 110, color=DIM, width=2, o=0)
    sc.arrow('e-XG3', 80, 138, 80, 158, color=DIM, width=1.8, dash='3 3', o=0)

    # Movable horizontal depth-limit fence
    sc.line('fence', 24, 54, 244, 54, color=RED, width=2.2, dash='5 4', o=0)

    # Tree node pills (depth 0: S; depth 1: A, X; depth 2: X, G; depth 3: G)
    sc.rect('n-S', 114, 18, 48, 28, fill='#172136', stroke=BLUE, sw=2, rx=14, o=0)
    sc.rect('n-A', 56, 64, 48, 28, fill='#172136', stroke=DIM, sw=1.8, rx=14, o=0)
    sc.rect('n-X1', 172, 64, 48, 28, fill='#172136', stroke=DIM, sw=1.8, rx=14, o=0)
    sc.rect('n-X2', 56, 110, 48, 28, fill='#172136', stroke=DIM, sw=1.8, rx=14, o=0)
    sc.rect('n-G2', 172, 110, 48, 28, fill='#172136', stroke=DIM, sw=1.8, rx=14, o=0)
    sc.rect('n-G3', 56, 158, 48, 28, fill='#172136', stroke=DIM, sw=1.5, dash='3 3', rx=14, o=0)

    sc.text('t-S', 138, 37, 'S', size=13, color=BLUE, weight=700, o=0)
    sc.text('t-A', 80, 83, 'A', size=13, color=GREY, weight=700, o=0)
    sc.text('t-X1', 196, 83, 'X', size=13, color=GREY, weight=700, o=0)
    sc.text('t-X2', 80, 129, 'X ✗', size=13, color=GREY, weight=700, o=0)
    sc.text('t-G2', 196, 129, 'G ✓', size=13, color=GREY, weight=700, o=0)
    sc.text('t-G3', 80, 177, 'G', size=13, color=GREY, weight=600, o=0)

    # Right pass-counter card
    sc.rect('card', 250, 22, 134, 164, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('ch', 317, 44, bi('Visits per pass', '每轮访问次数'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('p0', 317, 74, bi(f'limit {l0}: {v0} visit', f'限 {l0} 步：{v0} 次'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('p1', 317, 104, bi(f'limit {l1}: {v1} visits', f'限 {l1} 步：{v1} 次'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('p2', 317, 134, bi(f'limit {l2}: {v2} found ✓', f'限 {l2} 步：{v2} 次命中 ✓'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('pt', 317, 166, bi(f'total: {v_tot} visits', f'合计：{v_tot} 次访问'),
            size=13, color=PURPLE, weight=700, o=0)

    # Status line
    sc.text('t-st', 200, 205,
            bi(f'Step limit {l0}: stop below S',
               f'限走 {l0} 步：在 S 下方挡住'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 222, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246,
            bi('One step deeper each pass; block only loops',
               '每轮多放宽一步；只挡当前路线上的回头路'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Limit = 0 -> visit S (1 visit), cutoff
    sc.change(bi(f'To reach G from S, start with a {l0}-step limit. We check only S ({v0} visit); the yellow fence blocks its neighbors, so we must look deeper.',
                 f'要从 S 走到 G，先试最多走 {l0} 步。只看了 S（{v0} 次），黄色虚线挡住了后续路线，说明还要往深处找。'), {
        'fence': {'o': 1, 'stroke': YELLOW},
        'n-S': {'o': 1, 'stroke': YELLOW}, 't-S': {'o': 1, 'fill': YELLOW},
        'e-SA': {'o': 0.45}, 'e-SX': {'o': 0.45},
        'n-A': {'o': 0.45}, 't-A': {'o': 0.55},
        'n-X1': {'o': 0.45}, 't-X1': {'o': 0.55},
        'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW},
        't-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Limit = 1 -> fence drops to depth 1, visits S, A, X (3 visits), cutoff
    sc.change(bi(f'Allow {l1} step and restart from S. We visit S, A, and X ({v1} visits), still hit the fence before G, and know no {l1}-step answer exists.',
                 f'放宽到 {l1} 步并从 S 重来。依次走过 S、A、X（{v1} 次）仍被护栏挡住，排除了 {l1} 步以内的解。'), {
        'p0': {'fill': BLUE},
        'fence': {'y1': 100, 'y2': 100, 'stroke': YELLOW},
        'n-S': {'stroke': BLUE}, 't-S': {'fill': BLUE},
        'e-SA': {'o': 1, 'stroke': YELLOW}, 'e-SX': {'o': 1, 'stroke': YELLOW},
        'n-A': {'o': 1, 'stroke': YELLOW}, 't-A': {'o': 1, 'fill': YELLOW},
        'n-X1': {'o': 1, 'stroke': YELLOW}, 't-X1': {'o': 1, 'fill': YELLOW},
        'p1': {'o': 1, 'fill': YELLOW},
        't-st': {'text': bi(f'Step limit {l1}: restart, stop after A and X',
                            f'限走 {l1} 步：重来，在 A、X 下方挡住'), 'fill': YELLOW},
    })

    # Step 3: Limit = 2 (left branch S -> A -> X cut off at depth 2, backtracks and frees X)
    sc.change(bi(f'Allow {l2} steps. Going S → A → X uses up all {l2} steps at X before G. As we back up, we unmark X so a shorter route can still try it.',
                 f'放宽到 {l2} 步。先走 S → A → X 会在 X 用完 {l2} 步而够不到 G；回退时取消 X 的标记，留给更短路线重试。'), {
        'p1': {'fill': BLUE},
        'e-SX': {'stroke': GREY}, 'n-X1': {'stroke': DIM}, 't-X1': {'fill': GREY},
        'fence': {'y1': 146, 'y2': 146, 'stroke': RED},
        'e-SA': {'stroke': BLUE}, 'n-A': {'stroke': BLUE}, 't-A': {'fill': BLUE},
        'e-AX': {'o': 1, 'stroke': YELLOW},
        'n-X2': {'o': 1, 'stroke': YELLOW}, 't-X2': {'o': 1, 'fill': YELLOW},
        'e-XG3': {'o': 0.55}, 'n-G3': {'o': 0.55}, 't-G3': {'o': 0.65},
        't-st': {'text': bi('S → A → X hits limit 2; backing up frees X',
                            'S → A → X 走满 2 步；回退后释放 X'), 'fill': YELLOW},
    })

    # Step 4: Revisit X via S -> X with 1 step left -> reaches G at depth 2 (5 visits, total 9)
    sc.change(bi(f'Going directly S → X reaches X with 1 step to spare and finds G! All three passes took {v_tot} visits in total to find this {n_edges}-step path.',
                 f'改走 S → X 到 X 时还剩 1 步，顺利到达 G！三轮一共访问 {v_tot} 次，找到这条最短的 {n_edges} 步路线。'), {
        'e-AX': {'stroke': RED}, 'n-X2': {'stroke': RED}, 't-X2': {'fill': RED},
        'n-S': {'stroke': YELLOW}, 't-S': {'fill': YELLOW},
        'e-SX': {'stroke': YELLOW},
        'n-X1': {'stroke': YELLOW}, 't-X1': {'fill': YELLOW},
        'e-XG2': {'o': 1, 'stroke': YELLOW},
        'n-G2': {'o': 1, 'stroke': YELLOW}, 't-G2': {'o': 1, 'fill': YELLOW},
        'p2': {'o': 1, 'fill': YELLOW}, 'pt': {'o': 1, 'fill': YELLOW},
        't-st': {'text': bi(f'Shortest route found: S → X → G ({n_edges} steps) ✓',
                            f'找到最短路线：S → X → G（{n_edges} 步）✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Going one step deeper per pass finds a fewest-step path with little memory, provided we only block loops on the current route.',
                 '每轮从头多走一步，既省内存又能找到步数最少的解——前提是只防当前路线兜圈，别把更短的重访也堵死。'), {
        'n-S': {'stroke': TEAL}, 't-S': {'fill': TEAL},
        'e-SX': {'stroke': TEAL},
        'n-X1': {'stroke': TEAL}, 't-X1': {'fill': TEAL},
        'e-XG2': {'stroke': TEAL},
        'n-G2': {'stroke': TEAL}, 't-G2': {'fill': TEAL},
        'p2': {'fill': TEAL}, 'pt': {'fill': PURPLE},
        't-st': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['depth-fence-and-active-path'] = scene_depth_fence_and_active_path().write(OUT, 'depth-fence-and-active-path')
print(json.dumps(dims))
