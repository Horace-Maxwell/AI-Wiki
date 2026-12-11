import numpy as np

# Synthetic toy: a deceptive grid maze. A genome is a fixed list of L moves.
# Behaviour = the cell where the walker ends. Every method uses the same
# mutation and truncation-selection loop; only the selection score differs.
H, W = 15, 15
START, GOAL = (7, 4), (7, 13)
WALL_COL, TOP, BOTTOM = 10, 2, 12      # wall in column 10, rows 2..12
CUP_FROM = 3                            # rows 2 and 12 walled from column 3 to 10: a cup around the start
L, POP, GENS, RUNS, K, ADD = 40, 50, 200, 20, 10, 2
MOVES = np.array([[-1, 0], [1, 0], [0, -1], [0, 1]])


def make_maze(extra_left):
    wall = np.ones((H + 2, W + extra_left + 2), dtype=bool)   # border of wall cells
    wall[1:-1, 1:-1] = False
    c = 1 + extra_left
    wall[1 + TOP:2 + BOTTOM, c + WALL_COL] = True
    wall[1 + TOP, c + CUP_FROM:c + WALL_COL + 1] = True
    wall[1 + BOTTOM, c + CUP_FROM:c + WALL_COL + 1] = True
    shift = np.array([1, 1 + extra_left])
    return wall, np.array(START) + shift, np.array(GOAL) + shift


def end_cells(g, wall, start):
    rows, cols = np.indices(wall.shape)
    cells = np.stack([rows.ravel(), cols.ravel()], axis=1)
    step = np.empty((len(cells), 4), dtype=int)        # next flat cell for each move
    for m in range(4):
        nxt = np.clip(cells + MOVES[m], 0, np.array(wall.shape) - 1)
        blocked = wall[nxt[:, 0], nxt[:, 1]]
        step[:, m] = np.where(blocked, np.arange(len(cells)), nxt[:, 0] * wall.shape[1] + nxt[:, 1])
    pos = np.full(g.shape[0] * g.shape[1], start[0] * wall.shape[1] + start[1])
    flat = g.reshape(-1, L)
    for t in range(L):
        pos = step[pos, flat[:, t]]
    return cells[pos].reshape(g.shape[0], g.shape[1], 2)


def sparseness(b, ref):
    d2 = ((b[:, :, None, :] - ref[:, None, :, :]) ** 2).sum(-1)
    near = np.partition(d2, K, axis=2)[:, :, :K + 1]   # self (distance 0) + K nearest
    return np.sqrt(near).sum(axis=2) / K


def run_all(method, wall, start, goal, seed):
    rng = np.random.default_rng(seed)
    g = rng.integers(0, 4, (RUNS, POP, L))
    archive = np.zeros((RUNS, 0, 2), dtype=int)
    first_hit = np.full(RUNS, -1)
    visited = np.zeros((RUNS,) + wall.shape, dtype=bool)
    rr = np.arange(RUNS)[:, None]
    for gen in range(GENS):
        b = end_cells(g, wall, start)
        visited[rr, b[:, :, 0], b[:, :, 1]] = True
        hit = (b == goal).all(axis=2).any(axis=1)
        first_hit[(first_hit < 0) & hit] = (gen + 1) * POP
        if method == "objective":
            score = -np.sqrt(((b - goal) ** 2).sum(axis=2))
        elif method == "novelty":
            score = sparseness(b, np.concatenate([b, archive], axis=1))
            pick = np.argsort(rng.random((RUNS, POP)), axis=1)[:, :ADD]
            archive = np.concatenate([archive, b[rr, pick]], axis=1)
        else:
            score = rng.random((RUNS, POP))
        order = np.argsort(-score, axis=1)
        parents = g[rr, order[rr, rng.integers(0, POP // 5, (RUNS, POP))]]
        mut = rng.random(parents.shape) < 0.05
        g = np.where(mut, rng.integers(0, 4, parents.shape), parents)
    return first_hit, visited.sum(axis=(1, 2)), archive.shape[1]


def report(title, extra_left, methods):
    wall, start, goal = make_maze(extra_left)
    print(f"{title}: free cells {int((~wall).sum())}, budget {GENS * POP} evaluations per run, {RUNS} runs")
    for i, method in enumerate(methods):
        hit, cells, arch = run_all(method, wall, start, goal, seed=100 + i)
        ok = hit[hit > 0]
        mean_hit = f"{ok.mean():6.0f}" if len(ok) else "     -"
        print(f"  {method:9s} reached goal {len(ok):2d}/{RUNS}  mean evals when reached {mean_hit}"
              f"  mean distinct end cells {cells.mean():6.1f}  archive size {arch}")


wall, start, goal = make_maze(0)
d = lambda r, c: round(float(np.hypot(r + 1 - goal[0], c + 1 - goal[1])), 1)
print("Distance to goal (the objective) from: start", d(*START),
      "| dead end in front of the wall", d(7, WALL_COL - 1),
      "| outside the cup mouth", d(1, 2), "| gap above the wall", d(1, WALL_COL))
report("Enclosed maze 15x15", 0, ["objective", "novelty", "random"])
report("Same maze plus an open 15x30 area behind the start", 30, ["objective", "novelty"])
