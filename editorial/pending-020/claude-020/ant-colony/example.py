import numpy as np

N_CITIES = 20
CYCLES = 100
SEEDS = range(10)

city_rng = np.random.default_rng(2020)
xy = city_rng.random((N_CITIES, 2))
dist = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2))


def tour_length(t):
    return dist[t, np.roll(t, -1)].sum()


def held_karp():
    n = N_CITIES - 1
    full = 1 << n
    dp = np.full((full, n), np.inf)
    for j in range(n):
        dp[1 << j, j] = dist[0, j + 1]
    sub = dist[1:, 1:]
    masks = np.arange(full)
    pop = np.array([bin(m).count("1") for m in range(full)])
    for size in range(2, n + 1):
        layer = masks[pop == size]
        for j in range(n):
            ms = layer[(layer >> j) & 1 == 1]
            prev = ms ^ (1 << j)
            dp[ms, j] = np.min(dp[prev] + sub[:, j], axis=1)
    return np.min(dp[full - 1] + dist[1:, 0])


def nearest_neighbour(start):
    t, left = [start], set(range(N_CITIES)) - {start}
    while left:
        nxt = min(left, key=lambda c: dist[t[-1], c])
        t.append(nxt)
        left.remove(nxt)
    return np.array(t)


def ant_system(seed, alpha=1.0, beta=5.0, evap=0.5, q=1.0, tau0=1e-3):
    rng = np.random.default_rng(seed)
    m = N_CITIES
    eta = np.zeros_like(dist)
    off = ~np.eye(N_CITIES, dtype=bool)
    eta[off] = 1.0 / dist[off]
    tau = np.full((N_CITIES, N_CITIES), tau0)
    best, history = np.inf, {}
    for cycle in range(1, CYCLES + 1):
        tours = np.zeros((m, N_CITIES), dtype=int)
        tours[:, 0] = np.arange(m)
        allowed = np.ones((m, N_CITIES), dtype=bool)
        allowed[np.arange(m), tours[:, 0]] = False
        weight = tau ** alpha * eta ** beta
        for s in range(1, N_CITIES):
            w = weight[tours[:, s - 1]] * allowed
            cum = np.cumsum(w, axis=1)
            u = rng.random(m) * cum[:, -1]
            nxt = np.minimum((cum < u[:, None]).sum(axis=1), N_CITIES - 1)
            tours[:, s] = nxt
            allowed[np.arange(m), nxt] = False
        nxt_city = np.roll(tours, -1, axis=1)
        lengths = dist[tours, nxt_city].sum(axis=1)
        best = min(best, lengths.min())
        deposit = np.zeros_like(tau)
        amount = np.repeat(q / lengths, N_CITIES)
        np.add.at(deposit, (tours.ravel(), nxt_city.ravel()), amount)
        tau = (1.0 - evap) * tau + deposit + deposit.T
        history[cycle] = best
    distinct = len({tuple(np.roll(t, -int(np.argmin(t)))) for t in tours})
    return history, distinct, lengths.mean()


opt = held_karp()
print(f"{N_CITIES} random cities in the unit square (synthetic, seed 2020)")
print(f"optimal tour length (Held-Karp dynamic programming): {opt:.4f}")
rand_rng = np.random.default_rng(1)
rand = np.array([tour_length(rand_rng.permutation(N_CITIES)) for _ in range(2000)])
print(f"2000 random tours: mean {rand.mean():.4f}, best {rand.min():.4f} (+{100 * (rand.min() / opt - 1):.1f}%)")
nn = np.array([tour_length(nearest_neighbour(s)) for s in range(N_CITIES)])
print(f"nearest neighbour from each of 20 starts: mean {nn.mean():.4f} (+{100 * (nn.mean() / opt - 1):.1f}%), best {nn.min():.4f} (+{100 * (nn.min() / opt - 1):.1f}%)")
print()

print(f"Ant System (alpha 1, beta 5, evaporation 0.5, {N_CITIES} ants, {len(SEEDS)} seeds)")
runs = [ant_system(s) for s in SEEDS]
for c in (1, 5, 10, 25, 50, 100):
    vals = np.array([r[0][c] for r in runs])
    print(f"  best-so-far after {c:>3} cycles ({c * N_CITIES:>4} tours): mean {vals.mean():.4f} (+{100 * (vals.mean() / opt - 1):.1f}%), runs at optimum {np.sum(vals < opt + 1e-9)}/{len(SEEDS)}")
print()


def first_optimal_cycle(history):
    hits = [c for c in history if history[c] < opt + 1e-9]
    return min(hits) if hits else None


def summary(label, out):
    vals = np.array([r[0][CYCLES] for r in out])
    firsts = [first_optimal_cycle(r[0]) for r in out]
    found = [c for c in firsts if c is not None]
    med = f"{np.median(found):5.1f} / {max(found):>3}" if found else "      -"
    distinct = np.mean([r[1] for r in out])
    last_mean = np.mean([r[2] for r in out])
    print(f"  {label:<24}{vals.mean():>9.4f} {100 * (vals.mean() / opt - 1):>+5.1f}%{len(found):>5}/{len(SEEDS)}{med:>13}{distinct:>10.1f}{last_mean:>11.4f}")


header = f"  {'setting':<24}{'best':>9}{'gap':>7}{'opt':>8}{'first: med / max':>17}{'distinct':>10}{'last mean':>11}"
note = "  best = best tour after 100 cycles (mean over seeds); opt = runs that found the optimum;"
note2 = "  first = first cycle at the optimum, median and worst over those runs; distinct = distinct tours in last cycle"
note3 = "  last mean = mean length of the 20 tours built in the last cycle (mean over seeds)"
print("alpha and beta (evaporation 0.5)")
print(header)
for label, kw in [("alpha 1, beta 5", {}), ("alpha 0 (no pheromone)", {"alpha": 0.0}),
                  ("alpha 5", {"alpha": 5.0}), ("beta 0 (no distance)", {"beta": 0.0})]:
    summary(label, [ant_system(s, **kw) for s in SEEDS])
print()
print("evaporation rate (alpha 1, beta 2)")
print(header)
for ev in (0.0, 0.02, 0.5, 0.9, 0.99):
    summary(f"evaporation {ev:g}", [ant_system(s, beta=2.0, evap=ev) for s in SEEDS])
print(note)
print(note2)
print(note3)
