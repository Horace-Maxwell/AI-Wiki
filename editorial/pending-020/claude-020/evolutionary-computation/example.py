# Synthetic toy comparison: random search, a hill climber and a (mu+lambda) EA on Rastrigin,
# plus an exact no-free-lunch count on a 4-point search space. numpy and standard library only.
import itertools
import numpy as np

DIM = 10
LOW, HIGH = -5.12, 5.12
BUDGET = 5000
SEEDS = range(20)


def rastrigin(x):
    x = np.atleast_2d(x)
    return 10.0 * x.shape[1] + np.sum(x * x - 10.0 * np.cos(2.0 * np.pi * x), axis=1)


def random_search(rng):
    x = rng.uniform(LOW, HIGH, size=(BUDGET, DIM))
    return rastrigin(x).min()


def hill_climber(rng, step=0.3):
    x = rng.uniform(LOW, HIGH, size=DIM)
    fx = rastrigin(x)[0]
    for _ in range(BUDGET - 1):
        y = np.clip(x + step * rng.standard_normal(DIM), LOW, HIGH)
        fy = rastrigin(y)[0]
        if fy < fx:
            x, fx = y, fy
    return fx


def mu_plus_lambda(rng, mu=10, lam=40, step=0.3):
    pop = rng.uniform(LOW, HIGH, size=(mu, DIM))
    fit = rastrigin(pop)
    used = mu
    while used + lam <= BUDGET:
        a = rng.integers(0, mu, size=lam)
        b = rng.integers(0, mu, size=lam)
        mask = rng.random((lam, DIM)) < 0.5
        kids = np.where(mask, pop[a], pop[b])
        kids = np.clip(kids + step * rng.standard_normal((lam, DIM)), LOW, HIGH)
        kfit = rastrigin(kids)
        used += lam
        allpop = np.vstack([pop, kids])
        allfit = np.concatenate([fit, kfit])
        keep = np.argsort(allfit, kind="stable")[:mu]
        pop, fit = allpop[keep], allfit[keep]
    return fit.min(), used


print("Part 1: Rastrigin, dimension", DIM, "minimum 0, budget", BUDGET, "evaluations, 20 seeds")
rows = {}
for name in ["random search", "hill climber", "(10+40) EA"]:
    vals = []
    for s in SEEDS:
        rng = np.random.default_rng(1000 + s)
        if name == "random search":
            vals.append(random_search(rng))
        elif name == "hill climber":
            vals.append(hill_climber(rng))
        else:
            v, used = mu_plus_lambda(rng)
            vals.append(v)
    vals = np.array(vals)
    rows[name] = vals
    print(f"{name:14s} mean best {vals.mean():6.2f}  sd {vals.std(ddof=1):5.2f}  min {vals.min():6.2f}  max {vals.max():6.2f}")
print("EA evaluations actually used:", used)
wins = int(np.sum(rows["(10+40) EA"] < rows["hill climber"]))
print("seeds where EA beat hill climber:", wins, "of", len(SEEDS))

print()
print("Part 2: no-free-lunch check on a tiny finite space")
X = [0, 1, 2, 3]
Y = [0, 1, 2]
M = 2


def alg_sweep(f):
    return [f[0], f[1]]


def alg_adaptive(f):
    first = f[3]
    second = f[2] if first >= 1 else f[0]
    return [first, second]


funcs = list(itertools.product(Y, repeat=len(X)))
print("number of cost functions:", len(funcs))
for name, alg in [("fixed sweep", alg_sweep), ("adaptive", alg_adaptive)]:
    hist = {y: 0 for y in Y}
    for f in funcs:
        hist[max(alg(f))] += 1
    print(f"{name:12s} best-after-{M} histogram over all functions:", hist)

increasing = [f for f in funcs if all(f[i] <= f[i + 1] for i in range(len(X) - 1))]
others = [f for f in funcs if f not in increasing]
for name, alg in [("fixed sweep", alg_sweep), ("adaptive", alg_adaptive)]:
    a = np.mean([max(alg(f)) for f in increasing])
    b = np.mean([max(alg(f)) for f in others])
    print(f"{name:12s} mean best on {len(increasing)} nondecreasing f: {a:.3f}; on the other {len(others)}: {b:.3f}")
