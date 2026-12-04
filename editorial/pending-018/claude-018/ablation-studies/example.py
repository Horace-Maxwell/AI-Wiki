# Ablation on a synthetic "model" with three switchable components A, B, C.
# The true score has main effects and two interactions; each run adds seed noise.
# All numbers are synthetic; nothing here is a real model or benchmark.
import itertools
import numpy as np

rng = np.random.default_rng(2018)
BASE, SEED_SD = 70.0, 0.6
MAIN = {"A": 2.0, "B": 1.0, "C": 0.8}
AB, BC = 1.5, -0.5  # B helps more when A is on; B and C partly overlap


def true_score(a, b, c):
    return (BASE + MAIN["A"] * a + MAIN["B"] * b + MAIN["C"] * c
            + AB * a * b + BC * b * c)


def run(a, b, c, n_seeds):
    return true_score(a, b, c) + rng.normal(0, SEED_SD, n_seeds)


configs = list(itertools.product([0, 1], repeat=3))
N = 5
runs = {cfg: run(*cfg, N) for cfg in configs}
mean = {cfg: runs[cfg].mean() for cfg in configs}
print("full factorial, 8 variants x %d seeds (true score in brackets):" % N)
for cfg in configs:
    name = "".join(k for k, on in zip("ABC", cfg) if on) or "none"
    print("  %-4s %.2f  [%.2f]" % (name, mean[cfg], true_score(*cfg)))

full, none = (1, 1, 1), (0, 0, 0)
total = true_score(*full) - true_score(*none)
print()
print("true gain of full model over no components: %.2f" % total)
drops = {}
for i, k in enumerate("ABC"):
    off = list(full)
    off[i] = 0
    drops[k] = true_score(*full) - true_score(*off)
print("leave-one-out drops (true): A %.2f, B %.2f, C %.2f; sum %.2f"
      % (drops["A"], drops["B"], drops["C"], sum(drops.values())))
adds = {}
for i, k in enumerate("ABC"):
    on = [0, 0, 0]
    on[i] = 1
    adds[k] = true_score(*on) - true_score(*none)
print("add-one-to-nothing gains (true): A %.2f, B %.2f, C %.2f; sum %.2f"
      % (adds["A"], adds["B"], adds["C"], sum(adds.values())))
avg = {k: 0.0 for k in "ABC"}
orders = list(itertools.permutations("ABC"))
for order in orders:
    state = {"A": 0, "B": 0, "C": 0}
    for k in order:
        before = true_score(state["A"], state["B"], state["C"])
        state[k] = 1
        avg[k] += (true_score(state["A"], state["B"], state["C"]) - before) / len(orders)
print("gain averaged over all 6 orders (true): A %.2f, B %.2f, C %.2f; sum %.2f"
      % (avg["A"], avg["B"], avg["C"], sum(avg.values())))

print()
print("factorial fit on the same 40 runs (0/1 coding, one coefficient per term):")
names = ["base", "A", "B", "C", "AB", "AC", "BC", "ABC"]
rows, ys = [], []
for cfg in configs:
    a, b, c = cfg
    for y in runs[cfg]:
        rows.append([1, a, b, c, a * b, a * c, b * c, a * b * c])
        ys.append(y)
X, y = np.array(rows, float), np.array(ys)
coef = np.linalg.lstsq(X, y, rcond=None)[0]
se = SEED_SD * np.sqrt(np.diag(np.linalg.inv(X.T @ X)))
truth = [BASE, MAIN["A"], MAIN["B"], MAIN["C"], AB, 0.0, BC, 0.0]
for name, c_hat, s_hat, t in zip(names, coef, se, truth):
    print("  %-4s %+6.2f  (se %.2f, true %+.2f)" % (name, c_hat, s_hat, t))

print()
gap_c = drops["C"]
print("removing C: true drop %.2f, seed sd %.2f per run" % (gap_c, SEED_SD))
R = 20000
for n in (1, 3, 10):
    with_c = run(1, 1, 1, (R, n)).mean(axis=1)
    without_c = run(1, 1, 0, (R, n)).mean(axis=1)
    d = with_c - without_c
    print("  %2d seed(s) per variant: drop looks negative in %.1f%% of repeats; "
          "middle 95%% of observed drops %.2f to %.2f"
          % (n, 100 * np.mean(d < 0), np.quantile(d, 0.025), np.quantile(d, 0.975)))
z = 1.96 + 0.8416
n_needed = int(np.ceil(2 * (z * SEED_SD / gap_c) ** 2))
print("  seeds per variant for 80%% power at 5%% two-sided: %d" % n_needed)

print()
print("unequal tuning: each variant has a learning rate to tune by random search")
OPT_LR, CURVE, VAL_SD = -3.0, 4.0, 0.6  # optimum of log10(lr); penalty per unit^2


def tuned_score(cfg, trials, reps):
    lr = rng.uniform(-6, 0, (reps, trials))
    quality = true_score(*cfg) - CURVE * (lr - OPT_LR) ** 2
    val = quality + rng.normal(0, VAL_SD, (reps, trials))
    best = quality[np.arange(reps), np.argmax(val, axis=1)]
    return best + rng.normal(0, SEED_SD, reps)


REPS = 20000
abl = (1, 1, 0)
for t_full, t_abl in ((50, 5), (5, 50), (5, 5), (50, 50)):
    g = tuned_score(full, t_full, REPS) - tuned_score(abl, t_abl, REPS)
    print("  full model %2d trials, ablation %2d trials: average gap %.2f "
          "(true %.2f)" % (t_full, t_abl, g.mean(), gap_c))
