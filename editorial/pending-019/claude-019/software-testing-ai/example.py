# Testing a tiny function four ways: input generation, mutation testing,
# flaky-test reruns and test prioritization. Everything is synthetic.
import random
import numpy as np

LO, HI = -20, 200          # integer input range for each side
BRANCHES = [(d, o) for d in range(5) for o in (True, False)]


def triangle_traced(a, b, c):
    """Classify a triangle; record each decision outcome and its distance."""
    trace = []

    def decide(d, cond, dist_true):
        trace.append((d, cond, dist_true))
        return cond

    if decide(0, a <= 0 or b <= 0 or c <= 0, max(0, min(a, b, c))):
        return "invalid", trace
    if decide(1, a + b <= c or a + c <= b or b + c <= a,
              max(0, min(a + b - c, a + c - b, b + c - a))):
        return "not a triangle", trace
    if decide(2, a == b and b == c, abs(a - b) + abs(b - c)):
        return "equilateral", trace
    if decide(3, a == b or b == c or a == c,
              min(abs(a - b), abs(b - c), abs(a - c))):
        return "isosceles", trace
    x, y, z = sorted((a, b, c))
    if decide(4, x * x + y * y == z * z, abs(x * x + y * y - z * z)):
        return "right scalene", trace
    return "scalene", trace


def outcomes(trace):
    return {(d, o) for d, o, _ in trace}


def fitness(trace, target):
    """EvoSuite-style: approach level plus normalized branch distance."""
    d_t, o_t = target
    for d, o, dist in trace:
        if d == d_t:
            if o == o_t:
                return 0.0
            raw = dist if o_t else 1
            return raw / (raw + 1.0)
    return (d_t - trace[-1][0]) + 1.0


def mutate(rng, x):
    x = list(x)
    i = rng.randrange(3)
    r = rng.random()
    if r < 0.5:
        x[i] += rng.choice([-1, 1]) * rng.randint(1, 10)
    elif r < 0.8:
        x[i] = x[rng.randrange(3)]
    else:
        x[i] = rng.randint(LO, HI)
    return tuple(min(HI, max(LO, v)) for v in x)


def rand_input(rng):
    return tuple(rng.randint(LO, HI) for _ in range(3))


def random_testing(rng, budget):
    covered = set()
    for _ in range(budget):
        covered |= outcomes(triangle_traced(*rand_input(rng))[1])
    return covered


def coverage_guided(rng, budget):
    corpus, covered = [rand_input(rng)], set()
    covered |= outcomes(triangle_traced(*corpus[0])[1])
    for _ in range(budget - 1):
        x = mutate(rng, rng.choice(corpus))
        new = outcomes(triangle_traced(*x)[1]) - covered
        if new:
            covered |= new
            corpus.append(x)
    return covered


def search_based(rng, budget):
    x0 = rand_input(rng)
    corpus, covered, used = [x0], outcomes(triangle_traced(*x0)[1]), 1
    while used < budget:
        todo = [t for t in BRANCHES if t not in covered]
        if not todo:
            break
        t = todo[rng.randrange(len(todo))]
        x = min(corpus, key=lambda z: fitness(triangle_traced(*z)[1], t))
        fx = fitness(triangle_traced(*x)[1], t)
        for _ in range(100):
            if used >= budget or t in covered:
                break
            y = mutate(rng, x)
            used += 1
            tr = triangle_traced(*y)[1]
            if outcomes(tr) - covered:
                covered |= outcomes(tr)
                corpus.append(y)
            fy = fitness(tr, t)
            if fy <= fx:
                x, fx = y, fy
    return covered


print("1) branch coverage of triangle(), 10 branch outcomes, budget 2000 runs, 30 seeds")
hard = [((2, True), "equilateral"), ((4, True), "right scalene")]
for name, gen in [("random inputs", random_testing),
                  ("coverage-guided mutation", coverage_guided),
                  ("search-based (branch distance)", search_based)]:
    covs, hits = [], {h: 0 for h, _ in hard}
    for seed in range(30):
        cov = gen(random.Random(seed), 2000)
        covs.append(len(cov) / len(BRANCHES))
        for h, _ in hard:
            hits[h] += h in cov
    print("  %-31s mean coverage %.3f  equilateral hit %2d/30  right scalene hit %2d/30"
          % (name, np.mean(covs), hits[(2, True)], hits[(4, True)]))

SRC = '''
def triangle(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return "invalid"
    if a + b <= c or a + c <= b or b + c <= a:
        return "not a triangle"
    if a == b and b == c:
        return "equilateral"
    if a == b or b == c or a == c:
        return "isosceles"
    x, y, z = sorted((a, b, c))
    if x * x + y * y == z * z:
        return "right scalene"
    return "scalene"
'''
MUTATIONS = [
    ("a <= 0", "a < 0"), ("c <= 0", "c <= 1"), ("a + b <= c", "a + b < c"),
    ("b + c <= a", "b + c <= b"), ("a == b and b == c", "a == b or b == c"),
    ("a == b and b == c", "a == b and a == c"), ("or a == c:", ":"),
    ("x * x + y * y == z * z", "x * x + y * y >= z * z"),
    ("y * y == z * z", "y * y == z * y"), ('return "scalene"', 'return "isosceles"'),
]
EQUIVALENT = {5}


def compile_fn(src):
    env = {}
    exec(src, env)
    return env["triangle"]


original = compile_fn(SRC)
mutants = [compile_fn(SRC.replace(old, new, 1)) for old, new in MUTATIONS]
LABELS = {"invalid", "not a triangle", "equilateral", "isosceles", "right scalene", "scalene"}
covering_inputs = [(0, 5, 5), (1, 2, 9), (7, 7, 7), (5, 5, 8), (3, 4, 5), (4, 6, 7)]
boundary_inputs = [(5, 5, 0), (2, 3, 5), (5, 3, 2), (6, 4, 6)]
suites = {
    "A: covers all branches, checks label is valid":
        [(x, lambda out, x=x: out in LABELS) for x in covering_inputs],
    "B: same inputs, exact expected labels":
        [(x, lambda out, e=original(*x): out == e) for x in covering_inputs],
    "C: B plus boundary inputs, exact labels":
        [(x, lambda out, e=original(*x): out == e) for x in covering_inputs + boundary_inputs],
}
print("\n2) mutation testing: %d mutants, mutant %d is equivalent" % (len(mutants), min(EQUIVALENT)))
for name, suite in suites.items():
    cov = set()
    for x, _ in suite:
        cov |= outcomes(triangle_traced(*x)[1])
    killed = [i for i, m in enumerate(mutants) if any(not ok(m(*x)) for x, ok in suite)]
    alive = [i for i in range(len(mutants)) if i not in killed]
    ms_all = len(killed) / len(mutants)
    ms_adj = len(killed) / (len(mutants) - len(EQUIVALENT))
    print("  %-46s branch cov %.1f  killed %2d/%d  score %.2f (excl. equivalent %.2f)  alive %s"
          % (name, len(cov) / len(BRANCHES), len(killed), len(mutants), ms_all, ms_adj, alive))

print("\n3) flaky tests: rerun each test k times, flag it if outcomes disagree")
rng = np.random.default_rng(19)
pass_prob = np.array([1.0] * 270 + [0.0] * 6 + [0.5] * 8 + [0.9] * 8 + [0.99] * 8)
for k in [2, 5, 10, 30, 100]:
    runs = rng.random((len(pass_prob), k)) < pass_prob[:, None]
    mixed = runs.any(axis=1) & ~runs.all(axis=1)
    parts = []
    for p in [0.5, 0.9, 0.99]:
        grp = pass_prob == p
        theory = 1 - p ** k - (1 - p) ** k
        parts.append("p=%.2f %d/8 (theory %.2f)" % (p, mixed[grp].sum(), theory))
    false_flags = mixed[(pass_prob == 1.0) | (pass_prob == 0.0)].sum()
    print("  k=%3d  %s  stable tests flagged: %d" % (k, "  ".join(parts), false_flags))
print("  chance a test passing 10%% of runs fails 4 runs in a row: %.2f" % (0.9 ** 4))


def apfd(order, failing):
    n, m = len(order), len(failing)
    pos = {t: i + 1 for i, t in enumerate(order)}
    return 1 - sum(pos[t] for t in failing) / (n * m) + 1 / (2 * n)


print("\n4) test prioritization over 200 CI cycles, 50 tests (APFD, higher is better)")
rng = np.random.default_rng(7)
fail_rate = np.where(rng.random(50) < 0.2, rng.uniform(0.05, 0.3, 50), 0.002)
history = np.zeros(50)
scores = {"random order": [], "most past failures first": [], "ideal (failing first)": []}
for cycle in range(200):
    failing = set(np.flatnonzero(rng.random(50) < fail_rate).tolist())
    if failing:
        orders = {
            "random order": list(rng.permutation(50)),
            "most past failures first": list(np.argsort(-history, kind="stable")),
            "ideal (failing first)": sorted(range(50), key=lambda t: t not in failing),
        }
        for name, order in orders.items():
            scores[name].append(apfd(order, failing))
    for t in failing:
        history[t] += 1
print("  cycles with at least one failure: %d" % len(scores["random order"]))
for name, s in scores.items():
    print("  %-26s mean APFD %.3f" % (name, np.mean(s)))
