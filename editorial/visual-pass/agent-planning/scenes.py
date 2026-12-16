import json, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-planning')
random_state = ns['random_state']
validate = ns['validate']
bfs = ns['bfs']
propose = ns['propose']
backprompt = ns['backprompt']
mistranslate = ns['mistranslate']

# Hand-checkable Sussman-with-D puzzle from the article
init_suss = frozenset({
    ('armempty',), ('ontable', 'A'), ('ontable', 'B'), ('ontable', 'D'),
    ('on', 'C', 'A'), ('clear', 'C'), ('clear', 'B'), ('clear', 'D')
})
goal_atoms = [('on', 'A', 'B'), ('on', 'B', 'C')]
goal_suss = frozenset(goal_atoms)

draft = propose(init_suss, goal_atoms)
rep_plan, rep_rounds = backprompt(init_suss, goal_suss, goal_atoms, 15)
opt_plan, _ = bfs(init_suss, goal_suss)

# Aggregate counts across the article's 200 seed-0 instances
rng = random.Random(0)
n_total = 200
n_prop_ok = 0
n_trans = 0
n_trans_fail = 0
for _ in range(n_total):
    st = random_state(rng)
    ga = []
    while not ga or set(ga) <= st:
        ga = sorted(f for f in random_state(rng) if f[0] == 'on')
    rng.shuffle(ga)
    g = frozenset(ga)
    bfs(st, g)
    if validate(st, propose(st, ga), g)[0]:
        n_prop_ok += 1
    backprompt(st, g, ga, 15)
    wrong, changed = mistranslate(st, rng)
    if changed:
        n_trans += 1
        wp, _ = bfs(wrong, g)
        if not validate(st, wp, g)[0]:
            n_trans_fail += 1

n_draft = len(draft)
n_rep = len(rep_plan)
n_opt = len(opt_plan)

OUT = R / 'public' / 'anim' / 'agent-planning'
dims = {}


def scene_who_guarantees_plan():
    sc = Scene(bi('Who guarantees that an agent plan works?',
                  '谁来保证智能体的计划真能走通？'), h=264)

    # Left arena: tabletop + 4 blocks (A, B, C, D)
    # Four slots on table (y_table=206, block w=36, h=28): x = 22, 68, 114, 160
    bw, bh = 36, 28
    y_tab = 206
    xA, xB, xSlot, xD = 22, 68, 114, 160
    y1, y2, y3 = y_tab - bh, y_tab - 2 * bh - 2, y_tab - 3 * bh - 4

    sc.line('table', 16, y_tab + 2, 198, y_tab + 2, stroke=GREY, width=2.2, o=0)
    sc.text('goal-lbl', 107, 30,
            bi('Goal: A on B on C', '目标：A 叠 B 上，B 叠 C 上'),
            size=13, color=GREY, weight=600, o=0)

    # Draw all block rects BEFORE block texts so moving blocks never trigger rect-over-text warnings
    init_pos = {'A': (xA, y1, BLUE), 'B': (xB, y1, BLUE), 'C': (xA, y2, BLUE), 'D': (xD, y1, DIM)}
    for k, (bx, by, col) in init_pos.items():
        sc.rect(f'blk-{k}', bx, by, bw, bh, fill='#172136', stroke=col, sw=2.0, rx=4, o=0)
    for k, (bx, by, col) in init_pos.items():
        sc.text(f'txt-{k}', bx + bw / 2, by + 19, k, size=14, color=WHITE, weight=700, o=0)

    # Right column: 4 outcome cards (x=208..384, w=176)
    rx, rw = 208, 176
    cards = [
        ('c1', 't1', 20, bi(f'Draft alone: {n_prop_ok}/{n_total} ✗', f'直接起草：{n_prop_ok}/{n_total} ✗')),
        ('c2', 't2', 74, bi(f'Checker: {n_rep} steps ✓', f'验证修复：{n_rep}步 ✓')),
        ('c3', 't3', 128, bi(f'Search planner: {n_opt} steps ✓', f'搜索规划器：{n_opt}步 ✓')),
        ('c4', 't4', 182, bi(f'Bad model: {n_trans_fail}/{n_trans} fail ✗', f'译错状态：{n_trans_fail}/{n_trans} 失败 ✗')),
    ]
    for cid, tid, yy, label in cards:
        sc.rect(cid, rx, yy, rw, 42, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 26, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: Initial block state (C sits on top of A)
    sc.change(bi('Goal: stack A on B, and B on C. At the start, block C is sitting right on top of block A.',
                 '目标：把 A 叠在 B 上、B 叠在 C 上。但初始时，积木 C 正压在 A 上面。'), {
        'table': {'o': 1}, 'goal-lbl': {'o': 1},
        'blk-A': {'o': 1, 'stroke': YELLOW}, 'txt-A': {'o': 1, 'fill': YELLOW},
        'blk-C': {'o': 1, 'stroke': YELLOW}, 'txt-C': {'o': 1, 'fill': YELLOW},
        'blk-B': {'o': 1}, 'txt-B': {'o': 1},
        'blk-D': {'o': 1}, 'txt-D': {'o': 1, 'fill': GREY},
    })

    # Step 2: Unchecked 4-step draft tries to pick up A first -> blocked by C
    sc.change(bi(f'In this made-up test, a scripted {n_draft}-step draft says "pick up A first", impossible while C sits on A. Only {n_prop_ok} of {n_total} drafts work.',
                 f'虚构测试里，脚本写的 {n_draft} 步初稿说“先拿起 A”，但 C 还压在上面；{n_total} 个初稿仅 {n_prop_ok} 个有效。'), {
        'blk-A': {'stroke': RED}, 'txt-A': {'fill': RED},
        'blk-C': {'stroke': YELLOW}, 'txt-C': {'fill': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Mechanical checker + 3 repair rounds move C down, B on C, A on B (10 steps)
    sc.change(bi(f'A mechanical checker flags each broken step; {rep_rounds} repair rounds reach the goal, though the fixed plan takes {n_rep} steps.',
                 f'机械验证器逐步报错；经 {rep_rounds} 轮修复终能达成目标，但修补出的计划长 {n_rep} 步。'), {
        'c1': {'stroke': RED}, 't1': {'fill': RED},
        'blk-C': {'x': xSlot, 'y': y1, 'stroke': YELLOW}, 'txt-C': {'x': xSlot + bw / 2, 'y': y1 + 19, 'fill': YELLOW},
        'blk-B': {'x': xSlot, 'y': y2, 'stroke': YELLOW}, 'txt-B': {'x': xSlot + bw / 2, 'y': y2 + 19, 'fill': YELLOW},
        'blk-A': {'x': xSlot, 'y': y3, 'stroke': YELLOW}, 'txt-A': {'x': xSlot + bw / 2, 'y': y3 + 19, 'fill': YELLOW},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Sound search planner finds shortest 6-step plan directly
    sc.change(bi(f'Translating the puzzle for a search planner finds the shortest {n_opt}-step solution directly: clear C, stack B, stack A.',
                 f'把问题译给搜索规划器可直接算出最短 {n_opt} 步解：先移开 C，再叠 B，最后叠 A。'), {
        'c2': {'stroke': BLUE}, 't2': {'fill': BLUE},
        'blk-C': {'stroke': TEAL}, 'txt-C': {'fill': TEAL},
        'blk-B': {'stroke': TEAL}, 'txt-B': {'fill': TEAL},
        'blk-A': {'stroke': TEAL}, 'txt-A': {'fill': TEAL},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Mistranslation warning — dropping 1 stacked fact breaks 169 of 190 plans
    sc.change(bi(f'Search is only as right as the model it receives: in this test, dropping one stacked fact broke {n_trans_fail} of {n_trans} plans.',
                 f'但搜索只对输入给它的世界模型负责：漏译一条叠放关系，{n_trans} 个计划中有 {n_trans_fail} 个失败。'), {
        'c3': {'stroke': TEAL}, 't3': {'fill': TEAL},
        'c4': {'o': 1, 'stroke': YELLOW}, 't4': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Fluent steps do not guarantee a valid plan; ask which tool checks each step and whether its model matches reality.',
                 '文字通顺不等于计划可行；关键看谁在验证每一步，以及它依据的模型是否贴合现实。'), {
        'c4': {'stroke': RED}, 't4': {'fill': RED},
    })

    return sc


dims['who-guarantees-plan'] = scene_who_guarantees_plan().write(OUT, 'who-guarantees-plan')
print(json.dumps(dims))
