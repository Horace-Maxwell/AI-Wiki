import random
import numpy as np

FUNCS = {"+": 2, "-": 2, "*": 2, "%": 2}
X = np.round(np.arange(-1.0, 1.0001, 0.1), 1)
CLEAN = X ** 4 + X ** 3 + X ** 2 + X
NOISY = CLEAN + np.random.default_rng(0).normal(0.0, 0.05, X.size)
X_TEST = np.linspace(-1.0, 1.0, 201)


def rand_terminal(rng):
    return "x" if rng.random() < 0.5 else round(rng.uniform(-1.0, 1.0), 2)


def gen(rng, depth, method):
    n_terms, n_funcs = 2, len(FUNCS)
    if depth == 0 or (method == "grow" and rng.random() < n_terms / (n_terms + n_funcs)):
        return rand_terminal(rng)
    op = rng.choice(list(FUNCS))
    return (op, gen(rng, depth - 1, method), gen(rng, depth - 1, method))


def ramped_half_and_half(rng, size, min_d=2, max_d=6):
    pop = []
    depths = list(range(min_d, max_d + 1))
    for i in range(size):
        method = "full" if i % 2 == 0 else "grow"
        pop.append(gen(rng, depths[(i // 2) % len(depths)], method))
    return pop


def evaluate(t, x):
    if isinstance(t, tuple):
        a, b = evaluate(t[1], x), evaluate(t[2], x)
        if t[0] == "+":
            return a + b
        if t[0] == "-":
            return a - b
        if t[0] == "*":
            return a * b
        safe = np.abs(b) > 1e-9
        return np.where(safe, a / np.where(safe, b, 1.0), 1.0)
    if t == "x":
        return x
    return np.full_like(x, t)


def size(t):
    return 1 + size(t[1]) + size(t[2]) if isinstance(t, tuple) else 1


def paths(t, path=()):
    out = [(path, isinstance(t, tuple))]
    if isinstance(t, tuple):
        out += paths(t[1], path + (1,)) + paths(t[2], path + (2,))
    return out


def get(t, path):
    for i in path:
        t = t[i]
    return t


def put(t, path, new):
    if not path:
        return new
    parts = list(t)
    parts[path[0]] = put(t[path[0]], path[1:], new)
    return tuple(parts)


def pick_point(rng, t):
    ps = paths(t)
    inner = [p for p, is_f in ps if is_f]
    leaves = [p for p, is_f in ps if not is_f]
    if inner and rng.random() < 0.9:
        return rng.choice(inner)
    return rng.choice(leaves)


def crossover(rng, a, b):
    return put(a, pick_point(rng, a), get(b, pick_point(rng, b)))


def mutate(rng, a):
    return put(a, rng.choice(paths(a))[0], gen(rng, rng.randint(1, 3), "grow"))


def error(t, target):
    with np.errstate(all="ignore"):
        out = evaluate(t, X)
    e = float(np.sum(np.abs(out - target)))
    return e if np.isfinite(e) else 1e9


def show(t):
    if isinstance(t, tuple):
        return f"({t[0]} {show(t[1])} {show(t[2])})"
    return str(t)


def run(seed, max_size=None, parsimony=0.0, pop_size=200, gens=30):
    rng = random.Random(seed)
    pop = ramped_half_and_half(rng, pop_size)
    history = []
    for g in range(gens + 1):
        errs = [error(t, NOISY) for t in pop]
        fit = [e + parsimony * size(t) for e, t in zip(errs, pop)]
        best = min(range(pop_size), key=lambda i: errs[i])
        history.append((g, errs[best], float(np.mean([size(t) for t in pop]))))
        if g == gens:
            break

        def tournament():
            return pop[min(rng.sample(range(pop_size), 4), key=lambda i: fit[i])]

        new = [pop[best]]
        while len(new) < pop_size:
            r = rng.random()
            for _ in range(20):
                if r < 0.9:
                    child = crossover(rng, tournament(), tournament())
                elif r < 0.95:
                    child = mutate(rng, tournament())
                else:
                    child = tournament()
                if max_size is None or size(child) <= max_size:
                    break
            else:
                child = tournament()
            new.append(child)
        pop = new
    return pop[best], history


settings = [
    ("A: no size limit", dict()),
    ("B: size limit 25 nodes", dict(max_size=25)),
    ("C: parsimony pressure c = 0.02", dict(parsimony=0.02)),
]
print("Target x^4 + x^3 + x^2 + x on 21 points in [-1, 1], noise sd 0.05, population 200, 30 generations")
print(f"error of the true formula on the noisy data: {np.sum(np.abs(CLEAN - NOISY)):.3f}")
for label, kw in settings:
    print()
    print(label)
    print("  gen  best_error  mean_size")
    for seed in [1]:
        best, hist = run(seed, **kw)
        for g, e, s in hist:
            if g % 10 == 0:
                print(f"  {g:>3}  {e:>10.3f}  {s:>9.1f}")
        dev = float(np.max(np.abs(evaluate(best, X_TEST) - (X_TEST ** 4 + X_TEST ** 3 + X_TEST ** 2 + X_TEST))))
        print(f"  best size {size(best)}, max |best - target| on 201 test points = {dev:.3f}")
        expr = show(best)
        print(f"  best: {expr if len(expr) <= 160 else expr[:157] + '...'}")

print()
print("Generation 30, seeds 10-14: mean tree size / best error")
for label, kw in settings:
    finals = [run(s, **kw)[1][-1] for s in range(10, 15)]
    print(f"  {label:<32} " + " ".join(f"{h[2]:6.1f}/{h[1]:.3f}" for h in finals))
