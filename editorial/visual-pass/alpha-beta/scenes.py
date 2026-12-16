import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('alpha-beta')
TREE = ns['TREE']
alpha_beta = ns['alpha_beta']

res = alpha_beta(TREE, 2)
root_val = res['value']                              # 5
evals = res['evaluations']                           # 5
total_leaves = sum(len(b) for b in TREE)             # 9
skipped = total_leaves - evals                       # 4

a_val = min(TREE[0])                                 # 5
b_first = TREE[1][0]                                 # 5
b_true = min(TREE[1])                                # -9
c_first = TREE[2][0]                                 # 4

OUT = R / 'public' / 'anim' / 'alpha-beta'
dims = {}


def scene_pruning_refuted_replies():
    sc = Scene(bi('Skipping replies that cannot beat your best',
                  '跳过无法改变决策的对手应对'), h=304)

    g_centers = [73, 199, 325]
    leaf_xs = [[17, 56, 95], [143, 182, 221], [269, 308, 347]]
    names = ['A', 'B', 'C']

    # Tree edges (drawn before all boxes)
    for gi, gc in enumerate(g_centers):
        sc.line(f're-{gi}', 200, 50, gc, 92, color=GREY, width=2.0, o=0)
        for li, lx in enumerate(leaf_xs[gi]):
            sc.line(f'le-{gi}-{li}', gc, 124, lx + 17, 168, color=GREY, width=1.8, o=0)

    # Root box (MAX: your turn, wants highest)
    sc.rect('root-b', 124, 18, 152, 32, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.text('root-t', 200, 18 + 16 + 5,
            bi('your turn (high)', '己方选最大'),
            size=13, color=BLUE, weight=700, o=0)

    # Three opponent MIN boxes (opponent picks lowest reply)
    for gi, (gc, nm) in enumerate(zip(g_centers, names)):
        sc.rect(f'm-b{gi}', gc - 46, 92, 92, 32, fill='#172136', stroke=GREY, sw=1.6, rx=7, o=0)
        sc.text(f'm-t{gi}', gc, 92 + 16 + 5, nm, size=13, color=WHITE, weight=700, o=0)

    # Nine leaf outcome boxes
    for gi in range(3):
        for li in range(3):
            lx = leaf_xs[gi][li]
            v = TREE[gi][li]
            sc.rect(f'lf-b-{gi}-{li}', lx, 168, 34, 30,
                    fill='#172136', stroke=DIM, sw=1.5, rx=5, o=0)
            sc.text(f'lf-t-{gi}-{li}', lx + 17, 168 + 15 + 5,
                    f'{v}', size=13, color=GREY, weight=700, o=0)

    # Skip callouts under B and C's skipped pairs
    sc.text('skip-b', 218, 218, bi('✕ skip 2', '✕ 跳过 2 个'),
            size=13, color=RED, weight=700, o=0)
    sc.text('skip-c', 344, 218, bi('✕ skip 2', '✕ 跳过 2 个'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 250 + 18 + 5,
            bi(f'Read {evals} of {total_leaves} leaves: exact best move A = {root_val}',
               f'{total_leaves} 个终局只读 {evals} 个：精确选出最优走法 A = {root_val}'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Evaluate all 3 replies of A (5, 8, 7) -> opponent picks smallest 5 -> floor >= 5
    s1 = {
        'root-b': {'o': 1, 'stroke': YELLOW},
        'root-t': {'o': 1, 'fill': YELLOW, 'text': bi(f'best so far: ≥ {a_val}', f'当前保底：≥ {a_val}')},
        're-0': {'o': 1, 'stroke': YELLOW}, 're-1': {'o': 1}, 're-2': {'o': 1},
        'm-b0': {'o': 1, 'stroke': YELLOW},
        'm-t0': {'o': 1, 'fill': YELLOW, 'text': f'A = {a_val}'},
        'm-b1': {'o': 1}, 'm-t1': {'o': 1},
        'm-b2': {'o': 1}, 'm-t2': {'o': 1},
    }
    for li in range(3):
        s1[f'le-0-{li}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lf-b-0-{li}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lf-t-0-{li}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Under move A, the opponent picks the lowest of ({TREE[0][0]}, {TREE[0][1]}, {TREE[0][2]}), giving you a guaranteed {a_val}.',
                 f'走法 A 下，对手从 ({TREE[0][0]}, {TREE[0][1]}, {TREE[0][2]}) 中选最小值，为你建立保底分 {a_val}。'), s1)

    # Step 2: Check B's first reply = 5 -> B is at most 5, cannot beat A's 5
    s2 = {
        'root-b': {'stroke': BLUE}, 'root-t': {'fill': BLUE},
        're-0': {'stroke': BLUE}, 'm-b0': {'stroke': BLUE}, 'm-t0': {'fill': BLUE},
        're-1': {'stroke': YELLOW},
        'm-b1': {'stroke': YELLOW}, 'm-t1': {'fill': YELLOW, 'text': f'B ≤ {b_first}'},
        'le-1-0': {'o': 1, 'stroke': YELLOW},
        'lf-b-1-0': {'o': 1, 'stroke': YELLOW}, 'lf-t-1-0': {'o': 1, 'fill': YELLOW},
    }
    for li in range(3):
        s2[f'le-0-{li}'] = {'stroke': BLUE}
        s2[f'lf-b-0-{li}'] = {'stroke': BLUE}
        s2[f'lf-t-0-{li}'] = {'fill': BLUE}
    sc.change(bi(f'Move B\'s first reply is {b_first}. Because the opponent picks the smallest reply, B can be worth at most {b_first}.',
                 f'走法 B 的第一个应对为 {b_first}；对手选最小值，因此 B 的得分至多为 {b_first}。'), s2)

    # Step 3: Skip B's remaining two replies (-9 and 6)
    sc.change(bi(f'Since B cannot beat A\'s {a_val}, skip its other two replies (including {b_true}) and keep A.',
                 f'既然 B 无法超过 A 的 {a_val}，直接跳过后面两个应对（含 {b_true}），继续保留 A。'), {
        're-1': {'stroke': GREY}, 'm-b1': {'stroke': GREY}, 'm-t1': {'fill': GREY},
        'le-1-0': {'stroke': BLUE}, 'lf-b-1-0': {'stroke': BLUE}, 'lf-t-1-0': {'fill': BLUE},
        'le-1-1': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        'le-1-2': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        'lf-b-1-1': {'o': 1, 'stroke': YELLOW, 'dash': '3 3'},
        'lf-t-1-1': {'o': 1, 'fill': YELLOW},
        'lf-b-1-2': {'o': 1, 'stroke': YELLOW, 'dash': '3 3'},
        'lf-t-1-2': {'o': 1, 'fill': YELLOW},
        'skip-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Check C's first reply = 4 < 5 -> skip C's remaining two replies (10, 2)
    sc.change(bi(f'Move C\'s first reply is {c_first}, already below {a_val}, so its remaining two replies are skipped right away.',
                 f'走法 C 的第一个应对为 {c_first}，已低于 {a_val}，其余两个应对也立刻跳过。'), {
        'le-1-1': {'stroke': RED}, 'le-1-2': {'stroke': RED},
        'lf-b-1-1': {'stroke': RED}, 'lf-t-1-1': {'fill': RED},
        'lf-b-1-2': {'stroke': RED}, 'lf-t-1-2': {'fill': RED},
        'skip-b': {'fill': RED},
        're-2': {'stroke': YELLOW},
        'm-b2': {'stroke': YELLOW}, 'm-t2': {'fill': YELLOW, 'text': f'C ≤ {c_first}'},
        'le-2-0': {'o': 1, 'stroke': YELLOW},
        'lf-b-2-0': {'o': 1, 'stroke': YELLOW}, 'lf-t-2-0': {'o': 1, 'fill': YELLOW},
        'le-2-1': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        'le-2-2': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        'lf-b-2-1': {'o': 1, 'stroke': YELLOW, 'dash': '3 3'}, 'lf-t-2-1': {'o': 1, 'fill': YELLOW},
        'lf-b-2-2': {'o': 1, 'stroke': YELLOW, 'dash': '3 3'}, 'lf-t-2-2': {'o': 1, 'fill': YELLOW},
        'skip-c': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Exact root decision A = 5 using 5 of 9 leaves
    sc.change(bi(f'You choose move A for {root_val} after reading only {evals} of the {total_leaves} outcomes ({skipped} skipped).',
                 f'在 {total_leaves} 个终局中仅读取 {evals} 个（跳过 {skipped} 个），即可确定选 A 得 {root_val}。'), {
        're-2': {'stroke': GREY}, 'm-b2': {'stroke': GREY}, 'm-t2': {'fill': GREY},
        'le-2-0': {'stroke': BLUE}, 'lf-b-2-0': {'stroke': BLUE}, 'lf-t-2-0': {'fill': BLUE},
        'le-2-1': {'stroke': RED}, 'le-2-2': {'stroke': RED},
        'lf-b-2-1': {'stroke': RED}, 'lf-t-2-1': {'fill': RED},
        'lf-b-2-2': {'stroke': RED}, 'lf-t-2-2': {'fill': RED},
        'skip-c': {'fill': RED},
        'root-b': {'stroke': YELLOW},
        'root-t': {'fill': YELLOW, 'text': bi(f'✓ choose A = {root_val}', f'✓ 选 A = {root_val}')},
        're-0': {'stroke': YELLOW, 'width': 2.8},
        'm-b0': {'stroke': YELLOW},
        'm-t0': {'fill': YELLOW, 'text': f'✓ A = {a_val}'},
    })

    # Step 6: Takeaway
    sc.change(bi('In this small tree, once one reply shows a move cannot beat your current best, skipping the rest saves work and keeps the answer.',
                 '一旦某个应对证明该走法无法超过当前最好选择，跳过其余应对既省算力又不改结果。'), {
        'root-b': {'stroke': TEAL}, 'root-t': {'fill': TEAL},
        're-0': {'stroke': TEAL}, 'm-b0': {'stroke': TEAL}, 'm-t0': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['pruning-refuted-replies'] = scene_pruning_refuted_replies().write(OUT, 'pruning-refuted-replies')
print(json.dumps(dims))
