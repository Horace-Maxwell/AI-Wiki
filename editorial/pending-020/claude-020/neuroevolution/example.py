import numpy as np

# Synthetic toy: evolve the 9 weights of a fixed 2-2-1 network on XOR.
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
T = np.array([0, 1, 1, 0], dtype=float)
N_W = 9            # 2x2 input weights + 2 hidden biases + 2 output weights + 1 output bias
BUDGET = 2000      # network evaluations allowed per run
RUNS = 100
INIT_SD = 1.0


def forward(w):
    h = np.tanh(X @ w[0:4].reshape(2, 2) + w[4:6])
    return 1.0 / (1.0 + np.exp(-(h @ w[6:8] + w[8])))


def mse(w):
    return float(np.mean((forward(w) - T) ** 2))


def solved(w):
    return bool(np.max(np.abs(forward(w) - T)) < 0.4)


def random_search(rng, sd=INIT_SD):
    for e in range(1, BUDGET + 1):
        if solved(rng.normal(0.0, sd, N_W)):
            return e
    return None


def simple_ga(rng, pop=50, parents=10, sigma=0.5):
    # Truncation selection, Gaussian mutation, one elite, no crossover.
    P = rng.normal(0.0, INIT_SD, (pop, N_W))
    evals = 0
    while True:
        fit = np.empty(pop)
        for i in range(pop):
            evals += 1
            if solved(P[i]):
                return evals
            fit[i] = -mse(P[i])
            if evals >= BUDGET:
                return None
        order = np.argsort(-fit)
        elite = P[order[0]].copy()
        chosen = P[order[rng.integers(0, parents, pop - 1)]]
        P = np.vstack([elite, chosen + sigma * rng.normal(0.0, 1.0, chosen.shape)])


def summary(name, results):
    ok = [r for r in results if r is not None]
    tail = f"mean evals when solved {np.mean(ok):.1f}, median {int(np.median(ok))}" if ok else "no run solved"
    print(f"{name:<22} solved {len(ok):3d}/{len(results)}  {tail}")


print("Part 1: XOR, fixed 2-2-1 network, budget", BUDGET, "evaluations,", RUNS, "seeds")
summary("random search (sd 1)", [random_search(np.random.default_rng(s)) for s in range(RUNS)])
summary("random search (sd 4)", [random_search(np.random.default_rng(s), 4.0) for s in range(RUNS)])
summary("simple GA", [simple_ga(np.random.default_rng(s)) for s in range(RUNS)])

# Part 2: a network with no hidden unit (3 weights) cannot solve XOR.
rng = np.random.default_rng(7)
best = 0
for _ in range(BUDGET):
    w = rng.normal(0.0, 3.0, 3)
    out = (X @ w[0:2] + w[2]) > 0
    best = max(best, int(np.sum(out == (T > 0.5))))
print("\nPart 2: best patterns correct with no hidden unit, 2000 random tries:", best, "of 4")

# Part 3: NEAT compatibility distance on two hand-made genomes.
# Genome = {innovation number: weight} for enabled or disabled connection genes.
g1 = {1: 0.5, 2: -1.0, 3: 0.8, 4: 1.2, 5: -0.3, 8: 0.7}
g2 = {1: 0.1, 2: -1.0, 3: 0.2, 4: 1.0, 6: 0.9, 7: -0.4, 9: 0.6, 10: 0.2}
match = sorted(set(g1) & set(g2))
cut = min(max(g1), max(g2))
non = sorted(set(g1) ^ set(g2))
disjoint = [i for i in non if i <= cut]
excess = [i for i in non if i > cut]
wbar = float(np.mean([abs(g1[i] - g2[i]) for i in match]))
c1, c2, c3, n = 1.0, 1.0, 0.4, 1
delta = c1 * len(excess) / n + c2 * len(disjoint) / n + c3 * wbar
print("\nPart 3: matching", match, "disjoint", disjoint, "excess", excess)
print(f"mean |weight difference| of matching genes W = {wbar:.3f}")
print(f"delta = {delta:.3f}  (c1=1.0, c2=1.0, c3=0.4, N=1); same species if delta < 3.0: {delta < 3.0}")
