"""Original grid simulation of four control architectures; no model, robot or network."""
import json
import random
from collections import deque

MAPS = {
    'open': ['#########',
             '#S......#',
             '#.......#',
             '#.......#',
             '#.......#',
             '#......G#',
             '#########'],
    'pocket': ['###########',
               '#.........#',
               '#..#####..#',
               '#......#..#',
               '#S.....#.G#',
               '#......#..#',
               '#..#####..#',
               '#.........#',
               '###########'],
}
MOVES = {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}
ORDER = 'NSEW'
LIMIT = 40


def parse(rows):
    walls, start, goal = set(), None, None
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                walls.add((r, c))
            elif ch == 'S':
                start = (r, c)
            elif ch == 'G':
                goal = (r, c)
    return walls, start, goal


def step(cell, move):
    dr, dc = MOVES[move]
    return (cell[0] + dr, cell[1] + dc)


def bfs(walls, start, goal):
    """Shortest move list on the believed map and the number of expanded cells."""
    parent, queue, expanded = {start: None}, deque([start]), 0
    while queue:
        cell = queue.popleft()
        expanded += 1
        if cell == goal:
            path = []
            while parent[cell] is not None:
                cell, move = parent[cell]
                path.append(move)
            return path[::-1], expanded
        for move in ORDER:
            nxt = step(cell, move)
            if nxt not in walls and nxt not in parent:
                parent[nxt] = (cell, move)
                queue.append(nxt)
    return None, expanded


def greedy_move(cell, goal):
    dr, dc = goal[0] - cell[0], goal[1] - cell[1]
    if dc:
        return 'E' if dc > 0 else 'W'
    return 'S' if dr > 0 else 'N'


def obstacle(name, seed):
    walls, start, goal = parse(MAPS[name])
    rng = random.Random(seed)
    free = sorted({(r, c) for r in range(len(MAPS[name])) for c in range(len(MAPS[name][0]))}
                  - walls - {start, goal})
    appear = rng.randint(1, 4)
    # Farther than any cell reachable before the obstacle appears.
    block = rng.choice([cell for cell in free if abs(cell[0] - start[0]) + abs(cell[1] - start[1]) > 4])
    return appear, block


def run(arch, name, seed):
    walls, start, goal = parse(MAPS[name])
    appear, block = obstacle(name, seed)
    belief, cell, plan, expansions, plans = set(walls), start, None, 0, 0
    for t in range(LIMIT):
        actual = walls | ({block} if t >= appear else set())
        if cell == goal:
            return dict(outcome='success', steps=t, expansions=expansions, plans=plans)
        if arch == 'reactive':
            move = greedy_move(cell, goal)
            if step(cell, move) in actual:
                move = next((m for m in ORDER if step(cell, m) not in actual), None)
        else:
            if arch != 'plan-once':
                belief |= {step(cell, m) for m in ORDER if step(cell, m) in actual}
            stale = plan is None or (arch == 'monitor-replan' and step(cell, plan[0]) in belief)
            if arch == 'replan-every-step' or stale:
                plan, cost = bfs(belief, cell, goal)
                expansions += cost
                plans += 1
                if plan is None:
                    return dict(outcome='no-path', steps=t, expansions=expansions, plans=plans)
            move = plan.pop(0)
        if move is None:
            return dict(outcome='stuck', steps=t, expansions=expansions, plans=plans)
        nxt = step(cell, move)
        if nxt in actual:
            return dict(outcome='collision', steps=t, expansions=expansions, plans=plans)
        cell = nxt
    return dict(outcome='success' if cell == goal else 'timeout', steps=LIMIT,
                expansions=expansions, plans=plans)


def summary(arch, name, seeds):
    runs = [run(arch, name, seed) for seed in seeds]
    counts = {}
    for item in runs:
        counts[item['outcome']] = counts.get(item['outcome'], 0) + 1
    wins = [item for item in runs if item['outcome'] == 'success']
    return dict(outcomes=dict(sorted(counts.items())),
                mean_success_steps=round(sum(i['steps'] for i in wins) / len(wins), 3) if wins else None,
                mean_expansions=round(sum(i['expansions'] for i in runs) / len(runs), 3),
                mean_plans=round(sum(i['plans'] for i in runs) / len(runs), 3))


if __name__ == '__main__':
    seeds = range(200)
    archs = ['plan-once', 'replan-every-step', 'reactive', 'monitor-replan']
    stuck_at = {}
    for seed in seeds:
        if run('reactive', 'open', seed)['outcome'] == 'timeout':
            key = str(obstacle('open', seed)[1])
            stuck_at[key] = stuck_at.get(key, 0) + 1
    print(json.dumps({'synthetic': True, 'episodes_per_cell': len(seeds), 'step_limit': LIMIT,
                      'results': {name: {arch: summary(arch, name, seeds) for arch in archs}
                                  for name in MAPS},
                      'open_reactive_timeout_obstacles': dict(sorted(stuck_at.items()))}, indent=1))
