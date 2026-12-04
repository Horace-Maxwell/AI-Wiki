# Do-calculus on a synthetic binary graph with two hidden causes (original toy model, not real data).
import itertools

import numpy as np

# Graph: U1 -> W, U1 -> X, U2 -> W, U2 -> Y, W -> Z, Z -> X, X -> Y
# U1 and U2 are hidden; W, Z, X, Y are observed.
EDGES = [("U1", "W"), ("U1", "X"), ("U2", "W"), ("U2", "Y"),
         ("W", "Z"), ("Z", "X"), ("X", "Y")]
NODES = ["U1", "U2", "W", "Z", "X", "Y"]


def p_one(v, s):
    # P(v = 1 | parents), linear in the parents
    if v in ("U1", "U2"):
        return 0.5
    if v == "W":
        return 0.1 + 0.4 * s["U1"] + 0.4 * s["U2"]
    if v == "Z":
        return 0.2 + 0.6 * s["W"]
    if v == "X":
        return 0.1 + 0.5 * s["Z"] + 0.3 * s["U1"]
    if v == "Y":
        return 0.1 + 0.3 * s["X"] + 0.5 * s["U2"]


def joint(do_x=None):
    # exact distribution of (W, Z, X, Y), hidden U1, U2 summed out
    table = {}
    for bits in itertools.product((0, 1), repeat=len(NODES)):
        s = dict(zip(NODES, bits))
        pr = 1.0
        for v in NODES:
            if v == "X" and do_x is not None:
                pr *= 1.0 if s["X"] == do_x else 0.0
            else:
                q = p_one(v, s)
                pr *= q if s[v] == 1 else 1.0 - q
        key = (s["W"], s["Z"], s["X"], s["Y"])
        table[key] = table.get(key, 0.0) + pr
    return table


def prob(table, **fix):
    idx = {"W": 0, "Z": 1, "X": 2, "Y": 3}
    return sum(p for k, p in table.items()
               if all(k[idx[n]] == val for n, val in fix.items()))


def cut(cut_in=(), cut_out=()):
    # remove arrows pointing into cut_in and arrows leaving cut_out
    return [(a, b) for a, b in EDGES if b not in cut_in and a not in cut_out]


def d_separated(edges, xs, ys, zs):
    # moralised ancestral graph test
    xs, ys, zs = set(xs), set(ys), set(zs)
    anc, stack = set(), list(xs | ys | zs)
    while stack:
        n = stack.pop()
        if n not in anc:
            anc.add(n)
            stack += [a for a, b in edges if b == n]
    und = {n: set() for n in anc}
    for a, b in edges:
        if a in anc and b in anc:
            und[a].add(b)
            und[b].add(a)
    for c in anc:
        pa = [a for a, b in edges if b == c and a in anc]
        for i in range(len(pa)):
            for j in range(i + 1, len(pa)):
                und[pa[i]].add(pa[j])
                und[pa[j]].add(pa[i])
    seen, stack = set(), list(xs)
    while stack:
        n = stack.pop()
        if n in seen or n in zs:
            continue
        if n in ys:
            return False
        seen.add(n)
        stack += list(und[n])
    return True


print("Rule conditions checked on the graph (True means the rule applies)")
checks = [
    ("step 1, rule 3: drop do(z) from P(y|do(x),do(z))", cut(cut_in=("X", "Z")), "Y", "Z", ["X"]),
    ("step 2, rule 2: P(y|do(z),do(x)) = P(y|do(z),x)", cut(cut_in=("Z",), cut_out=("X",)), "Y", "X", ["Z"]),
    ("step 4a, rule 2: P(x,y|do(z),w) = P(x,y|z,w)", cut(cut_out=("Z",)), "XY", "Z", ["W"]),
    ("step 4b, rule 3: P(w|do(z)) = P(w)", cut(cut_in=("Z",)), "W", "Z", []),
    ("shortcut, rule 2: P(y|do(x)) = P(y|x)", cut(cut_out=("X",)), "Y", "X", []),
]
for name, g, a, b, c in checks:
    print(f"  {name:50s} {d_separated(g, list(a), list(b), c)}")

obs = joint()
truth = {x: prob(joint(do_x=x), Y=1) for x in (0, 1)}
print("\nExact results (enumeration, no sampling)")
print(f"  true P(Y=1|do(X=1)) = {truth[1]:.4f}, P(Y=1|do(X=0)) = {truth[0]:.4f}, effect = {truth[1] - truth[0]:+.4f}")


def derived(table, x, z):
    # sum_w P(x, y=1 | z, w) P(w)  /  sum_w P(x | z, w) P(w)
    num = den = 0.0
    for w in (0, 1):
        pw = prob(table, W=w)
        pzw = prob(table, W=w, Z=z)
        num += prob(table, W=w, Z=z, X=x, Y=1) / pzw * pw
        den += prob(table, W=w, Z=z, X=x) / pzw * pw
    return num / den


for z in (0, 1):
    d1, d0 = derived(obs, 1, z), derived(obs, 0, z)
    print(f"  derived formula with z={z}: do(X=1) {d1:.4f}, do(X=0) {d0:.4f}, effect {d1 - d0:+.4f}")
naive = prob(obs, X=1, Y=1) / prob(obs, X=1) - prob(obs, X=0, Y=1) / prob(obs, X=0)
print(f"  naive P(Y=1|X=1) - P(Y=1|X=0) = {naive:+.4f}")


def adjusted(table, names):
    # sum_c P(y=1 | x, c) P(c) for each x, over observed sets c
    eff = []
    for x in (1, 0):
        tot = 0.0
        for vals in itertools.product((0, 1), repeat=len(names)):
            c = dict(zip(names, vals))
            tot += prob(table, X=x, Y=1, **c) / prob(table, X=x, **c) * prob(table, **c)
        eff.append(tot)
    return eff[0] - eff[1]


print("  covariate adjustment (no set passes the back-door criterion):")
for names in (["W"], ["Z"], ["W", "Z"]):
    bd = d_separated(cut(cut_out=("X",)), ["X"], ["Y"], names)
    print(f"    adjust for {{{','.join(names)}}}: back-door {bd}, effect {adjusted(obs, names):+.4f}")

print("\nFinite samples: 300 data sets of n = 20000, plug-in estimates of the effect")
rng = np.random.default_rng(2006)
est = {"derived z=1": [], "derived z=0": [], "naive": []}
for _ in range(300):
    n = 20000
    u1 = rng.random(n) < 0.5
    u2 = rng.random(n) < 0.5
    w = rng.random(n) < 0.1 + 0.4 * u1 + 0.4 * u2
    z = rng.random(n) < 0.2 + 0.6 * w
    x = rng.random(n) < 0.1 + 0.5 * z + 0.3 * u1
    y = rng.random(n) < 0.1 + 0.3 * x + 0.5 * u2
    counts = {}
    for key in itertools.product((0, 1), repeat=4):
        m = (w == key[0]) & (z == key[1]) & (x == key[2]) & (y == key[3])
        counts[key] = m.sum() / n
    est["derived z=1"].append(derived(counts, 1, 1) - derived(counts, 0, 1))
    est["derived z=0"].append(derived(counts, 1, 0) - derived(counts, 0, 0))
    est["naive"].append(y[x].mean() - y[~x].mean())
print("  estimator      mean      sd")
for k, v in est.items():
    print(f"  {k:12s}  {np.mean(v):+.4f}   {np.std(v, ddof=1):.4f}")
