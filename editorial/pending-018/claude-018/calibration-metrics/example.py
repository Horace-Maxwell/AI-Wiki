# Measuring calibration on synthetic binary and three-class predictions.
# Reliability table, ECE under different bins, its small-sample bias,
# the Brier decomposition, log loss, top-label versus classwise ECE.
import numpy as np

rng = np.random.default_rng(2018)


def bins_equal_width(p, m):
    # right-closed bins (k-1)/m < p <= k/m; p = 0 goes into the first bin
    return np.clip(np.ceil(p * m).astype(int) - 1, 0, m - 1)


def bins_equal_mass(p, m):
    idx = np.empty(len(p), dtype=int)
    for k, part in enumerate(np.array_split(np.argsort(p, kind="stable"), m)):
        idx[part] = k
    return idx


def ece_mce(p, y, idx, m):
    ece, mce = 0.0, 0.0
    for k in range(m):
        sel = idx == k
        if sel.any():
            gap = abs(y[sel].mean() - p[sel].mean())
            ece += sel.mean() * gap
            mce = max(mce, gap)
    return ece, mce


def brier_parts(p, y):
    # Murphy-style decomposition, grouping by distinct forecast values
    n, base = len(y), y.mean()
    rel = res = 0.0
    for v in np.unique(p):
        sel = p == v
        w, obs = sel.sum() / n, y[sel].mean()
        rel += w * (v - obs) ** 2
        res += w * (obs - base) ** 2
    unc = base * (1 - base)
    return np.mean((p - y) ** 2), rel, res, unc


def log_loss(p, y):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


# Binary world: each case has a true probability; labels are drawn from it.
n = 20000
z = rng.normal(0, 1.5, n)
p_true = sigmoid(z)
y = (rng.uniform(size=n) < p_true).astype(float)

models = {
    "honest": p_true,                       # predicts the true probability
    "overconfident": sigmoid(2.5 * z),      # same ranking, logits stretched
    "constant": np.full(n, y.mean()),       # always the base rate
}

print("== Accuracy, ECE (10 equal-width bins), Brier, log loss")
for name, p in models.items():
    acc = np.mean((p > 0.5) == (y == 1))
    e, _ = ece_mce(p, y, bins_equal_width(p, 10), 10)
    print(f"{name:13s} acc={acc:.4f} ECE={e:.4f} Brier={np.mean((p - y) ** 2):.4f} "
          f"logloss={log_loss(p, y):.4f}")

print("\n== Reliability table, overconfident model, 10 equal-width bins")
p = models["overconfident"]
idx = bins_equal_width(p, 10)
print("bin          count  mean_p  freq_y   gap")
for k in range(10):
    sel = idx == k
    print(f"({k / 10:.1f}, {(k + 1) / 10:.1f}]  {sel.sum():6d}  {p[sel].mean():.3f}   "
          f"{y[sel].mean():.3f}  {y[sel].mean() - p[sel].mean():+.3f}")

print("\n== Same predictions, different bins: overconfident (all 20000), honest (first 300)")
schemes = [("equal-width", bins_equal_width, 5), ("equal-width", bins_equal_width, 10),
           ("equal-width", bins_equal_width, 20), ("equal-mass", bins_equal_mass, 10),
           ("equal-mass", bins_equal_mass, 20)]
p_small, y_small = models["honest"][:300], y[:300]
for label, idx_fn, m in schemes:
    e, mx = ece_mce(p, y, idx_fn(p, m), m)
    e2, mx2 = ece_mce(p_small, y_small, idx_fn(p_small, m), m)
    print(f"{label:11s} M={m:2d}  overconfident ECE={e:.4f} MCE={mx:.4f}   "
          f"honest n=300 ECE={e2:.4f} MCE={mx2:.4f}")

print("\n== ECE of the honest model (true calibration error 0), 10 bins, 500 test sets each")
for size in [100, 1000, 10000]:
    vals = []
    for _ in range(500):
        zz = rng.normal(0, 1.5, size)
        pp = sigmoid(zz)
        yy = (rng.uniform(size=size) < pp).astype(float)
        vals.append(ece_mce(pp, yy, bins_equal_width(pp, 10), 10)[0])
    print(f"n={size:5d}  mean ECE={np.mean(vals):.4f}  95th percentile={np.quantile(vals, 0.95):.4f}")

print("\n== Cancellation inside a bin")
half = 5000
p_c = np.r_[np.full(half, 0.41), np.full(half, 0.49)]
y_c = np.r_[(rng.uniform(size=half) < 0.71), (rng.uniform(size=half) < 0.19)].astype(float)
for m in [10, 20]:
    e, _ = ece_mce(p_c, y_c, bins_equal_width(p_c, m), m)
    print(f"M={m:2d}  ECE={e:.4f}")

print("\n== Brier decomposition (non-constant forecasts rounded to steps of 0.05)")
print("model          Brier     REL       RES       UNC    REL-RES+UNC")
for name, p in models.items():
    pr = p if name == "constant" else np.round(p * 20) / 20
    bs, rel, res, unc = brier_parts(pr, y)
    print(f"{name:13s} {bs:.6f}  {rel:.6f}  {res:.6f}  {unc:.6f}  {rel - res + unc:.6f}")

print("\n== Three classes: top-label versus classwise ECE (10 bins)")
m3 = 30000
true_rows = np.array([0.6, 0.3, 0.1])
model_rows = np.array([0.6, 0.1, 0.3])  # right top class and top probability, rest swapped
perms = np.array([rng.permutation(3) for _ in range(m3)])
P_true = true_rows[np.argsort(perms, axis=1)]
P_model = model_rows[np.argsort(perms, axis=1)]
labels = np.array([rng.choice(3, p=row) for row in P_true])
conf = P_model.max(axis=1)
correct = (P_model.argmax(axis=1) == labels).astype(float)
top = ece_mce(conf, correct, bins_equal_width(conf, 10), 10)[0]
per_class = []
for k in range(3):
    pk, yk = P_model[:, k], (labels == k).astype(float)
    per_class.append(ece_mce(pk, yk, bins_equal_width(pk, 10), 10)[0])
print(f"accuracy={correct.mean():.4f} top-label ECE={top:.4f}")
print("classwise ECE per class:", " ".join(f"{v:.4f}" for v in per_class),
      f" mean={np.mean(per_class):.4f}")
