# Partial dependence, ICE and ALE on synthetic data (original toy example, not real data).
import numpy as np

rng = np.random.default_rng(2017)


def pd_curve(model, X, j, grid):
    # partial dependence: set column j to each grid value for every row, average the predictions
    return np.array([model(np.column_stack([np.full(len(X), g) if c == j else X[:, c]
                                            for c in range(X.shape[1])])).mean() for g in grid])


def ice_curves(model, X, j, grid):
    # one curve per row: rows x grid matrix of predictions
    out = np.empty((len(X), len(grid)))
    for k, g in enumerate(grid):
        Z = X.copy()
        Z[:, j] = g
        out[:, k] = model(Z)
    return out


def ale_curve(model, X, j, bins):
    # accumulated local effects with quantile bins (Apley and Zhu eq. 15)
    edges = np.quantile(X[:, j], np.linspace(0, 1, bins + 1))
    which = np.clip(np.searchsorted(edges, X[:, j], side="left") - 1, 0, bins - 1)
    lo, hi = X.copy(), X.copy()
    lo[:, j], hi[:, j] = edges[which], edges[which + 1]
    diff = model(hi) - model(lo)
    local = np.array([diff[which == k].mean() for k in range(bins)])
    g = np.concatenate([[0.0], np.cumsum(local)])
    # center so the curve averages to zero over the data, interpolating inside each bin
    # (Apley and Zhu's eq. 16 uses the value at the upper bin edge instead; same shape)
    g_rows = g[which] + (X[:, j] - edges[which]) / (edges[which + 1] - edges[which]) * local[which]
    return edges, g - g_rows.mean()


def num(v, width=6):
    # 3 decimals without a "-0.000"
    return f"{round(float(v), 3) + 0.0:{width}.3f}"


def fit_knn(X, y, k):
    def predict(Z):
        d2 = (Z ** 2).sum(1)[:, None] - 2 * Z @ X.T + (X ** 2).sum(1)[None, :]
        idx = np.argpartition(d2, k - 1, axis=1)[:, :k]
        return y[idx].mean(1)
    return predict


print("Part 1: an interaction hides behind a flat PDP")
n = 1000
X = rng.uniform(-1, 1, size=(n, 3))
y = 4 * X[:, 0] * X[:, 1] + X[:, 1] + 0.2 * rng.normal(size=n)
F = lambda Z: np.column_stack([np.ones(len(Z)), Z, Z[:, 0] * Z[:, 1], Z[:, 0] * Z[:, 2], Z[:, 1] * Z[:, 2]])
coef = np.linalg.lstsq(F(X), y, rcond=None)[0]
model = lambda Z: F(Z) @ coef
print("  fitted coefficients [1, x1, x2, x3, x1*x2, x1*x3, x2*x3]:", " ".join(f"{c:.3f}" for c in coef))
grid = np.linspace(-1, 1, 5)
pd1 = pd_curve(model, X, 0, grid)
print("  x1 grid:        " + " ".join(f"{g:6.2f}" for g in grid))
print("  PDP of x1:      " + " ".join(num(v) for v in pd1))
ice = ice_curves(model, X, 0, grid)
for i in [int(np.argmin(X[:, 1])), int(np.argmin(np.abs(X[:, 1]))), int(np.argmax(X[:, 1]))]:
    print(f"  ICE, row with x2 = {num(X[i, 1])}: " + " ".join(num(v) for v in ice[i]))
slopes = (ice[:, -1] - ice[:, 0]) / 2
print(f"  ICE slopes: min {slopes.min():.3f}, max {slopes.max():.3f}, share positive {np.mean(slopes > 0):.3f}")
print(f"  PDP slope {(pd1[-1] - pd1[0]) / 2:.3f} = mean of ICE slopes {slopes.mean():.3f}")
base = np.mean((y - model(X)) ** 2)
Xp = X.copy()
Xp[:, 0] = rng.permutation(Xp[:, 0])
print(f"  training MSE {base:.3f}; after shuffling x1 {np.mean((y - model(Xp)) ** 2):.3f} (x1 matters, the PDP is flat)")

print()
print("Part 2: correlated inputs, PDP extrapolates and ALE does not")
n = 2000
t = rng.uniform(0, 1, size=n)
X = np.column_stack([t + 0.1 * rng.normal(size=n), t + 0.1 * rng.normal(size=n)])
true1 = lambda v: 2 * v
true2 = lambda v: 4 * (v - 0.5) ** 2
y = true1(X[:, 0]) + true2(X[:, 1]) + 0.1 * rng.normal(size=n)
print(f"  correlation of x1 and x2: {np.corrcoef(X.T)[0, 1]:.3f}")
model = fit_knn(X, y, 10)
for j, true in [(0, true1), (1, true2)]:
    edges, ale = ale_curve(model, X, j, 10)
    pdp = pd_curve(model, X, j, edges)
    pdp = pdp - np.mean(np.interp(X[:, j], edges, pdp))
    truth = true(edges) - true(X[:, j]).mean()
    name = f"x{j + 1}"
    print(f"  {name} at bin edges: " + " ".join(f"{e:6.2f}" for e in edges[::2]))
    pred = model(X)
    mplot = np.array([pred[np.abs(X[:, j] - e) < 0.05].mean() for e in edges])
    mplot = mplot - pred.mean()
    print(f"    truth (centered): " + " ".join(num(v) for v in truth[::2]))
    print(f"    PDP (centered):   " + " ".join(num(v) for v in pdp[::2]))
    print(f"    M-plot:           " + " ".join(num(v) for v in mplot[::2]))
    print(f"    ALE (centered):   " + " ".join(num(v) for v in ale[::2]))
    rms = lambda c, s=slice(None): np.sqrt(np.mean((c[s] - truth[s]) ** 2))
    print(f"    RMS error over the 11 edges: PDP {rms(pdp):.3f}, M-plot {rms(mplot):.3f}, ALE {rms(ale):.3f}")
    inner = slice(1, -1)
    print(f"    over the 9 inner edges:      PDP {rms(pdp, inner):.3f}, M-plot {rms(mplot, inner):.3f}, ALE {rms(ale, inner):.3f}")

lo = np.quantile(X[:, 0], 0.1)
Z = np.column_stack([np.full(n, lo), X[:, 1]])
nearest = lambda Q: np.sqrt(np.maximum((Q ** 2).sum(1)[:, None] - 2 * Q @ X.T + (X ** 2).sum(1)[None, :], 0))
gap = nearest(Z).min(1)
own = np.sort(nearest(X), axis=1)[:, 1]
print(f"  PDP of x1 at x1 = {lo:.2f}: {np.mean(gap > 0.2):.3f} of its {n} query points lie farther than 0.2 from every training point")
print(f"  (for the training points themselves the nearest other point is farther than 0.2 for {np.mean(own > 0.2):.3f})")
