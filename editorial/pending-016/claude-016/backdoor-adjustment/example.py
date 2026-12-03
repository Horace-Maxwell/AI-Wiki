# Back-door adjustment on a synthetic binary causal graph (original toy model, not real data).
import itertools

import numpy as np

# Graph: A -> X, A -> C, B -> C, B -> Y, C -> X, C -> Y, Q -> X,
#        X -> M, M -> Y, X -> Y, P -> Y, Y -> D
PARENTS = {
    "A": [], "B": [], "Q": [], "P": [],
    "C": ["A", "B"],
    "X": ["A", "C", "Q"],
    "M": ["X"],
    "Y": ["X", "M", "B", "C", "P"],
    "D": ["Y"],
}
ORDER = ["A", "B", "Q", "P", "C", "X", "M", "Y", "D"]


def p_one(v, val):
    # P(v = 1 | parents), linear in the parents
    if v in ("A", "B", "Q", "P"):
        return 0.5
    if v == "C":
        return 0.1 + 0.4 * val["A"] + 0.4 * val["B"]
    if v == "X":
        return 0.1 + 0.3 * val["A"] + 0.3 * val["C"] + 0.25 * val["Q"]
    if v == "M":
        return 0.2 + 0.6 * val["X"]
    if v == "Y":
        return (0.02 + 0.1 * val["X"] + 0.2 * val["M"] + 0.15 * val["B"]
                + 0.1 * val["C"] + 0.4 * val["P"])
    if v == "D":
        return 0.2 + 0.6 * val["Y"]


def joint(do_x=None):
    # exact joint distribution by enumeration; do_x replaces X's mechanism
    table = []
    for bits in itertools.product((0, 1), repeat=len(ORDER)):
        val = dict(zip(ORDER, bits))
        pr = 1.0
        for v in ORDER:
            if v == "X" and do_x is not None:
                pr *= 1.0 if val["X"] == do_x else 0.0
            else:
                q = p_one(v, val)
                pr *= q if val[v] == 1 else 1 - q
        if pr > 0:
            table.append((val, pr))
    return table


def prob(table, cond):
    return sum(p for val, p in table if all(val[k] == x for k, x in cond.items()))


def adjusted_effect(table, Z):
    # sum_z [P(Y=1|X=1,z) - P(Y=1|X=0,z)] P(z)
    total = 0.0
    for zv in itertools.product((0, 1), repeat=len(Z)):
        z = dict(zip(Z, zv))
        pz = prob(table, z)
        diff = 0.0
        for x, sign in ((1, 1), (0, -1)):
            num = prob(table, {**z, "X": x, "Y": 1})
            den = prob(table, {**z, "X": x})
            diff += sign * num / den
        total += diff * pz
    return total


def descendants(v):
    out, stack = set(), [v]
    while stack:
        u = stack.pop()
        for w, ps in PARENTS.items():
            if u in ps and w not in out:
                out.add(w)
                stack.append(w)
    return out


def d_separated(parents, xs, ys, zs):
    # moralize the ancestral graph of xs | ys | zs, delete zs, test connectivity
    anc, stack = set(), list(xs | ys | zs)
    while stack:
        u = stack.pop()
        if u not in anc:
            anc.add(u)
            stack.extend(parents[u])
    nbr = {u: set() for u in anc}
    for u in anc:
        ps = [p for p in parents[u] if p in anc]
        for p in ps:
            nbr[u].add(p)
            nbr[p].add(u)
        for p1, p2 in itertools.combinations(ps, 2):
            nbr[p1].add(p2)
            nbr[p2].add(p1)
    seen, stack = set(), [x for x in xs if x not in zs]
    while stack:
        u = stack.pop()
        if u in seen or u in zs:
            continue
        seen.add(u)
        if u in ys:
            return False
        stack.extend(nbr[u])
    return True


def backdoor_ok(Z):
    if set(Z) & descendants("X"):
        return False
    cut = {v: [p for p in ps if not (p == "X")] for v, ps in PARENTS.items()}
    return d_separated(cut, {"X"}, {"Y"}, set(Z))


obs = joint()
p1 = prob(joint(1), {"Y": 1})
p0 = prob(joint(0), {"Y": 1})
true_ace = p1 - p0
naive = prob(obs, {"X": 1, "Y": 1}) / prob(obs, {"X": 1}) - prob(obs, {"X": 0, "Y": 1}) / prob(obs, {"X": 0})
print("Exact computation on the joint distribution (no sampling)")
print(f"  P(Y=1|do(X=1)) = {p1:.4f}, P(Y=1|do(X=0)) = {p0:.4f}, true effect = {true_ace:+.4f}"
      "  (= 0.1 direct + 0.2 * 0.6 via M)")
print(f"  naive P(Y=1|X=1) - P(Y=1|X=0) = {naive:+.4f}")
print("  set Z            back-door?   adjusted effect   error")
candidates = [[], ["A"], ["B"], ["C"], ["A", "B"], ["A", "C"], ["B", "C"], ["A", "B", "C"],
              ["A", "C", "P"], ["A", "C", "Q"], ["A", "C", "M"], ["B", "C", "D"], ["Q"], ["P"]]
for Z in candidates:
    est = adjusted_effect(obs, Z)
    name = "{" + ",".join(Z) + "}"
    err = round(est - true_ace, 10) + 0.0
    print(f"  {name:16s} {str(backdoor_ok(Z)):12s} {est:+.4f}           {err:+.4f}")
print(f"  parents of X, {{A,C,Q}}: back-door {backdoor_ok(['A', 'C', 'Q'])}")

print("\nFinite samples: 300 data sets of n = 4000, plug-in adjustment formula")
rng = np.random.default_rng(1993)


def sample(n):
    s = {}
    for v in ORDER:
        val = {k: s[k] for k in s}
        q = p_one(v, val) if v not in ("A", "B", "Q", "P") else np.full(n, 0.5)
        s[v] = (rng.random(n) < q).astype(int)
    return s


def plug_in(s, Z):
    if not Z:
        return s["Y"][s["X"] == 1].mean() - s["Y"][s["X"] == 0].mean()
    key = np.zeros(len(s["X"]), dtype=int)
    for v in Z:
        key = key * 2 + s[v]
    total = 0.0
    for k in np.unique(key):
        m = key == k
        y1 = s["Y"][m & (s["X"] == 1)]
        y0 = s["Y"][m & (s["X"] == 0)]
        total += (y1.mean() - y0.mean()) * m.mean()
    return total


sets = [["A", "C"], ["B", "C"], ["A", "C", "P"], ["A", "C", "Q"], ["C"]]
est = {tuple(Z): [] for Z in sets}
for _ in range(300):
    s = sample(4000)
    for Z in sets:
        est[tuple(Z)].append(plug_in(s, Z))
print("  set Z        mean estimate   sd across data sets")
for Z in sets:
    e = np.array(est[tuple(Z)])
    print(f"  {'{' + ','.join(Z) + '}':12s} {e.mean():+.4f}         {e.std(ddof=1):.4f}")
