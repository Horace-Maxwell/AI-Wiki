import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('agent-architectures')
MAPS = ns['MAPS']
ORDER = ns['ORDER']
LIMIT = ns['LIMIT']
parse = ns['parse']
step_fn = ns['step']
bfs = ns['bfs']
greedy_move = ns['greedy_move']
obstacle = ns['obstacle']
run = ns['run']


def trace_episode(arch, name, seed):
    walls, start, goal = parse(MAPS[name])
    appear, block = obstacle(name, seed)
    belief, cell, plan = set(walls), start, None
    cells = [start]
    for t in range(LIMIT):
        actual = walls | ({block} if t >= appear else set())
        if cell == goal:
            break
        if arch == 'reactive':
            move = greedy_move(cell, goal)
            if step_fn(cell, move) in actual:
                move = next((m for m in ORDER if step_fn(cell, m) not in actual), None)
        else:
            if arch != 'plan-once':
                belief |= {step_fn(cell, m) for m in ORDER if step_fn(cell, m) in actual}
            stale = plan is None or (arch == 'monitor-replan' and step_fn(cell, plan[0]) in belief)
            if arch == 'replan-every-step' or stale:
                plan, _ = bfs(belief, cell, goal)
            move = plan.pop(0)
        nxt = step_fn(cell, move)
        cells.append(nxt)
        if nxt in actual:
            break
        cell = nxt
    return cells


# Pick the first pocket-map seed where the surprise obstacle lands on row 1 of the initial top route
seed = next(
    s for s in range(200)
    if run('plan-once', 'pocket', s)['outcome'] == 'collision'
    and obstacle('pocket', s)[1][0] == 1
)
walls, start, goal = parse(MAPS['pocket'])
appear, obs_cell = obstacle('pocket', seed)
init_moves, init_exp = bfs(walls, start, goal)
init_cells = [start]
for mv in init_moves:
    init_cells.append(step_fn(init_cells[-1], mv))

r_once = run('plan-once', 'pocket', seed)
r_reac = run('reactive', 'pocket', seed)
r_mon = run('monitor-replan', 'pocket', seed)
r_every = run('replan-every-step', 'pocket', seed)

cells_once = trace_episode('plan-once', 'pocket', seed)
cells_reac = trace_episode('reactive', 'pocket', seed)
cells_mon = trace_episode('monitor-replan', 'pocket', seed)
cells_every = trace_episode('replan-every-step', 'pocket', seed)
assert cells_mon == cells_every

OUT = R / 'public' / 'anim' / 'agent-architectures'
dims = {}


def scene_four_controllers():
    sc = Scene(bi('How four robot designs handle a surprise',
                  '四种接线方式如何应对突发障碍'), h=272)

    # Interior of pocket map is rows 1..7, cols 1..9 (7x9 cells)
    cs = 20
    x0, y0 = 18, 24
    rw, rh = 9 * cs, 7 * cs

    def cx(c):
        return x0 + (c - 0.5) * cs

    def cy(r):
        return y0 + (r - 0.5) * cs

    def cpts(seq, dx=0, dy=0):
        return [(cx(c) + dx, cy(r) + dy) for r, c in seq]

    # Room & inner U-shaped wall
    sc.rect('room', x0, y0, rw, rh, fill='#141d30', stroke=DIM, sw=1.8, rx=6, o=0)
    inner_walls = sorted((r, c) for r, c in walls if 1 <= r <= 7 and 1 <= c <= 9)
    for idx, (r, c) in enumerate(inner_walls):
        sc.rect(f'w-{idx}', x0 + (c - 1) * cs + 1, y0 + (r - 1) * cs + 1,
                cs - 2, cs - 2, fill='#2b3954', rx=3, o=0)

    # Start & Goal markers
    sc.circle('start-dot', cx(start[1]), cy(start[0]), 5.5, fill=BLUE, o=0)
    sc.circle('goal-dot', cx(goal[1]), cy(goal[0]), 5.5, fill=TEAL, o=0)

    # Initial planned route (grey/yellow)
    sc.polyline('p-init', cpts(init_cells), color=YELLOW, sw=2.4, dash='4 3', o=0)

    # Surprise obstacle on row 1
    ox = x0 + (obs_cell[1] - 1) * cs + 2
    oy = y0 + (obs_cell[0] - 1) * cs + 2
    sc.rect('obs', ox, oy, cs - 4, cs - 4, fill=YELLOW, rx=3, o=0)

    # Paths for plan-once, reactive (first 10 steps show entry + oscillation), and monitor-replan
    sc.polyline('p-once', cpts(cells_once, dy=-3), color=YELLOW, sw=2.6, o=0)
    sc.polyline('p-reac', cpts(cells_reac[:10]), color=YELLOW, sw=2.6, o=0)
    sc.polyline('p-mon', cpts(cells_mon, dy=3), color=YELLOW, sw=2.6, o=0)

    # Right-hand status cards (x=212..384, w=172)
    rx_card, rw_card = 212, 172
    rows_meta = [
        ('c1', 't1', 20, bi('Plan once: crash ✗', '一次规划：碰撞 ✗')),
        ('c2', 't2', 62, bi(f'Reactive: loop ({LIMIT}) ✗', f'纯反应：打转 ({LIMIT}步) ✗')),
        ('c3', 't3', 104, bi(f'Monitor: {r_mon["plans"]} plans ✓', f'监控重算：{r_mon["plans"]}次规划 ✓')),
        ('c4', 't4', 146, bi(f'Every step: {r_every["plans"]} plans ✓', f'每步重算：{r_every["plans"]}次规划 ✓')),
    ]
    for cid, tid, yy, label in rows_meta:
        sc.rect(cid, rx_card, yy, rw_card, 32, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
        sc.text(tid, rx_card + rw_card / 2, yy + 21, label, size=13, color=WHITE, weight=600, o=0)

    # Bottom search-work comparison bars (cells checked by planner)
    bx, max_bw = 122, 196
    bw_mon = max(10, round(max_bw * r_mon['expansions'] / r_every['expansions']))
    bw_every = max_bw

    sc.text('bl-mon', 114, 214, bi('Monitored', '监控重算'), size=13, color=TEAL, anchor='end', o=0)
    sc.rect('bb-mon', bx, 202, bw_mon, 15, fill=TEAL, rx=3, o=0)
    sc.text('bv-mon', bx + bw_mon + 8, 214,
            bi(f'{r_mon["expansions"]} cells', f'{r_mon["expansions"]} 格'),
            size=13, color=TEAL, anchor='start', weight=600, o=0)

    sc.text('bl-ev', 114, 244, bi('Every step', '每步重算'), size=13, color=YELLOW, anchor='end', o=0)
    sc.rect('bb-ev', bx, 232, bw_every, 15, fill=YELLOW, rx=3, o=0)
    sc.text('bv-ev', bx + bw_every + 8, 244,
            bi(f'{r_every["expansions"]} cells', f'{r_every["expansions"]} 格'),
            size=13, color=YELLOW, anchor='start', weight=600, o=0)

    # Step 1: Room + U-wall + initial 14-step route over the top
    s1 = {'room': {'o': 1}, 'start-dot': {'o': 1}, 'goal-dot': {'o': 1}, 'p-init': {'o': 1, 'stroke': YELLOW}}
    for idx in range(len(inner_walls)):
        s1[f'w-{idx}'] = {'o': 1}
    sc.change(bi(f'To reach the goal behind a U-shaped wall, an initial search finds a {len(init_moves)}-step path over the top.',
                 f'目标在 U 形墙后，初始搜索先算出一条从上方绕行的 {len(init_moves)} 步路线。'), s1)

    # Step 2: Surprise obstacle appears; plan-once crashes into it
    sc.change(bi('A new obstacle blocks the corridor. Planning once and never looking again drives straight into it.',
                 '走廊里突然出现障碍。只规划一次、不再观察的设计会直接撞上去。'), {
        'p-init': {'stroke': DIM, 'o': 0.55},
        'obs': {'o': 1, 'fill': YELLOW},
        'p-once': {'o': 1, 'stroke': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW},
        't1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Memoryless reactive controller bounces inside the U-shaped pocket until 40 steps
    sc.change(bi(f'A memoryless reactive robot avoids crashes, but gets trapped bouncing inside the wall for all {LIMIT} steps.',
                 f'无记忆的纯反应机器人不会撞墙，却在口袋墙里来回打转直到 {LIMIT} 步超时。'), {
        'obs': {'fill': RED},
        'p-once': {'stroke': RED, 'o': 0.55},
        'c1': {'stroke': RED}, 't1': {'fill': RED},
        'p-reac': {'o': 1, 'stroke': YELLOW},
        'c2': {'o': 1, 'stroke': YELLOW},
        't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Monitor-replan spots obstacle 1 cell ahead, replans once around the bottom
    sc.change(bi(f'Checking one step ahead spots the block in time, triggering one new plan ({r_mon["plans"]} total) to detour below.',
                 f'每步检查前方一格能及时发现障碍，仅重算一次（共 {r_mon["plans"]} 次规划）就从下方绕达目标。'), {
        'p-reac': {'stroke': RED, 'o': 0.45},
        'c2': {'stroke': RED}, 't2': {'fill': RED},
        'p-mon': {'o': 1, 'stroke': YELLOW},
        'c3': {'o': 1, 'stroke': YELLOW},
        't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Compare search work of replan-every-step vs monitor-replan
    sc.change(bi(f'Replanning every step finds the same {r_every["steps"]}-step detour, but checks {r_every["expansions"]} cells instead of {r_mon["expansions"]}.',
                 f'每步都重算会走出同样的 {r_every["steps"]} 步绕行路线，却要检查 {r_every["expansions"]} 格而非 {r_mon["expansions"]} 格。'), {
        'p-mon': {'stroke': TEAL},
        'c3': {'stroke': TEAL}, 't3': {'fill': TEAL},
        'c4': {'o': 1, 'stroke': YELLOW}, 't4': {'o': 1, 'fill': YELLOW},
        'bl-mon': {'o': 1}, 'bb-mon': {'o': 1}, 'bv-mon': {'o': 1},
        'bl-ev': {'o': 1, 'fill': YELLOW}, 'bb-ev': {'o': 1, 'fill': YELLOW}, 'bv-ev': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway — settle colors so final frame stands clearly on its own
    sc.change(bi('How sensors, memory and planning are wired together decides both how an agent fails and what it costs.',
                 '传感器、记忆与规划器如何连接，决定了智能体会怎样失败，也决定了它的计算开销。'), {
        'c4': {'stroke': PURPLE}, 't4': {'fill': PURPLE},
        'bl-ev': {'fill': PURPLE}, 'bb-ev': {'fill': PURPLE}, 'bv-ev': {'fill': PURPLE},
        'p-once': {'o': 0.75}, 'p-reac': {'o': 0.75},
    })

    return sc


dims['four-controllers'] = scene_four_controllers().write(OUT, 'four-controllers')
print(json.dumps(dims))
