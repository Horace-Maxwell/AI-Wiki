# Propensity scores on synthetic data (original toy model, not real data).
import numpy as np

rng = np.random.default_rng(2017)


def fit_logit(X, a, iters=30):
    # plain Newton-Raphson for logistic regression
    beta = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ beta))
        grad = X.T @ (a - p)
        hess = (X * (p * (1 - p))[:, None]).T @ X
        beta = beta + np.linalg.solve(hess, grad)
    return beta


def smd(x, a):
    # standardized mean difference, pooled SD of the two groups
    m1, m0 = x[a == 1].mean(), x[a == 0].mean()
    return (m1 - m0) / np.sqrt((x[a == 1].var() + x[a == 0].var()) / 2)


def make_data(n, coef):
    L1 = rng.normal(size=n)
    L2 = (rng.random(n) < 0.4).astype(float)
    L3 = rng.normal(size=n)
    e = 1 / (1 + np.exp(-(coef[0] + coef[1] * L1 + coef[2] * L2 + coef[3] * L3)))
    A = (rng.random(n) < e).astype(int)
    tau = 2.0 + 1.0 * L1
    Y = 1.5 * L1 + 1.0 * L2 + 1.0 * L3 + rng.normal(size=n) + A * tau
    return L1, L2, L3, e, A, tau, Y


def strata_of(score, k):
    cuts = np.quantile(score, np.linspace(0, 1, k + 1)[1:-1])
    return np.searchsorted(cuts, score, side="right")


def stratified(Y, A, s, k):
    # strata lacking a treated or an untreated unit are dropped; weights renormalised
    est, keep = 0.0, np.zeros(len(Y), dtype=bool)
    for j in range(k):
        m = s == j
        if A[m].sum() == 0 or (1 - A[m]).sum() == 0:
            continue
        est += (Y[m & (A == 1)].mean() - Y[m & (A == 0)].mean()) * m.mean()
        keep |= m
    return est / keep.mean(), keep


def stratified_smd(x, A, s, k, sd):
    d = 0.0
    for j in range(k):
        m = s == j
        d += (x[m & (A == 1)].mean() - x[m & (A == 0)].mean()) * m.mean()
    return d / sd


def match(logit, A, caliper):
    # greedy 1:1 nearest neighbour on the logit, without replacement
    treated = rng.permutation(np.flatnonzero(A == 1))
    free = np.flatnonzero(A == 0)
    used = np.zeros(len(A), dtype=bool)
    pairs = []
    for t in treated:
        cand = free[~used[free]]
        if len(cand) == 0:
            break
        j = cand[np.argmin(np.abs(logit[cand] - logit[t]))]
        if abs(logit[j] - logit[t]) <= caliper:
            used[j] = True
            pairs.append((t, j))
    return np.array(pairs)


n = 5000
coef = (-1.0, 0.9, 0.8, -0.7)
L1, L2, L3, e, A, tau, Y = make_data(n, coef)
X = np.column_stack([np.ones(n), L1, L2, L3])
beta = fit_logit(X, A)
logit = X @ beta
ps = 1 / (1 + np.exp(-logit))
print("Part 1: good overlap, n = 5000")
print("  true PS coefficients  ", np.round(coef, 3))
print("  fitted PS coefficients", np.round(beta, 3))
print(f"  treated {A.sum()}, untreated {n - A.sum()}")
print(f"  true ATE (sample) {tau.mean():.3f}, true ATT (sample) {tau[A == 1].mean():.3f}")
print(f"  naive difference  {Y[A == 1].mean() - Y[A == 0].mean():.3f}")

names = ["L1", "L2", "L3"]
covs = [L1, L2, L3]
s5 = strata_of(ps, 5)
print("  covariate balance (standardized mean difference)")
print("    covariate  before   within PS quintiles")
for nm, x in zip(names, covs):
    sd = np.sqrt((x[A == 1].var() + x[A == 0].var()) / 2)
    print(f"    {nm}        {smd(x, A):+.3f}   {stratified_smd(x, A, s5, 5, sd):+.3f}")
print("  share treated in each PS quintile:",
      " ".join(f"{A[s5 == j].mean():.2f}" for j in range(5)))
for k in (5, 10, 20):
    est, _ = stratified(Y, A, strata_of(ps, k), k)
    print(f"  stratified on {k:2d} PS strata: ATE estimate {est:.3f}")

pairs = match(logit, A, 0.2 * logit.std())
t, c = pairs[:, 0], pairs[:, 1]
print(f"  1:1 caliper matching: {len(pairs)} of {A.sum()} treated matched")
print(f"    ATT estimate {np.mean(Y[t] - Y[c]):.3f} (true ATT of matched treated {tau[t].mean():.3f})")
unm = np.setdiff1d(np.flatnonzero(A == 1), t)
print(f"    matched treated: mean PS {ps[t].mean():.3f}, mean L1 {L1[t].mean():+.3f}; "
      f"unmatched treated: mean PS {ps[unm].mean():.3f}, mean L1 {L1[unm].mean():+.3f}")
idx = np.concatenate([t, c])
am = np.concatenate([np.ones(len(t), int), np.zeros(len(c), int)])
print("    SMD after matching:",
      " ".join(f"{nm} {smd(x[idx], am):+.3f}" for nm, x in zip(names, covs)))

X2 = np.column_stack([np.ones(n), L1, L2])
ps2 = 1 / (1 + np.exp(-X2 @ fit_logit(X2, A)))
s2 = strata_of(ps2, 10)
est2, _ = stratified(Y, A, s2, 10)
sd3 = np.sqrt((L3[A == 1].var() + L3[A == 0].var()) / 2)
print(f"  PS model without L3: 10-strata ATE estimate {est2:.3f}, "
      f"L3 SMD within strata {stratified_smd(L3, A, s2, 10, sd3):+.3f}")

print("\nPart 2: poor overlap (same model, coefficients times 3)")
coef3 = tuple(3 * b if i else b for i, b in enumerate(coef))
L1, L2, L3, e, A, tau, Y = make_data(n, coef3)
X = np.column_stack([np.ones(n), L1, L2, L3])
logit = X @ fit_logit(X, A)
ps = 1 / (1 + np.exp(-logit))
print(f"  true ATE (sample) {tau.mean():.3f}, true ATT (sample) {tau[A == 1].mean():.3f}")
print(f"  share with fitted PS < 0.05 or > 0.95: {np.mean((ps < 0.05) | (ps > 0.95)):.3f}")
print(f"  treated with PS above every untreated unit: {np.sum(ps[A == 1] > ps[A == 0].max())}")
s10 = strata_of(ps, 10)
print("  untreated units per PS decile:", " ".join(str(int(np.sum(A[s10 == j] == 0))) for j in range(10)))
print("  treated units per PS decile:  ", " ".join(str(int(np.sum(A[s10 == j] == 1))) for j in range(10)))
for k in (5, 10, 20):
    est, keep = stratified(Y, A, strata_of(ps, k), k)
    print(f"  stratified on {k:2d} PS strata: estimate {est:.3f}, units kept {keep.mean():.2f}, "
          f"true effect in kept units {tau[keep].mean():.3f}")
pairs = match(logit, A, 0.2 * logit.std())
t, c = pairs[:, 0], pairs[:, 1]
print(f"  1:1 caliper matching: {len(pairs)} of {A.sum()} treated matched")
print(f"    estimate {np.mean(Y[t] - Y[c]):.3f}; true effect in matched treated {tau[t].mean():.3f}; "
      f"true ATT {tau[A == 1].mean():.3f}")
