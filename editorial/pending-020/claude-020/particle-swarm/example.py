import math
import numpy as np

D = 10
N = 20
XMAX = 5.12
SEEDS = range(10)
PHI = 4.1
CHI = 2.0 / (PHI - 2.0 + math.sqrt(PHI * PHI - 4.0 * PHI))


def sphere(x):
    return np.sum(x * x, axis=1)


def rastrigin(x):
    return 10.0 * x.shape[1] + np.sum(x * x - 10.0 * np.cos(2.0 * np.pi * x), axis=1)


def neighbour_best(pbest_f, topology):
    if topology == "gbest":
        return np.full(N, int(np.argmin(pbest_f)))
    idx = np.arange(N)
    ring = np.stack([(idx - 1) % N, idx, (idx + 1) % N])
    return ring[np.argmin(pbest_f[ring], axis=0), idx]


def run(f, variant, topology, seed, iters, checkpoints=()):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-XMAX, XMAX, (N, D))
    v = rng.uniform(-XMAX, XMAX, (N, D))
    p = x.copy()
    pf = f(x)
    log = {}
    for t in range(iters):
        g = p[neighbour_best(pf, topology)]
        r1 = rng.random((N, D))
        r2 = rng.random((N, D))
        social = r1 * (p - x), r2 * (g - x)
        if variant == "constriction":
            v = CHI * (v + 2.05 * social[0] + 2.05 * social[1])
        else:
            w = 0.9 - 0.5 * t / (iters - 1) if variant == "inertia 0.9->0.4" else 1.0
            v = w * v + 2.0 * social[0] + 2.0 * social[1]
            if variant != "original, no Vmax":
                v = np.clip(v, -XMAX, XMAX)
        x = x + v
        fx = f(x)
        better = fx < pf
        p[better] = x[better]
        pf[better] = fx[better]
        if t + 1 in checkpoints:
            log[t + 1] = (pf.min(), np.abs(v).mean())
    return pf.min(), log


print(f"constriction: phi = {PHI}, chi = {CHI:.4f}, chi*2.05 = {CHI * 2.05:.4f}")
print(f"D = {D}, {N} particles, 300 iterations = {N * 301} evaluations per run, {len(SEEDS)} seeds")
print("synthetic benchmark; numbers are means over the seeds")
print("original: v + 2 r1 (p - x) + 2 r2 (g - x), each velocity component clamped to [-5.12, 5.12]")
print("inertia 0.9->0.4: w v + 2 r1 (p - x) + 2 r2 (g - x), w falls linearly over the run, same clamp")
print("constriction: chi (v + 2.05 r1 (p - x) + 2.05 r2 (g - x)), no clamp")
print("gbest: g = best of all particles; ring: g = best of the particle and its two array neighbours")
print()

for name, f, thr in [("sphere", sphere, 1e-6), ("rastrigin", rastrigin, 10.0)]:
    print(f"{name}: success = best f < {thr:g}")
    print(f"  {'variant':<18}{'topology':<9}{'mean best':>11}{'median':>11}{'success':>9}")
    for var in ["original", "inertia 0.9->0.4", "constriction"]:
        for top in ["gbest", "ring"]:
            res = np.array([run(f, var, top, s, 300)[0] for s in SEEDS])
            print(f"  {var:<18}{top:<9}{res.mean():>11.3g}{np.median(res):>11.3g}{np.sum(res < thr):>6}/{len(SEEDS)}")
    print()

print("longer runs: rastrigin, constriction (mean best, success f < 10)")
marks = (300, 1200, 3000)
for top in ["gbest", "ring"]:
    logs = [run(rastrigin, "constriction", top, s, 3000, marks)[1] for s in SEEDS]
    cells = []
    for m in marks:
        vals = np.array([lg[m][0] for lg in logs])
        cells.append(f"{m:>5} it: {vals.mean():6.3f} ({np.sum(vals < 10)}/{len(SEEDS)})")
    print(f"  {top:<6}" + "   ".join(cells))
print()

print("original update without velocity clamp (sphere, gbest)")
marks = (10, 50, 300)
logs = [run(sphere, "original, no Vmax", "gbest", s, 300, marks)[1] for s in SEEDS]
for m in marks:
    print(f"  after {m:>3} iterations: mean |v| = {np.mean([lg[m][1] for lg in logs]):.3g}")
