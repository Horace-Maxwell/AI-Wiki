import heapq
import numpy as np

# Synthetic 2-D world: point robot in the square [0, 10] x [0, 10].
# Obstacles are closed axis-aligned rectangles (xmin, ymin, xmax, ymax).
RECTS = np.array([
    [2.0, 0.0, 3.0, 7.0],   # wall rising from the bottom
    [5.0, 3.0, 6.0, 10.0],  # wall hanging from the top
    [7.0, 0.0, 8.0, 6.0],   # wall rising from the bottom
])
LO, HI = 0.0, 10.0
START = np.array([1.0, 1.0])
GOAL = np.array([9.0, 1.0])
GOAL_RADIUS = 0.5


def point_free(p):
    x, y = p
    inside = (RECTS[:, 0] <= x) & (x <= RECTS[:, 2]) & (RECTS[:, 1] <= y) & (y <= RECTS[:, 3])
    return not inside.any()


def segments_free(a, b):
    # Exact test: does segment a[i] -> b[i] avoid every closed rectangle?
    # Liang-Barsky clipping against all rectangles at once. a, b: (m, 2).
    a = np.atleast_2d(a)[:, None, :]
    d = np.atleast_2d(b)[:, None, :] - a
    lo = RECTS[None, :, :2]
    hi = RECTS[None, :, 2:]
    t0 = np.zeros((a.shape[0], RECTS.shape[0]))
    t1 = np.ones_like(t0)
    hit = np.ones(t0.shape, dtype=bool)
    for k in range(2):
        dk = d[..., k]
        ak = a[..., k]
        par = np.abs(dk) < 1e-15
        outside = par & ((ak < lo[..., k]) | (ak > hi[..., k]))
        hit &= ~outside
        with np.errstate(divide="ignore", invalid="ignore"):
            ta = (lo[..., k] - ak) / dk
            tb = (hi[..., k] - ak) / dk
        tmin = np.where(par, -np.inf, np.minimum(ta, tb))
        tmax = np.where(par, np.inf, np.maximum(ta, tb))
        t0 = np.maximum(t0, tmin)
        t1 = np.minimum(t1, tmax)
    hit &= t0 <= t1
    return ~hit.any(axis=1)


def seg_free(a, b):
    return bool(segments_free(a[None], b[None])[0])


def steer(x_near, x_rand, eta):
    d = x_rand - x_near
    n = np.hypot(d[0], d[1])
    return x_rand.copy() if n <= eta else x_near + d * (eta / n)


def visibility_optimum():
    # Shortest collision-free path for a point robot among rectangles:
    # Dijkstra on the visibility graph of start, goal and rectangle corners
    # (corners pushed 1e-6 outward so grazing edges count as free).
    e = 1e-6
    nodes = [START, GOAL]
    for x0, y0, x1, y1 in RECTS:
        for c in ([x0 - e, y0 - e], [x1 + e, y0 - e], [x0 - e, y1 + e], [x1 + e, y1 + e]):
            c = np.array(c)
            if LO <= c[0] <= HI and LO <= c[1] <= HI and point_free(c):
                nodes.append(c)
    P = np.array(nodes)
    m = len(P)
    I, J = np.triu_indices(m, 1)
    ok = segments_free(P[I], P[J])
    adj = [[] for _ in range(m)]
    for i, j, f in zip(I, J, ok):
        if f:
            w = float(np.hypot(*(P[i] - P[j])))
            adj[i].append((j, w))
            adj[j].append((i, w))
    dist = [np.inf] * m
    dist[0] = 0.0
    pq = [(0.0, 0)]
    while pq:
        dcur, u = heapq.heappop(pq)
        if dcur > dist[u]:
            continue
        for v, w in adj[u]:
            if dcur + w < dist[v]:
                dist[v] = dcur + w
                heapq.heappush(pq, (dist[v], v))
    return dist[1]


def sample(rng, goal_bias):
    if rng.random() < goal_bias:
        return GOAL.copy()
    return rng.uniform(LO, HI, size=2)


def rrt_first_solution(seed, eta=0.5, goal_bias=0.05, max_iter=20000):
    # Basic RRT (nearest vertex, steer by at most eta, keep the edge if free).
    # Stops at the first vertex inside the goal disc.
    rng = np.random.default_rng(seed)
    V = np.empty((max_iter + 1, 2))
    parent = np.empty(max_iter + 1, dtype=int)
    cost = np.empty(max_iter + 1)
    V[0], parent[0], cost[0] = START, -1, 0.0
    n = 1
    for it in range(1, max_iter + 1):
        x_rand = sample(rng, goal_bias)
        i_near = int(np.argmin(((V[:n] - x_rand) ** 2).sum(axis=1)))
        x_new = steer(V[i_near], x_rand, eta)
        if point_free(x_new) and seg_free(V[i_near], x_new):
            V[n], parent[n] = x_new, i_near
            cost[n] = cost[i_near] + np.hypot(*(x_new - V[i_near]))
            n += 1
            if np.hypot(*(x_new - GOAL)) <= GOAL_RADIUS:
                return it, n, cost[n - 1]
    return None, n, np.inf


def rrt_and_rrtstar(seed, n_iter, checkpoints, eta=1.0, goal_bias=0.05, gamma=None):
    # Runs RRT and RRT* on the same sample sequence and reports, at each
    # checkpoint, the best cost-to-come among vertices in the goal disc.
    rng = np.random.default_rng(seed)
    cap = n_iter + 1
    V = np.empty((cap, 2))
    par_rrt = np.empty(cap, dtype=int)
    c_rrt = np.empty(cap)
    par_star = np.empty(cap, dtype=int)
    c_star = np.empty(cap)
    children = [[] for _ in range(cap)]
    V[0] = START
    par_rrt[0] = par_star[0] = -1
    c_rrt[0] = c_star[0] = 0.0
    n = 1
    rewires = 0
    out = {}
    for it in range(1, n_iter + 1):
        x_rand = sample(rng, goal_bias)
        d2 = ((V[:n] - x_rand) ** 2).sum(axis=1)
        i_near = int(np.argmin(d2))
        x_new = steer(V[i_near], x_rand, eta)
        if point_free(x_new) and seg_free(V[i_near], x_new):
            # RRT: parent is the nearest vertex.
            par_rrt[n] = i_near
            c_rrt[n] = c_rrt[i_near] + np.hypot(*(x_new - V[i_near]))
            # RRT*: choose the cheapest parent in the shrinking ball, then rewire.
            r = min(gamma * np.sqrt(np.log(n) / n), eta) if n > 1 else eta
            dn = np.sqrt(((V[:n] - x_new) ** 2).sum(axis=1))
            near = np.nonzero(dn <= r)[0]
            if near.size:
                free = segments_free(V[near], np.repeat(x_new[None], near.size, 0))
                near, dnear = near[free], dn[near[free]]
            else:
                dnear = dn[near]
            best, cbest = i_near, c_star[i_near] + dn[i_near]
            if near.size:
                k = int(np.argmin(c_star[near] + dnear))
                if c_star[near[k]] + dnear[k] < cbest:
                    best, cbest = int(near[k]), float(c_star[near[k]] + dnear[k])
            V[n] = x_new
            par_star[n], c_star[n] = best, cbest
            children[best].append(n)
            for j, dj in zip(near, dnear):
                if cbest + dj < c_star[j] - 1e-12:
                    children[par_star[j]].remove(j)
                    par_star[j] = n
                    children[n].append(j)
                    delta = c_star[j] - (cbest + dj)
                    stack = [j]
                    while stack:  # propagate the cost drop to all descendants
                        u = stack.pop()
                        c_star[u] -= delta
                        stack.extend(children[u])
                    rewires += 1
            n += 1
        if it in checkpoints:
            in_goal = np.hypot(V[:n, 0] - GOAL[0], V[:n, 1] - GOAL[1]) <= GOAL_RADIUS
            b_rrt = c_rrt[:n][in_goal].min() if in_goal.any() else np.inf
            b_star = c_star[:n][in_goal].min() if in_goal.any() else np.inf
            out[it] = (n, b_rrt, b_star, rewires, r if n > 1 else eta)
    # Consistency check: stored RRT* costs equal costs recomputed along parents.
    err = 0.0
    for v in range(1, n):
        p = par_star[v]
        err = max(err, abs(c_star[v] - c_star[p] - np.hypot(*(V[v] - V[p]))))
    return out, err


def coverage_demo(K=500, seed=0):
    # LaValle (1998) style setting: empty square [0,100]^2, step 1, root (50,50).
    # RRT versus a naive random tree (random vertex, random direction).
    lo, hi, step, root = 0.0, 100.0, 1.0, np.array([50.0, 50.0])
    g = np.linspace(0.5, 99.5, 100)
    G = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    res = {}
    for name in ("rrt", "naive"):
        rng = np.random.default_rng(seed)
        V = np.empty((K, 2))
        V[0] = root
        for n in range(1, K):
            if name == "rrt":
                x = rng.uniform(lo, hi, size=2)
                i = int(np.argmin(((V[:n] - x) ** 2).sum(axis=1)))
                d = x - V[i]
                new = V[i] + d / np.hypot(*d) * step
            else:
                i = int(rng.integers(n))
                th = rng.uniform(0, 2 * np.pi)
                new = V[i] + step * np.array([np.cos(th), np.sin(th)])
            V[n] = np.clip(new, lo, hi)
        far = float(np.hypot(*(V - root).T).max())
        covered = 0
        for chunk in np.array_split(G, 10):
            dmin = np.sqrt(((chunk[:, None, :] - V[None]) ** 2).sum(-1)).min(1)
            covered += int((dmin <= 5.0).sum())
        res[name] = (far, covered / len(G))
    return res


opt = visibility_optimum()
free_area = (HI - LO) ** 2 - float(((RECTS[:, 2] - RECTS[:, 0]) * (RECTS[:, 3] - RECTS[:, 1])).sum())
d = 2
gamma_star = (2 * (1 + 1 / d)) ** (1 / d) * (free_area / np.pi) ** (1 / d)
print("World: [0,10]^2, 3 rectangles, start (1,1), goal disc r=0.5 at (9,1)")
print(f"free area = {free_area:.1f}, optimal path length (visibility graph) = {opt:.4f}")
print(f"optimal length to goal-disc boundary = {opt - GOAL_RADIUS:.4f}")
print()
print("[1] Basic RRT, eta=0.5, goal bias 0.05, stop at first vertex in goal disc")
it0, n0, c0 = rrt_first_solution(0)
print(f"seed 0: iterations={it0}, vertices={n0}, path length={c0:.4f}, ratio to optimum={c0 / (opt - GOAL_RADIUS):.3f}")
stats = []
for s in range(20):
    it, n, c = rrt_first_solution(s)
    stats.append((it, n, c / (opt - GOAL_RADIUS)))
st = np.array(stats, dtype=float)
print(f"20 seeds: solved {int(np.isfinite(st[:, 2]).sum())}/20, median iterations={np.median(st[:, 0]):.0f}, "
      f"min/max iterations={st[:, 0].min():.0f}/{st[:, 0].max():.0f}")
print(f"20 seeds: path/optimum ratio mean={st[:, 2].mean():.3f}, min={st[:, 2].min():.3f}, max={st[:, 2].max():.3f}")
print()
print("[2] Voronoi bias: empty [0,100]^2, step 1, root (50,50), 500 vertices")
cov = coverage_demo()
for name in ("rrt", "naive"):
    far, frac = cov[name]
    print(f"{name:5s}: farthest vertex from root={far:.2f}, grid points within 5 of a vertex={frac:.3f}")
print()
gamma = 1.1 * gamma_star
print(f"[3] RRT vs RRT* on the same samples, eta=1.0, gamma*={gamma_star:.4f}, gamma={gamma:.4f}")
cps = (1000, 2000, 3000, 4000)
out, err = rrt_and_rrtstar(1, 4000, cps, gamma=gamma)
def fmt(c):
    return "no path yet" if not np.isfinite(c) else f"{c:.4f} ({c / (opt - GOAL_RADIUS):.3f}x)"


for k in cps:
    n, br, bs, rw, r = out[k]
    print(f"iter {k:4d}: vertices={n:4d}, radius={r:.4f}, best RRT={fmt(br)}, best RRT*={fmt(bs)}, rewires so far={rw}")
print(f"RRT* stored costs match costs recomputed along parent links (max error < 1e-9): {err < 1e-9}")
print()
print("[4] Five seeds, 2000 iterations: best cost / optimum")
rows = []
for s in range(2, 7):
    o, _ = rrt_and_rrtstar(s, 2000, (2000,), gamma=gamma)
    _, br, bs, _, _ = o[2000]
    rows.append((br / (opt - GOAL_RADIUS), bs / (opt - GOAL_RADIUS)))
    print(f"seed {s}: RRT {rows[-1][0]:.3f}, RRT* {rows[-1][1]:.3f}")
rows = np.array(rows)
print(f"mean: RRT {rows[:, 0].mean():.3f}, RRT* {rows[:, 1].mean():.3f}")
