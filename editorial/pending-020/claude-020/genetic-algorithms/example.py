# Synthetic toy experiments: a bit-string GA on OneMax and concatenated traps, with and without
# crossover, and the effect of tournament size on diversity. numpy only.
import numpy as np

L = 40
K = 4
DELTA = 0.25
GENS = 100
SEEDS = range(20)
SCATTER = np.arange(L).reshape(K, L // K).T.ravel()


def onemax(pop):
    return pop.sum(axis=1).astype(float)


def trap_blocks(pop):
    u = pop.reshape(pop.shape[0], L // K, K).sum(axis=2)
    return np.where(u == K, 1.0, (1.0 - DELTA) * (1.0 - u / (K - 1))), u


def trap(pop):
    return trap_blocks(pop)[0].sum(axis=1)


def trap_scattered(pop):
    return trap(pop[:, SCATTER])


def tournament(rng, fit, n, size):
    idx = rng.integers(0, len(fit), size=(n, size))
    return idx[np.arange(n), np.argmax(fit[idx], axis=1)]


def run_ga(rng, fitness, optimum, crossover, pm, size=2, pop_size=100, length=L, gens=GENS, track=False):
    pop = (rng.random((pop_size, length)) < 0.5).astype(np.int8)
    fit = fitness(pop)
    history = []
    for g in range(gens + 1):
        if track:
            p = pop.mean(axis=0)
            history.append(float(np.mean((p == 0) | (p == 1))))
        if fit.max() >= optimum - 1e-9:
            return g, pop[np.argmax(fit)], history
        if g == gens:
            break
        parents = pop[tournament(rng, fit, pop_size, size)]
        a, b = parents[0::2], parents[1::2]
        if crossover == "one-point":
            cut = rng.integers(1, length, size=(len(a), 1))
            mask = np.arange(length)[None, :] < cut
        elif crossover == "uniform":
            mask = rng.random(a.shape) < 0.5
        else:
            mask = np.ones(a.shape, dtype=bool)
        kids = np.vstack([np.where(mask, a, b), np.where(mask, b, a)])
        flips = rng.random(kids.shape) < pm
        pop = np.where(flips, 1 - kids, kids).astype(np.int8)
        fit = fitness(pop)
    return None, pop[np.argmax(fit)], history


def report(label, fitness, optimum, cx, pop_size, seed0, blocks=None):
    gens_needed, scores = [], []
    for s in SEEDS:
        rng = np.random.default_rng(seed0 + s)
        g, best, _ = run_ga(rng, fitness, optimum, cx, 1.0 / L, pop_size=pop_size)
        if g is not None:
            gens_needed.append(g)
        scores.append(blocks(best) if blocks else best.sum())
    mean_g = f"{np.mean(gens_needed):5.1f}" if gens_needed else "  n/a"
    print(f"{label:28s} solved {len(gens_needed):2d}/20  mean generations when solved {mean_g}  mean score of best {np.mean(scores):5.2f}")


print(f"Part 1: OneMax, L={L}, population 100, binary tournament, mutation 1/L, at most {GENS} generations, 20 seeds")
for cx in ["one-point", "uniform", "none"]:
    report(f"crossover={cx}", onemax, L, cx, 100, 2000)

print()
print(f"Part 2: concatenated trap, {L // K} blocks of k={K}, delta={DELTA}; score = blocks set to all ones (max {L // K})")
tight = lambda x: int(np.sum(trap_blocks(x[None, :])[1] == K))
loose = lambda x: int(np.sum(trap_blocks(x[None, SCATTER])[1] == K))
for pop_size in [100, 400]:
    for cx in ["one-point", "uniform", "none"]:
        report(f"pop {pop_size} crossover={cx}", trap, L // K, cx, pop_size, 4000, tight)
report("pop 400 one-point, scattered", trap_scattered, L // K, "one-point", 400, 4000, loose)

print()
print("Part 3: selection pressure, OneMax L=60, population 40, one-point crossover, NO mutation, 20 seeds")
for size in [2, 4, 8]:
    solved, fixed10, finals = 0, [], []
    for s in SEEDS:
        rng = np.random.default_rng(3000 + s)
        g, best, hist = run_ga(rng, onemax, 60, "one-point", 0.0, size=size, pop_size=40, length=60, gens=60, track=True)
        solved += g is not None
        fixed10.append(hist[min(10, len(hist) - 1)])
        finals.append(best.sum())
    print(f"tournament size {size}: solved {solved:2d}/20  share of loci fixed at generation 10 {np.mean(fixed10):.3f}  mean final best {np.mean(finals):5.2f}")
