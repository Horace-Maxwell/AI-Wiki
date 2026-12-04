# Global feature importance on synthetic data (original toy model, not real data).
import numpy as np

rng = np.random.default_rng(17)


def grow(X, y, rows, depth, max_depth, min_leaf, m_try, imp):
    # CART-style tree on variance impurity; for 0/1 labels the Gini 2p(1-p) is twice
    # the variance, so the chosen splits and the normalized importances are the same
    yy = y[rows]
    n = len(rows)
    if depth == max_depth or n < 2 * min_leaf or yy.min() == yy.max():
        return
    feats = rng.choice(X.shape[1], m_try, replace=False) if m_try else range(X.shape[1])
    best = (0.0, None, None)
    for j in feats:
        order = rows[np.argsort(X[rows, j], kind="stable")]
        xs, ys = X[order, j], y[order]
        k = np.arange(1, n)
        s, s2 = np.cumsum(ys)[:-1], np.cumsum(ys ** 2)[:-1]
        tot, tot2 = ys.sum(), (ys ** 2).sum()
        sse = (s2 - s ** 2 / k) + ((tot2 - s2) - (tot - s) ** 2 / (n - k))
        ok = (xs[1:] > xs[:-1]) & (k >= min_leaf) & (n - k >= min_leaf)
        if not ok.any():
            continue
        sse = np.where(ok, sse, np.inf)
        i = int(np.argmin(sse))
        gain = (tot2 - tot ** 2 / n) - sse[i]
        if gain > best[0] + 1e-12:
            best = (gain, j, (xs[i] + xs[i + 1]) / 2)
    gain, j, thr = best
    if j is None:
        return
    imp[j] += gain
    left = rows[X[rows, j] <= thr]
    right = rows[X[rows, j] > thr]
    grow(X, y, left, depth + 1, max_depth, min_leaf, m_try, imp)
    grow(X, y, right, depth + 1, max_depth, min_leaf, m_try, imp)


def impurity_importance(X, y, trees=1, m_try=None, min_leaf=5, max_depth=30):
    # mean decrease in (training) impurity, normalized to sum to 1
    imp = np.zeros(X.shape[1])
    for _ in range(trees):
        rows = rng.integers(0, len(y), len(y)) if trees > 1 else np.arange(len(y))
        grow(X, y, rows, 0, max_depth, min_leaf, m_try, imp)
    return imp / imp.sum()


def ols(X, y):
    # least squares with intercept: coefficients and |t| statistics
    A = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    s2 = resid @ resid / (len(y) - A.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
    return beta[1:], np.abs(beta[1:] / se[1:])


def fmt(v):
    return " ".join(f"{x:6.3f}" for x in v)


print("Part 1: null case, no feature is related to y (n = 120, 200 data sets)")
print("  features: continuous, 20 levels, 4 levels, 2 levels")
shares = np.zeros(4)
for _ in range(200):
    n = 120
    X = np.column_stack([rng.normal(size=n), rng.integers(0, 20, n),
                         rng.integers(0, 4, n), rng.integers(0, 2, n)]).astype(float)
    y = rng.integers(0, 2, n).astype(float)
    shares += impurity_importance(X, y)
print("  mean impurity share, single tree:", fmt(shares / 200))

print("\nPart 2: one weak binary signal among noise (n = 300)")
n = 300
xb = rng.integers(0, 2, n).astype(float)
X = np.column_stack([xb, rng.normal(size=n), rng.integers(0, 20, n).astype(float),
                     rng.integers(0, 2, n).astype(float)])
y = (rng.random(n) < np.where(xb == 1, 0.7, 0.3)).astype(float)
print("  features: signal (2 levels), noise continuous, noise 20 levels, noise 2 levels")
print("  forest impurity share (100 trees, 2 of 4 features per split):",
      fmt(impurity_importance(X, y, trees=100, m_try=2)))
print("  forest impurity share, min_leaf = 40:                       ",
      fmt(impurity_importance(X, y, trees=100, m_try=2, min_leaf=40)))
Z = (X - X.mean(0)) / X.std(0)
b, t = ols(Z, y)
print("  linear probability model, standardized coefficients:      ", fmt(b))
print("  linear probability model, |t| statistics:                 ", fmt(t))

print("\nPart 3: correlated features share the credit (n = 500)")
n = 500
x1, x2 = rng.normal(size=n), rng.normal(size=n)
y = x1 + 0.5 * x2 + rng.normal(scale=0.5, size=n)
x1c = x1 + rng.normal(scale=0.1, size=n)
print(f"  correlation of x1 and its near copy: {np.corrcoef(x1, x1c)[0, 1]:.3f}")
for name, X in (("x1, x2         ", np.column_stack([x1, x2])),
                ("x1, x2, x1 copy", np.column_stack([x1, x2, x1c]))):
    b, t = ols(X, y)
    print(f"  [{name}] OLS coefficients {fmt(b)} | |t| {fmt(t)}")
    print(f"  [{name}] forest impurity share (1 feature per split) {fmt(impurity_importance(X, y, trees=100, m_try=1))}")
coefs = []
for _ in range(200):
    r = rng.integers(0, n, n)
    coefs.append(ols(np.column_stack([x1, x2, x1c])[r], y[r])[0])
coefs = np.array(coefs)
print(f"  bootstrap SD of OLS coefficients with the copy: {fmt(coefs.std(0))}")
print(f"  bootstrap SD of the sum x1 + copy coefficients: {np.std(coefs[:, 0] + coefs[:, 2]):.3f}")
