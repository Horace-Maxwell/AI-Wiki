import heapq
import itertools
import math
from collections import Counter

import numpy as np

VARS = ("p", "q", "r")
TYPES = ("assumption", "intro", "split", "left", "right", "apply", "destruct", "cases")


def show(f):
    if f[0] == "v":
        return f[1]
    sym = {"imp": "->", "and": "&", "or": "|"}[f[0]]
    return "(" + show(f[1]) + " " + sym + " " + show(f[2]) + ")"


def random_formula(rng, depth):
    if depth == 0 or rng.random() < 0.25:
        return ("v", VARS[rng.integers(len(VARS))])
    op = ("imp", "imp", "and", "or")[rng.integers(4)]
    return (op, random_formula(rng, depth - 1), random_formula(rng, depth - 1))


def value(f, env):
    if f[0] == "v":
        return env[f[1]]
    a, b = value(f[1], env), value(f[2], env)
    return {"imp": (not a) or b, "and": a and b, "or": a or b}[f[0]]


def tautology(f):
    for bits in itertools.product((False, True), repeat=len(VARS)):
        if not value(f, dict(zip(VARS, bits))):
            return False
    return True


def candidates(seq):
    hyps, g = seq
    out = []
    if g in hyps:
        out.append((("assumption",), []))
    if g[0] == "imp":
        out.append((("intro",), [(hyps | {g[1]}, g[2])]))
    if g[0] == "and":
        out.append((("split",), [(hyps, g[1]), (hyps, g[2])]))
    if g[0] == "or":
        out.append((("left",), [(hyps, g[1])]))
        out.append((("right",), [(hyps, g[2])]))
    for h in sorted(hyps, key=show):
        if h[0] == "imp" and h[2] == g:
            out.append((("apply", h), [(hyps, h[1])]))
        if h[0] == "and":
            out.append((("destruct", h), [((hyps - {h}) | {h[1], h[2]}, g)]))
        if h[0] == "or":
            rest = hyps - {h}
            out.append((("cases", h), [(rest | {h[1]}, g), (rest | {h[2]}, g)]))
    return out


def feature(seq):
    hyps, g = seq
    return (g[0], g in hyps)


def probs(seq, cands, table):
    if table is None:
        return [1.0 / len(cands)] * len(cands)
    f = feature(seq)
    kinds = Counter(t[0] for t, _ in cands)
    w = {k: table[(f, k)] + 0.5 for k in kinds}
    z = sum(w.values())
    return [w[t[0]] / z / kinds[t[0]] for t, _ in cands]


def search(theorem, table=None, budget=300):
    tie = itertools.count()
    start = ((frozenset(), theorem),)
    queue = [(0.0, next(tie), start, ())]
    seen = set()
    expanded = 0
    while queue and expanded < budget:
        cost, _, state, script = heapq.heappop(queue)
        if state in seen:
            continue
        seen.add(state)
        expanded += 1
        cands = candidates(state[0])
        if not cands:
            continue
        for (tac, subgoals), pr in zip(cands, probs(state[0], cands, table)):
            new = tuple(subgoals) + state[1:]
            if not new:
                return script + (tac,), expanded
            heapq.heappush(queue, (cost - math.log(pr), next(tie), new, script + (tac,)))
    return None, expanded


def check(theorem, script):
    goals = [(frozenset(), theorem)]
    steps = []
    for tac in script:
        if not goals:
            return False, steps
        hyps, g = goals.pop(0)
        kind = tac[0]
        if kind == "assumption" and g in hyps:
            new = []
        elif kind == "intro" and g[0] == "imp":
            new = [(hyps | {g[1]}, g[2])]
        elif kind == "split" and g[0] == "and":
            new = [(hyps, g[1]), (hyps, g[2])]
        elif kind == "left" and g[0] == "or":
            new = [(hyps, g[1])]
        elif kind == "right" and g[0] == "or":
            new = [(hyps, g[2])]
        elif kind == "apply" and tac[1] in hyps and tac[1][0] == "imp" and tac[1][2] == g:
            new = [(hyps, tac[1][1])]
        elif kind == "destruct" and tac[1] in hyps and tac[1][0] == "and":
            new = [((hyps - {tac[1]}) | {tac[1][1], tac[1][2]}, g)]
        elif kind == "cases" and tac[1] in hyps and tac[1][0] == "or":
            rest = hyps - {tac[1]}
            new = [(rest | {tac[1][1]}, g), (rest | {tac[1][2]}, g)]
        else:
            return False, steps
        steps.append(((hyps, g), kind))
        goals = new + goals
    return not goals, steps


def theorems(seed, n, exclude=()):
    rng = np.random.default_rng(seed)
    found = []
    while len(found) < n:
        f = random_formula(rng, 4)
        if f[0] != "v" and tautology(f) and f not in found and f not in exclude:
            found.append(f)
    return found


train = theorems(19, 150)
test = theorems(2019, 150, exclude=train)
print("training tautologies:", len(train), "| test tautologies:", len(test))

table = Counter()
train_solved = 0
for thm in train:
    script, _ = search(thm)
    if script is not None:
        ok, steps = check(thm, script)
        assert ok
        train_solved += 1
        for seq, kind in steps:
            table[(feature(seq), kind)] += 1
print("training proofs found by uniform search:", train_solved)
print("learned counts for goal shape (imp, not in hyps):",
      {k: table[(("imp", False), k)] for k in TYPES if table[(("imp", False), k)]})
print("learned counts for goal shape (v, in hyps):",
      {k: table[(("v", True), k)] for k in TYPES if table[(("v", True), k)]})

results = {}
for name, tab in (("uniform", None), ("learned", table)):
    rows = []
    for thm in test:
        script, cost = search(thm, tab)
        ok = script is not None and check(thm, script)[0]
        rows.append((script is not None, ok, cost, 0 if script is None else len(script)))
    results[name] = rows
    solved = sum(r[0] for r in rows)
    verified = sum(r[1] for r in rows)
    print(f"{name:8s} solved {solved}/{len(test)}, verified {verified}, "
          f"total expansions {sum(r[2] for r in rows)}")

for name in ("uniform", "learned"):
    failed = [r for r in results[name] if not r[0]]
    print(f"{name:8s} unsolved: {sum(r[2] < 300 for r in failed)} with the search space exhausted, "
          f"{sum(r[2] >= 300 for r in failed)} with the budget of 300 expansions used up")

both = [i for i in range(len(test)) if results["uniform"][i][0] and results["learned"][i][0]]
mean_u = np.mean([results["uniform"][i][2] for i in both])
mean_l = np.mean([results["learned"][i][2] for i in both])
print(f"solved by both: {len(both)}; mean expansions uniform {mean_u:.1f}, learned {mean_l:.1f}")
print(f"mean proof length on those: uniform {np.mean([results['uniform'][i][3] for i in both]):.2f}, "
      f"learned {np.mean([results['learned'][i][3] for i in both]):.2f}")

example = max(both, key=lambda i: results["uniform"][i][2])
script, _ = search(test[example], table)
print("example theorem:", show(test[example]))
print("  uniform expansions", results["uniform"][example][2], "| learned expansions",
      results["learned"][example][2])
print("  learned proof:", " ; ".join(t[0] if len(t) == 1 else t[0] + " " + show(t[1]) for t in script))

bad = list(script)
k = next(i for i, t in enumerate(bad) if t[0] == "apply")
bad[k] = ("assumption",)
print("checker on the learned proof:", check(test[example], script)[0])
print(f"checker after replacing step {k + 1} ('apply') with 'assumption':", check(test[example], tuple(bad))[0])
print("checker on the proof with its last step deleted:", check(test[example], script[:-1])[0])

peirce = ("imp", ("imp", ("imp", ("v", "p"), ("v", "q")), ("v", "p")), ("v", "p"))
script, cost = search(peirce, table, budget=2000)
print("Peirce's law", show(peirce), "| tautology:", tautology(peirce),
      "| proof found:", script is not None, "| expansions:", cost)
