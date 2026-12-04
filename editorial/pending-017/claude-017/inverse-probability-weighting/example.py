# Inverse probability weighting on synthetic data (original toy model, not real data).
import numpy as np

rng = np.random.default_rng(1952)
TRUE_ATE = 1.5


def fit_logit(X, a, iters=30):
    # plain Newton-Raphson for logistic regression
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        grad = X.T @ (a - p)
        hess = (X * (p * (1 - p))[:, None]).T @ X
        beta = beta + np.linalg.solve(hess, grad)
    return beta


def make_data(n, s):
    L1 = rng.normal(size=n)
    L2 = (rng.random(n) < 0.5).astype(float)
    e = 1 / (1 + np.exp(-(-0.5 + s * (1.0 * L1 + 0.8 * L2))))
    A = (rng.random(n) < e).astype(int)
    tau = 1.0 + 1.0 * L2
    Y = 5.0 + 2.0 * L1 + 1.5 * L2 + A * tau + rng.normal(size=n)
    return L1, L2, A, tau, Y


def fitted_ps(L1, L2, A):
    X = np.column_stack([np.ones(len(A)), L1, L2])
    beta = fit_logit(X, A)
    return 1 / (1 + np.exp(-X @ beta)), beta


def ht(Y, A, ps):
    return np.mean(A * Y / ps) - np.mean((1 - A) * Y / (1 - ps))


def hajek(Y, A, w):
    return np.average(Y[A == 1], weights=w[A == 1]) - np.average(Y[A == 0], weights=w[A == 0])


def ess(w):
    return w.sum() ** 2 / np.sum(w ** 2)


def wsmd(x, A, w):
    m1, m0 = np.average(x[A == 1], weights=w[A == 1]), np.average(x[A == 0], weights=w[A == 0])
    v1 = np.average((x[A == 1] - m1) ** 2, weights=w[A == 1])
    v0 = np.average((x[A == 0] - m0) ** 2, weights=w[A == 0])
    return (m1 - m0) / np.sqrt((v1 + v0) / 2)


def truncate(w, lo, hi):
    a, b = np.percentile(w, [lo, hi])
    return np.clip(w, a, b)


n = 2000
L1, L2, A, tau, Y = make_data(n, 1.0)
ps, beta = fitted_ps(L1, L2, A)
W = np.where(A == 1, 1 / ps, 1 / (1 - ps))
pA = A.mean()
SW = np.where(A == 1, pA / ps, (1 - pA) / (1 - ps))
print("Part A: one data set, n = 2000, moderate overlap")
print("  fitted PS coefficients", np.round(beta, 3), " (true -0.5, 1.0, 0.8)")
print(f"  treated {A.sum()}, untreated {n - A.sum()}")
print(f"  true ATE 1.500 (sample average of effects {tau.mean():.3f}); true ATT (sample) {tau[A == 1].mean():.3f}")
print(f"  naive difference            {Y[A == 1].mean() - Y[A == 0].mean():.3f}")
print(f"  Horvitz-Thompson IPW        {ht(Y, A, ps):.3f}")
print(f"  Hajek IPW (weights W)       {hajek(Y, A, W):.3f}")
print(f"  Hajek IPW (stabilized SW)   {hajek(Y, A, SW):.3f}")
print(f"  shift Y by +100: Horvitz-Thompson {ht(Y + 100, A, ps):.3f}, Hajek {hajek(Y + 100, A, W):.3f}")
WT = np.where(A == 1, 1.0, ps / (1 - ps))
print(f"  ATT weights (treated 1, untreated e/(1-e)): estimate {hajek(Y, A, WT):.3f}")
print(f"  W:  min {W.min():.2f}, max {W.max():.2f}, mean {W.mean():.3f}; "
      f"sum treated {W[A == 1].sum():.1f}, sum untreated {W[A == 0].sum():.1f}")
print(f"  SW: min {SW.min():.2f}, max {SW.max():.2f}, mean {SW.mean():.3f}")
print(f"  effective sample size: treated {ess(W[A == 1]):.0f} of {A.sum()}, "
      f"untreated {ess(W[A == 0]):.0f} of {n - A.sum()}")
one = np.ones(n)
print("  standardized mean difference  unweighted  IP-weighted")
for nm, x in (("L1", L1), ("L2", L2)):
    print(f"    {nm}                          {wsmd(x, A, one):+.3f}      {wsmd(x, A, W):+.3f}")

print("\nPart B: 400 synthetic data sets of n = 2000 per setting; true ATE = 1.5")
for label, s in (("moderate overlap (s = 1.0)", 1.0), ("poor overlap (s = 2.5)", 2.5)):
    res = {k: [] for k in ("Horvitz-Thompson", "Hajek", "Hajek, W truncated 1/99 pct", "Hajek, W truncated 5/95 pct")}
    maxw, ess1, ess0, minps, att_err = [], [], [], [], []
    for _ in range(400):
        L1, L2, A, tau, Y = make_data(n, s)
        ps, _ = fitted_ps(L1, L2, A)
        W = np.where(A == 1, 1 / ps, 1 / (1 - ps))
        res["Horvitz-Thompson"].append(ht(Y, A, ps))
        res["Hajek"].append(hajek(Y, A, W))
        res["Hajek, W truncated 1/99 pct"].append(hajek(Y, A, truncate(W, 1, 99)))
        res["Hajek, W truncated 5/95 pct"].append(hajek(Y, A, truncate(W, 5, 95)))
        WT = np.where(A == 1, 1.0, ps / (1 - ps))
        att_err.append(hajek(Y, A, WT) - tau[A == 1].mean())
        maxw.append(W.max())
        ess1.append(ess(W[A == 1]) / A.sum())
        ess0.append(ess(W[A == 0]) / (n - A.sum()))
        minps.append(min(ps.min(), 1 - ps.max()))
    print(f"  {label}")
    print(f"    median max weight {np.median(maxw):.1f}; median ESS share treated {np.median(ess1):.2f}, "
          f"untreated {np.median(ess0):.2f}; median smallest of e, 1-e {np.median(minps):.4f}")
    print("    estimator                      mean    bias     sd      RMSE")
    for k, v in res.items():
        v = np.array(v)
        b = v.mean() - TRUE_ATE
        print(f"    {k:30s} {v.mean():.3f}  {b:+.3f}  {v.std(ddof=1):.3f}  {np.sqrt(b ** 2 + v.var(ddof=1)):.3f}")
    print(f"    ATT weighting, error against each data set's true ATT: mean {np.mean(att_err):+.3f}, "
          f"sd {np.std(att_err, ddof=1):.3f}")
