import heapq
import math
import numpy as np

# Synthetic 2-D world: point robot in the square [0, 10] x [0, 10].
# Obstacles are closed axis-aligned rectangles (xmin, ymin, xmax, ymax).
# A wall at x in [4.5, 5.5] has one narrow gap at y in [4.8, 5.2].
BASE = np.array([
    [4.5, 0.0, 5.5, 4.8],   # lower part of the wall
    [4.5, 5.2, 5.5, 10.0],  # upper part of the wall
    [1.5, 2.0, 3.0, 8.0],   # block on the left
    [7.0, 1.0, 8.5, 4.0],   # block on the right, low
    [7.0, 6.0, 8.5, 9.0],   # block on the right, high
])
LO, HI = 0.0, 10.0
QUERIES = [((1.0, 1.0), (9.0, 9.0)), ((0.5, 9.5), (9.5, 0.5)),
           ((1.0, 5.0), (3.5, 5.0)), ((6.0, 5.0), (9.5, 5.0))]


def points_free(P, rects):
    P = np.atleast_2d(P)
    x, y = P[:, :1], P[:, 1:]
    inside = (rects[:, 0] <= x) & (x <= rects[:, 2]) & (rects[:, 1] <= y) & (y <= rects[:, 3])
    return ~inside.any(axis=1)


def segments_free(a, b, rects):
    # Exact Liang-Barsky test of segments a[i] -> b[i] against closed rectangles.
    a = np.atleast_2d(a)[:, None, :]
    d = np.atleast_2d(b)[:, None, :] - a
    t0 = np.zeros((a.shape[0], rects.shape[0]))
    t1 = np.ones_like(t0)
    hit = np.ones(t0.shape, dtype=bool)
    for k in range(2):
        dk, ak = d[..., k], a[..., k]
        lo, hi = rects[None, :, k], rects[None, :, k + 2]
        par = np.abs(dk) < 1e-15
        hit &= ~(par & ((ak < lo) | (ak > hi)))
        with np.errstate(divide="ignore", invalid="ignore"):
            ta, tb = (lo - ak) / dk, (hi - ak) / dk
        t0 = np.maximum(t0, np.where(par, -np.inf, np.minimum(ta, tb)))
        t1 = np.minimum(t1, np.where(par, np.inf, np.maximum(ta, tb)))
    hit &= t0 <= t1
    return ~hit.any(axis=1)


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, i):
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def union(self, i, j):
        self.p[self.find(i)] = self.find(j)


def dijkstra(adj, src, n):
    dist = [math.inf] * n
    dist[src] = 0.0
    pq = [(0.0, src)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > dist[u]:
            continue
        for v, w in adj[u]:
            if du + w < dist[v]:
                dist[v] = du + w
                heapq.heappush(pq, (dist[v], v))
    return dist


def visibility_optimum(s, g, rects):
    # Exact shortest path for a point robot: visibility graph over start, goal
    # and rectangle corners pushed 1e-6 outward, then Dijkstra.
    e = 1e-6
    C = [s, g]
    for x0, y0, x1, y1 in rects:
        C += [(x0 - e, y0 - e), (x1 + e, y0 - e), (x0 - e, y1 + e), (x1 + e, y1 + e)]
    C = np.array(C, dtype=float)
    keep = points_free(C, rects) & (C >= LO).all(1) & (C <= HI).all(1)
    keep[:2] = True
    C = C[keep]
    m = len(C)
    I, J = np.triu_indices(m, 1)
    ok = segments_free(C[I], C[J], rects)
    adj = [[] for _ in range(m)]
    for i, j, f in zip(I, J, ok):
        if f:
            w = float(np.hypot(*(C[i] - C[j])))
            adj[i].append((j, w))
            adj[j].append((i, w))
    return dijkstra(adj, 0, m)[1]


def sample_uniform(rng, n, rects):
    pts, draws = [], 0
    while len(pts) < n:
        q = rng.uniform(LO, HI, size=2)
        draws += 1
        if points_free(q, rects)[0]:
            pts.append(q)
    return np.array(pts), draws


def sample_gaussian(rng, n, rects, sigma=0.3):
    # Gaussian sampling: draw q1 uniformly and q2 near q1; keep the free one
    # only when exactly one of the pair is free (biases nodes to obstacle edges).
    pts, draws = [], 0
    while len(pts) < n:
        q1 = rng.uniform(LO, HI, size=2)
        q2 = q1 + rng.normal(0.0, sigma, size=2)
        draws += 2
        inb = LO <= q2[0] <= HI and LO <= q2[1] <= HI
        f1 = points_free(q1, rects)[0]
        f2 = inb and points_free(q2, rects)[0]
        if f1 != f2:
            pts.append(q1 if f1 else q2)
    return np.array(pts), draws


def build_prm(V, rects, k=10, forest=True):
    # Learning (preprocessing) phase. Node i tries its k nearest earlier nodes
    # in order of increasing distance. forest=True skips pairs already in the
    # same connected component (Kavraki et al. 1996), so no cycles form;
    # forest=False tries every candidate pair, so the graph keeps cycles.
    n = len(V)
    dsu = DSU(n)
    adj = [[] for _ in range(n)]
    D = np.hypot(V[:, None, 0] - V[None, :, 0], V[:, None, 1] - V[None, :, 1])
    D[np.triu_indices(n)] = np.inf
    cand = np.argsort(D, axis=1, kind="stable")[:, :k]
    checks = edges = 0
    if forest:
        for i in range(1, n):
            for j in cand[i]:
                j = int(j)
                if not np.isfinite(D[i, j]) or dsu.find(i) == dsu.find(j):
                    continue
                checks += 1
                if segments_free(V[i], V[j], rects)[0]:
                    adj[i].append((j, float(D[i, j])))
                    adj[j].append((i, float(D[i, j])))
                    dsu.union(i, j)
                    edges += 1
        return adj, dsu, checks, edges
    I = np.repeat(np.arange(n), k)
    J = cand.reshape(-1)
    valid = np.isfinite(D[I, J])
    I, J = I[valid], J[valid]
    checks = len(I)
    ok = segments_free(V[I], V[J], rects)
    for i, j in zip(I[ok], J[ok]):
        i, j = int(i), int(j)
        adj[i].append((j, float(D[i, j])))
        adj[j].append((i, float(D[i, j])))
        dsu.union(i, j)
        edges += 1
    return adj, dsu, checks, edges


def link(V, q, rects, k=10):
    # Connect a query configuration to up to k nearest roadmap nodes.
    d = np.hypot(V[:, 0] - q[0], V[:, 1] - q[1])
    J = np.argsort(d, kind="stable")[:k]
    ok = segments_free(np.repeat(np.array([q], dtype=float), len(J), 0), V[J], rects)
    return [(int(j), float(d[j])) for j in J[ok]], len(J)


def query(V, adj, dsu, s, g, rects, k=10, need_length=True):
    # Query phase: link s and g to the roadmap, then search the graph once,
    # treating s and g as temporary extra nodes n and n + 1.
    n = len(V)
    ls, cs = link(V, s, rects, k)
    lg, cg = link(V, g, rects, k)
    checks = cs + cg
    if not need_length:
        roots = {dsu.find(j) for j, _ in ls}
        return (0.0 if any(dsu.find(j) in roots for j, _ in lg) else math.inf), checks
    ext = adj + [[(j, w) for j, w in ls], []]
    for j, w in lg:
        ext[j] = ext[j] + [(n + 1, w)]
    return dijkstra(ext, n, n + 2)[n + 1], checks


free_area = 100.0 - float(((BASE[:, 2] - BASE[:, 0]) * (BASE[:, 3] - BASE[:, 1])).sum())
gap_area = 1.0 * 0.4
print("World: [0,10]^2, wall x in [4.5,5.5] with one gap y in [4.8,5.2], 3 more blocks")
print(f"free area = {free_area:.2f}; gap area = {gap_area:.2f}; "
      f"P(uniform free sample lands in gap) = {gap_area / free_area:.5f}")
print()

rng = np.random.default_rng(0)
V, draws = sample_uniform(rng, 300, BASE)
print("[1] One roadmap: N=300 uniform free samples, k=10 nearest neighbours")
print(f"draws needed for 300 free samples = {draws}")
results = {}
for forest in (True, False):
    adj, dsu, checks, edges = build_prm(V, BASE, forest=forest)
    comps = len({dsu.find(i) for i in range(len(V))})
    results[forest] = (adj, dsu)
    tag = "forest (skip same component)" if forest else "graph (try all k, cycles allowed)"
    print(f"{tag}: edges={edges}, components={comps}, edge collision checks={checks}")
print()
print("[2] Queries on the cycle-allowing roadmap vs exact optimum")
adj, dsu = results[False]
adj_f, dsu_f = results[True]
qchecks = []
for s, g in QUERIES:
    opt = visibility_optimum(s, g, BASE)
    L, c = query(V, adj, dsu, s, g, BASE)
    Lf, _ = query(V, adj_f, dsu_f, s, g, BASE)
    qchecks.append(c)
    print(f"{s}->{g}: optimum={opt:.4f}, PRM graph={L:.4f} ({L / opt:.3f}x), "
          f"PRM forest={Lf:.4f} ({Lf / opt:.3f}x), query checks={c}")
print(f"build checks / mean query checks = {build_prm(V, BASE, forest=False)[2]} / {np.mean(qchecks):.0f}")
print()
print("[3] Narrow gap: query (1,1)->(9,9) over 40 seeds, uniform sampling, k=10, graph")
for N in (100, 200, 400, 800):
    ok, comps = 0, []
    for seed in range(40):
        r = np.random.default_rng(1000 + seed)
        Vs, _ = sample_uniform(r, N, BASE)
        a, ds, _, _ = build_prm(Vs, BASE, forest=False)
        L, _ = query(Vs, a, ds, (1.0, 1.0), (9.0, 9.0), BASE, need_length=False)
        ok += math.isfinite(L)
        comps.append(len({ds.find(i) for i in range(N)}))
    expected_in_gap = N * gap_area / free_area
    print(f"N={N:3d}: success {ok:2d}/40, mean components={np.mean(comps):.1f}, "
          f"expected samples in gap={expected_in_gap:.2f}")
print()
print("[4] Same seeds and budget as [3] at N=200 kept nodes: uniform vs Gaussian sampling (sigma=0.3)")
for name, fn in (("uniform", sample_uniform), ("gaussian", sample_gaussian)):
    ok, dr, in_gap = 0, 0, 0
    for seed in range(40):
        r = np.random.default_rng(1000 + seed)
        Vs, dd = fn(r, 200, BASE)
        dr += dd
        in_gap += int(((Vs[:, 0] >= 4.5) & (Vs[:, 0] <= 5.5) & (Vs[:, 1] > 4.8) & (Vs[:, 1] < 5.2)).sum())
        a, ds, _, _ = build_prm(Vs, BASE, forest=False)
        L, _ = query(Vs, a, ds, (1.0, 1.0), (9.0, 9.0), BASE, need_length=False)
        ok += math.isfinite(L)
    print(f"{name:8s}: success {ok:2d}/40, mean nodes inside gap={in_gap / 40:.2f}, "
          f"mean collision-checked draws per roadmap={dr / 40:.0f}")
print()
print("[5] PRM* connection rules (Karaman & Frazzoli 2011), d=2")
gamma_star = 2 * (1 + 1 / 2) ** 0.5 * (free_area / math.pi) ** 0.5
k_star = math.e * (1 + 1 / 2)
print(f"gamma*_PRM = {gamma_star:.4f}; k*_PRM = e(1+1/d) = {k_star:.4f}")
for n in (100, 200, 400, 800):
    print(f"n={n:3d}: r_min(n) = gamma*(log n/n)^(1/2) = {gamma_star * math.sqrt(math.log(n) / n):.4f}, "
          f"k_min(n) = k* log n = {k_star * math.log(n):.2f}")
print()
print("[6] Static-world assumption: add a box (2.5,0.5)-(4,1.5) after building [1]")
new_rects = np.vstack([BASE, [2.5, 0.5, 4.0, 1.5]])
E = [(i, j) for i in range(len(V)) for j, _ in adj[i] if i < j]
Ea = np.array([V[i] for i, _ in E])
Eb = np.array([V[j] for _, j in E])
bad = ~segments_free(Ea, Eb, new_rects)
dead_nodes = int((~points_free(V, new_rects)).sum())
print(f"edges now in collision = {int(bad.sum())} of {len(E)}; nodes now in collision = {dead_nodes}")
