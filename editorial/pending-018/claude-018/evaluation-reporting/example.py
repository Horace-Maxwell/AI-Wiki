# Synthetic evaluation-report demo: all scores are simulated, no real models.
import math

import numpy as np


def expected_max(values, n):
    v = np.sort(np.asarray(values))
    support = np.unique(v)
    le = np.searchsorted(v, support, side="right") / len(v)
    lt = np.searchsorted(v, support, side="left") / len(v)
    return float(np.sum(support * (le**n - lt**n)))


def val_accuracy(rng, mean, sd, trials, items=1000):
    p = np.clip(rng.normal(mean, sd, trials), 0.0, 1.0)
    return rng.binomial(items, p) / items


print("A. Expected best validation accuracy versus tuning budget")
rng = np.random.default_rng(1909)
trials = 50
linear = val_accuracy(rng, 0.800, 0.010, trials)
deep = val_accuracy(rng, 0.760, 0.045, trials)
print(f"  {trials} random-search trials each; validation set of 1000 items")
print(f"  linear: mean {linear.mean():.3f}, best {linear.max():.3f}")
print(f"  deep:   mean {deep.mean():.3f}, best {deep.max():.3f}")
print("  budget n   E[max] linear   E[max] deep   leader")
for n in (1, 2, 3, 5, 8, 10, 20, 30, 50):
    el, ed = expected_max(linear, n), expected_max(deep, n)
    print(f"  {n:8d}   {el:13.4f}   {ed:11.4f}   {'linear' if el > ed else 'deep'}")
cross = next(n for n in range(1, trials + 1) if expected_max(deep, n) > expected_max(linear, n))
print(f"  deep leads from n = {cross}")
for target in (0.82, 0.83):
    for name, vals in (("linear", linear), ("deep", deep)):
        hit = next((n for n in range(1, trials + 1) if expected_max(vals, n) >= target), None)
        print(f"  first n with E[max] >= {target:.2f} for {name}: {hit if hit else 'not within 50'}")

print()
print("B. A small evaluation report")
rng = np.random.default_rng(2019)
N = 3000
long_input = rng.random(N) < 0.2
seeds = 5
base = {"linear": (0.805, 0.775), "deep": (0.845, 0.700)}
minutes = {"linear": 0.5, "deep": 12.0}
rows = []
for name, (p_short, p_long) in base.items():
    accs, longs, shorts = [], [], []
    pooled = np.zeros(N)
    for s in range(seeds):
        jitter = rng.normal(0.0, 0.004)
        p = np.where(long_input, p_long, p_short) + jitter
        correct = (rng.random(N) < p).astype(float)
        pooled += correct / seeds
        accs.append(correct.mean())
        longs.append(correct[long_input].mean())
        shorts.append(correct[~long_input].mean())
    accs = np.array(accs)
    idx = rng.integers(0, N, (5000, N))
    boot = pooled[idx].mean(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    gpu_h = (trials + seeds) * minutes[name] / 60
    rows.append((name, accs.mean(), accs.std(ddof=1), lo, hi, np.mean(shorts), np.mean(longs), gpu_h))
print(f"  test set: {N} items, {int(long_input.sum())} long inputs; {seeds} seeds per model")
print("  model   acc(mean)  sd(seeds)  95% CI (items)    short   long    gap     train-h")
for name, m, sd, lo, hi, sh, lg, g in rows:
    print(f"  {name:6s}  {m:.4f}     {sd:.4f}     [{lo:.4f}, {hi:.4f}]  {sh:.4f}  {lg:.4f}  {sh - lg:.4f}  {g:5.2f}")
d = rows[1][1] - rows[0][1]
dl = rows[1][6] - rows[0][6]
print(f"  deep minus linear: overall {d:+.4f}, long inputs {dl:+.4f}")
pl = rows[1][6]
print(f"  one-seed binomial SE on the long slice for deep: {math.sqrt(pl * (1 - pl) / long_input.sum()):.4f}")
