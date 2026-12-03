# A small d-separation checker, tested against simulated partial correlations.
# Original synthetic linear-Gaussian SCM; not real data.
import numpy as np

EDGES = [("A", "B"), ("A", "C"), ("F", "C"), ("B", "D"), ("C", "D"), ("D", "E")]
NODES = ["A", "B", "C", "D", "E", "F"]


def parents(edges):
    pa = {v: set() for v in NODES}
    for a, b in edges:
        pa[b].add(a)
    return pa


def descendants(edges, v):
    out, stack = set(), [v]
    while stack:
        cur = stack.pop()
        for a, b in edges:
            if a == cur and b not in out:
                out.add(b)
                stack.append(b)
    return out


def all_paths(edges, s, t):
    nbr = {v: set() for v in NODES}
    for a, b in edges:
        nbr[a].add(b)
        nbr[b].add(a)
    paths = []

    def walk(path):
        if path[-1] == t:
            paths.append(path)
            return
        for n in sorted(nbr[path[-1]]):
            if n not in path:
                walk(path + [n])
    walk([s])
    return paths


def path_open(edges, path, cond):
    es = set(edges)
    for i in range(1, len(path) - 1):
        prev, mid, nxt = path[i - 1], path[i], path[i + 1]
        collider = (prev, mid) in es and (nxt, mid) in es
        if collider:
            if mid not in cond and not (descendants(edges, mid) & cond):
                return False
        elif mid in cond:
            return False
    return True


def d_separated(edges, s, t, cond):
    return not any(path_open(edges, p, set(cond)) for p in all_paths(edges, s, t))


def fmt(path, edges):
    es, out = set(edges), path[0]
    for a, b in zip(path, path[1:]):
        out += (" -> " if (a, b) in es else " <- ") + b
    return out


rng = np.random.default_rng(2026)
n = 300_000
coef = {("A", "B"): 0.9, ("A", "C"): 0.7, ("F", "C"): 0.8,
        ("B", "D"): 0.6, ("C", "D"): 0.9, ("D", "E"): 1.0}
data = {}
for v in ["A", "F", "B", "C", "D", "E"]:          # topological order
    data[v] = rng.standard_normal(n) + sum(coef[(p, v)] * data[p] for p in parents(EDGES)[v])


IDX = {v: i for i, v in enumerate(NODES)}
Bm = np.zeros((6, 6))
for (a, b), w in coef.items():
    Bm[IDX[b], IDX[a]] = w
Minv = np.linalg.inv(np.eye(6) - Bm)
SIGMA = Minv @ Minv.T                          # implied covariance of the SCM


def exact_partial_corr(s, t, cond):
    ids = [IDX[s], IDX[t]] + [IDX[c] for c in cond]
    P = np.linalg.inv(SIGMA[np.ix_(ids, ids)])
    return round(-P[0, 1] / np.sqrt(P[0, 0] * P[1, 1]), 10) + 0.0


def partial_corr(s, t, cond):
    def resid(v):
        if not cond:
            return data[v] - data[v].mean()
        Z = np.column_stack([np.ones(n)] + [data[c] for c in cond])
        beta, *_ = np.linalg.lstsq(Z, data[v], rcond=None)
        return data[v] - Z @ beta
    return np.corrcoef(resid(s), resid(t))[0, 1]


print("Graph: A->B, A->C, F->C, B->D, C->D, D->E")
print("Paths between B and C:", "; ".join(fmt(p, EDGES) for p in all_paths(EDGES, "B", "C")))
queries = [("B", "C", []), ("B", "C", ["A"]), ("B", "C", ["A", "D"]), ("B", "C", ["A", "E"]),
           ("A", "F", []), ("A", "F", ["D"]), ("A", "E", ["D"]), ("D", "A", ["B", "C"]),
           ("D", "F", ["B", "C"])]
agree = 0
for s, t, cond in queries:
    sep = d_separated(EDGES, s, t, cond)
    r = partial_corr(s, t, cond)
    r_exact = exact_partial_corr(s, t, cond)
    ok = sep == (abs(r) < 0.01)
    agree += ok
    given = ",".join(cond) if cond else "{}"
    print(f"  {s} vs {t} given {given:5s}: d-separated={str(sep):5s}  partial corr={r:+.4f} (exact {r_exact:+.4f})")
print(f"  graph verdict matches |partial corr| < 0.01 in {agree}/{len(queries)} queries")

print("\nThree-node graphs and the independence X1 _||_ X3 | X2")
for name, edges in [("chain X1->X2->X3", [("X1", "X2"), ("X2", "X3")]),
                    ("chain X1<-X2<-X3", [("X2", "X1"), ("X3", "X2")]),
                    ("fork  X1<-X2->X3", [("X2", "X1"), ("X2", "X3")]),
                    ("collider X1->X2<-X3", [("X1", "X2"), ("X3", "X2")])]:
    NODES[:] = ["X1", "X2", "X3"]
    print(f"  {name:20s} X1,X3 marginally d-separated: {str(d_separated(edges, 'X1', 'X3', [])):5s}"
          f"  given X2: {d_separated(edges, 'X1', 'X3', ['X2'])}")

print("\nFaithfulness can fail: X->M->Y plus X->Y with exactly cancelling weights")
x = rng.standard_normal(n)
m = 0.8 * x + rng.standard_normal(n)
y = 0.5 * m - 0.4 * x + rng.standard_normal(n)
print(f"  X and Y are d-connected, yet corr(X, Y) = {np.corrcoef(x, y)[0, 1]:+.4f} (exact 0)")
