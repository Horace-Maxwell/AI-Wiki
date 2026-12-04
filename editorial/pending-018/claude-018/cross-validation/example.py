import numpy as np

# Synthetic experiments on cross-validation (CV). numpy only, fixed seeds.


def folds(n, k, rng):
    idx = rng.permutation(n)
    return np.array_split(idx, k)


def ols_fit(X, y):
    return np.linalg.solve(X.T @ X, X.T @ y)


# 1. k-fold vs leave-one-out on repeated small regression datasets
rng = np.random.default_rng(11)
n, d, R = 40, 5, 1000
w_true = np.ones(d)
rows = {"5-fold": [], "10-fold": [], "LOO": [], "5-fold x5": []}
true_risk, naive_var = [], []
for _ in range(R):
    X = rng.standard_normal((n, d))
    y = X @ w_true + rng.standard_normal(n)
    w_hat = ols_fit(X, y)
    true_risk.append(1.0 + np.sum((w_hat - w_true) ** 2))   # exact for this design

    def kfold_scores(k):
        out = []
        for test in folds(n, k, rng):
            train = np.setdiff1d(np.arange(n), test)
            w = ols_fit(X[train], y[train])
            out.append(np.mean((y[test] - X[test] @ w) ** 2))
        return np.array(out)

    s10 = kfold_scores(10)
    rows["5-fold"].append(kfold_scores(5).mean())
    rows["10-fold"].append(s10.mean())
    rows["5-fold x5"].append(np.mean([kfold_scores(5).mean() for _ in range(5)]))
    H = X @ np.linalg.solve(X.T @ X, X.T)                    # hat matrix
    loo_resid = (y - H @ y) / (1.0 - np.diag(H))            # least-squares LOO shortcut
    rows["LOO"].append(np.mean(loo_resid ** 2))
    naive_var.append(s10.var(ddof=1) / 10)                  # treats folds as independent

true_risk = np.array(true_risk)
print("1) OLS, n=40, d=5, noise variance 1, 1000 datasets")
print(f"   true risk of the model fit on all 40 rows: mean {true_risk.mean():.3f}")
for m in (32, 36, 39, 40):
    print(f"   theory E[risk] when training on {m} rows: {1 + d / (m - d - 1):.3f}")
print("   estimator     mean    sd   corr_with_true_risk")
for name, vals in rows.items():
    v = np.array(vals)
    print(f"   {name:<11} {v.mean():.3f} {v.std():.3f} {np.corrcoef(v, true_risk)[0, 1]:>8.3f}")
v10 = np.array(rows["10-fold"])
print(f"   10-fold: actual variance {v10.var():.4f}, "
      f"mean naive variance {np.mean(naive_var):.4f}, ratio {v10.var() / np.mean(naive_var):.2f}")

# 2. Plain vs stratified folds with a rare class
def stratified_folds(labels, k, rng):
    parts = [np.array_split(rng.permutation(np.flatnonzero(labels == c)), k)
             for c in np.unique(labels)]
    return [np.concatenate([p[j] for p in parts]) for j in range(k)]


rng = np.random.default_rng(12)
labels = np.array([1] * 5 + [0] * 45)
empty_plain = empty_strat = 0
for _ in range(10000):
    empty_plain += any(labels[t].sum() == 0 for t in folds(50, 5, rng))
    empty_strat += any(labels[t].sum() == 0 for t in stratified_folds(labels, 5, rng))
print("2) 50 rows, 5 positives, 5 folds, 10000 random splits")
print(f"   share of splits with a test fold lacking positives: "
      f"plain {empty_plain / 10000:.3f}, stratified {empty_strat / 10000:.3f}")


# 3. Tuning on the same CV scores vs nested CV, on pure noise
def centroid_errors(Xtr, ytr, Xte, yte, grid):
    """Test error of a nearest-centroid rule on the top-m features, for each m."""
    diff = Xtr[ytr == 1].mean(0) - Xtr[ytr == 0].mean(0)
    order = np.argsort(-np.abs(diff))                        # ranked inside the fold
    out = []
    for m in grid:
        keep = order[:m]
        c1, c0 = Xtr[ytr == 1][:, keep].mean(0), Xtr[ytr == 0][:, keep].mean(0)
        Z = Xte[:, keep]
        pred = (np.sum((Z - c1) ** 2, 1) < np.sum((Z - c0) ** 2, 1)).astype(int)
        out.append(np.mean(pred != yte))
    return np.array(out)


def cv_errors(X, y, grid, k, rng):
    errs = []
    for test in folds(len(y), k, rng):
        train = np.setdiff1d(np.arange(len(y)), test)
        errs.append(centroid_errors(X[train], y[train], X[test], y[test], grid))
    return np.mean(errs, 0)                                  # one CV score per m


rng = np.random.default_rng(13)
grid = [1, 2, 5, 10, 20, 50, 100, 200]
best_cv, nested = [], []
for _ in range(200):
    X = rng.standard_normal((40, 200))
    y = np.array([0, 1] * 20)
    rng.shuffle(y)                                           # labels unrelated to X
    best_cv.append(cv_errors(X, y, grid, 5, rng).min())
    outer = []
    for test in folds(40, 5, rng):
        train = np.setdiff1d(np.arange(40), test)
        m_star = grid[np.argmin(cv_errors(X[train], y[train], grid, 5, rng))]
        outer.append(centroid_errors(X[train], y[train], X[test], y[test], [m_star])[0])
    nested.append(np.mean(outer))
best_cv, nested = np.array(best_cv), np.array(nested)
print("3) pure noise, 40 rows, 200 features, 8 candidate feature counts, 200 datasets")
print(f"   true error of every rule: 0.500")
print(f"   min over grid of 5-fold CV error: mean {best_cv.mean():.3f}, "
      f"share below 0.30 {np.mean(best_cv < 0.30):.3f}")
print(f"   nested 5x5 CV error:            mean {nested.mean():.3f}, "
      f"share below 0.30 {np.mean(nested < 0.30):.3f}")
print(f"   1 - 2^-8 = {1 - 2.0 ** -8:.3f} (chance the minimum of 8 independent "
      f"median-unbiased estimates falls below 0.5)")


# 4. Naive k-fold vs grouped k-fold when rows share a group
def one_nn_error(Xtr, ytr, Xte, yte):
    dist = ((Xte[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    return np.mean(ytr[dist.argmin(1)] != yte)


rng = np.random.default_rng(14)
naive, grouped = [], []
for _ in range(200):
    centers = rng.standard_normal((20, 5))
    group_label = rng.integers(0, 2, 20)                    # unrelated to the centers
    g = np.repeat(np.arange(20), 10)
    X = centers[g] + 0.3 * rng.standard_normal((200, 5))
    y = group_label[g]
    e1, e2 = [], []
    for test in folds(200, 5, rng):
        train = np.setdiff1d(np.arange(200), test)
        e1.append(one_nn_error(X[train], y[train], X[test], y[test]))
    for test_groups in folds(20, 5, rng):
        test = np.flatnonzero(np.isin(g, test_groups))
        train = np.flatnonzero(~np.isin(g, test_groups))
        e2.append(one_nn_error(X[train], y[train], X[test], y[test]))
    naive.append(np.mean(e1))
    grouped.append(np.mean(e2))
print("4) 20 groups x 10 rows, group label unrelated to features, 1-NN, 200 datasets")
print(f"   row-wise 5-fold error {np.mean(naive):.3f}   group 5-fold error {np.mean(grouped):.3f}")


# 5. Shuffled k-fold vs forward chaining on a random walk
def knn_predict(Xtr, ytr, Xte, k=5):
    dist = ((Xte[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    return ytr[np.argpartition(dist, k, 1)[:, :k]].mean(1)


rng = np.random.default_rng(15)
lag, T = 5, 600
res = {"shuffled 5-fold": [], "forward chaining": [], "future block": [], "last value": []}
for _ in range(150):
    s = np.cumsum(rng.standard_normal(T + lag))
    X = np.stack([s[i:i + T] for i in range(lag)], 1)       # previous 5 values
    y = s[lag:lag + T]                                      # next value
    e = []
    for test in folds(500, 5, rng):
        train = np.setdiff1d(np.arange(500), test)
        e.append(np.mean((knn_predict(X[train], y[train], X[test]) - y[test]) ** 2))
    res["shuffled 5-fold"].append(np.mean(e))
    e = []
    for start in range(300, 500, 50):                       # train on the past only
        tr, te = np.arange(start), np.arange(start, start + 50)
        e.append(np.mean((knn_predict(X[tr], y[tr], X[te]) - y[te]) ** 2))
    res["forward chaining"].append(np.mean(e))
    tr, te = np.arange(500), np.arange(500, 600)
    res["future block"].append(np.mean((knn_predict(X[tr], y[tr], X[te]) - y[te]) ** 2))
    res["last value"].append(np.mean((X[te, -1] - y[te]) ** 2))
print("5) random walk, predict next value from previous 5, 5-NN, 150 series")
for name, vals in res.items():
    print(f"   {name:<17} MSE mean {np.mean(vals):6.2f}   median {np.median(vals):5.2f}")
