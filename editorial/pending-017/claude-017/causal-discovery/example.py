# Causal discovery in three synthetic settings (original toy data, not real data).
import itertools
import math
import numpy as np

names = ["A", "B", "C", "D", "E"]


def fisher_z_pvalue(data, i, j, cond):
    # test of zero partial correlation of i and j given cond (Gaussian assumption)
    idx = [i, j] + list(cond)
    prec = np.linalg.inv(np.corrcoef(data[:, idx], rowvar=False))
    r = -prec[0, 1] / math.sqrt(prec[0, 0] * prec[1, 1])
    z = 0.5 * math.log((1 + r) / (1 - r)) * math.sqrt(data.shape[0] - len(cond) - 3)
    return math.erfc(abs(z) / math.sqrt(2)), r


def pc(data, alpha=0.01):
    p = data.shape[1]
    adj = {i: set(range(p)) - {i} for i in range(p)}
    sepset, tests, removed = {}, 0, []
    size = 0
    while any(len(adj[i]) - 1 >= size for i in range(p)):
        for i, j in itertools.combinations(range(p), 2):
            if j not in adj[i]:
                continue
            for pool in (adj[i] - {j}, adj[j] - {i}):
                done = False
                for cond in itertools.combinations(sorted(pool), size):
                    pval, r = fisher_z_pvalue(data, i, j, cond)
                    tests += 1
                    if pval > alpha:
                        adj[i].discard(j)
                        adj[j].discard(i)
                        sepset[(i, j)] = sepset[(j, i)] = set(cond)
                        removed.append((i, j, cond, r, pval))
                        done = True
                        break
                if done:
                    break
        size += 1
    directed = set()
    for i, j in itertools.combinations(range(p), 2):        # v-structures i -> k <- j
        if j in adj[i]:
            continue
        for k in adj[i] & adj[j]:
            if k not in sepset[(i, j)]:
                directed |= {(i, k), (j, k)}
    changed = True
    while changed:                                           # Meek rule 1: a -> b - c, a and c not adjacent
        changed = False
        for a, b in list(directed):
            for c in adj[b] - {a}:
                if (b, c) in directed or (c, b) in directed or c in adj[a]:
                    continue
                directed.add((b, c))
                changed = True
    undirected = {tuple(sorted((i, j))) for i in range(p) for j in adj[i]
                  if (i, j) not in directed and (j, i) not in directed}
    return directed, undirected, removed, tests


def show(directed, undirected):
    arrows = [f"{names[a]}->{names[b]}" for a, b in sorted(directed)]
    lines = [f"{names[a]}--{names[b]}" for a, b in sorted(undirected)]
    return ", ".join(arrows + lines)


# Part A: linear-Gaussian DAG  A -> C <- B,  C -> D,  C -> E,  D -> E
rng = np.random.default_rng(2017)
n = 5000
A = rng.normal(0, 1, n)
B = rng.normal(0, 1, n)
C = 0.8 * A + 0.7 * B + rng.normal(0, 1, n)
D = 0.9 * C + rng.normal(0, 1, n)
E = 0.5 * C + 0.6 * D + rng.normal(0, 1, n)
data = np.column_stack([A, B, C, D, E])
directed, undirected, removed, tests = pc(data)
print(f"A) PC on {n} samples from A->C<-B, C->D, C->E, D->E (alpha 0.01)")
for i, j, cond, r, pval in removed:
    given = "{" + ",".join(names[c] for c in cond) + "}"
    print(f"   removed {names[i]}-{names[j]} given {given}: partial corr {r:+.4f}, p = {pval:.3f}")
print(f"   conditional independence tests run: {tests}")
print(f"   output: {show(directed, undirected)}")
print(f"   marginal corr(A,B) = {np.corrcoef(A, B)[0, 1]:+.4f}; given C: {fisher_z_pvalue(data, 0, 1, [2])[1]:+.4f}")

# Part B: faithfulness fails. X -> Y -> Z and X -> Z with effects that cancel (0.8*0.5 - 0.4 = 0).
rng = np.random.default_rng(2018)
X = rng.normal(0, 1, n)
Y = 0.8 * X + rng.normal(0, 1, n)
Z = 0.5 * Y - 0.4 * X + rng.normal(0, 1, n)
names = ["X", "Y", "Z"]
directed, undirected, removed, tests = pc(np.column_stack([X, Y, Z]))
print("B) PC when the true graph is X->Y->Z plus X->Z, but the two paths cancel")
print(f"   corr(X,Z) = {np.corrcoef(X, Z)[0, 1]:+.4f}")
print(f"   output: {show(directed, undirected)}")


# Part C: two variables. Which regression leaves residuals independent of the regressor?
def gram(v):
    # Gaussian kernel matrix with the median squared distance as bandwidth
    d2 = (v[:, None] - v[None, :]) ** 2
    return np.exp(-d2 / np.median(d2[d2 > 0]))


def direction_test(x, y, rng, perms=200):
    out = []
    for cause, effect in [(x, y), (y, x)]:
        slope = np.cov(cause, effect)[0, 1] / cause.var(ddof=1)
        resid = effect - effect.mean() - slope * (cause - cause.mean())
        K = gram(cause)
        Kc = K - K.mean(0) - K.mean(1)[:, None] + K.mean()     # centred kernel matrix
        L = gram(resid)
        stat = (Kc * L).mean()                                 # biased HSIC statistic
        null = []
        for _ in range(perms):
            q = rng.permutation(cause.size)
            null.append((Kc * L[np.ix_(q, q)]).mean())
        pval = (1 + sum(s >= stat for s in null)) / (perms + 1)
        out.append((abs(np.corrcoef(cause, resid)[0, 1]), stat, pval))
    return out


rng = np.random.default_rng(2019)
m = 400
for label, draw in [("uniform (non-Gaussian)", lambda: rng.uniform(-1.7, 1.7, m)),
                    ("Gaussian", lambda: rng.normal(0, 1, m))]:
    x = draw()
    y = 0.8 * x + draw()
    res = direction_test(x, y, rng)
    print(f"C) x -> y with {label} cause and noise, {m} samples")
    for name, (corr, stat, pval) in zip(["regress y on x", "regress x on y"], res):
        print(f"   {name}: |corr(regressor, residual)| = {corr:.4f}, HSIC = {stat:.5f}, permutation p = {pval:.3f}")
