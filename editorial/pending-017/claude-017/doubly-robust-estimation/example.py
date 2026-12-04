# Doubly robust (AIPW) estimation on synthetic data (original toy model, not real data).
import numpy as np

TRUE_ATE = 2.0


def simulate(rng, n):
    l1 = rng.normal(size=n)
    l2 = rng.normal(size=n)
    s = l1 ** 2 - 1.0
    e = 1.0 / (1.0 + np.exp(-(0.4 * l1 - 0.4 * l2 + 0.5 * s)))
    a = (rng.random(n) < e).astype(float)
    mu0 = l1 + l2 + 1.5 * s
    mu1 = mu0 + TRUE_ATE + 0.5 * l1
    y = np.where(a == 1, mu1, mu0) + rng.normal(size=n)
    return l1, l2, a, y, e, mu1


def design(l1, l2, rich):
    cols = [np.ones_like(l1), l1, l2]
    if rich:
        cols.append(l1 ** 2)
    return np.column_stack(cols)


def fit_logistic(x, a, steps=12):
    beta = np.zeros(x.shape[1])
    for _ in range(steps):
        p = 1.0 / (1.0 + np.exp(-x @ beta))
        hess = (x * (p * (1 - p))[:, None]).T @ x
        beta += np.linalg.solve(hess, x.T @ (a - p))
    return 1.0 / (1.0 + np.exp(-x @ beta))


def fit_ols_predict(x, y, mask):
    coef, *_ = np.linalg.lstsq(x[mask], y[mask], rcond=None)
    return x @ coef


def nuisance(l1, l2, a, y, ps_rich, or_rich):
    e_hat = fit_logistic(design(l1, l2, ps_rich), a)
    xo = design(l1, l2, or_rich)
    return e_hat, fit_ols_predict(xo, y, a == 1), fit_ols_predict(xo, y, a == 0)


def estimates(l1, l2, a, y, ps_rich, or_rich):
    e_hat, m1, m0 = nuisance(l1, l2, a, y, ps_rich, or_rich)
    reg = np.mean(m1 - m0)
    w1, w0 = a / e_hat, (1 - a) / (1 - e_hat)
    ipw = np.sum(w1 * y) / np.sum(w1) - np.sum(w0 * y) / np.sum(w0)
    aipw = np.mean(m1 - m0 + w1 * (y - m1) - w0 * (y - m0))
    return reg, ipw, aipw


SCENARIOS = [
    ("both models right", True, True),
    ("outcome model wrong", True, False),
    ("propensity model wrong", False, True),
    ("both models wrong", False, False),
]

rng = np.random.default_rng(2005)
n, reps = 2000, 300
data = [simulate(rng, n)[:4] for _ in range(reps)]
print(f"Part 1: true ATE = {TRUE_ATE:.2f}; n = {n}; {reps} synthetic data sets")
print(f"{'scenario':<24}{'estimator':<10}{'mean':>8}{'bias':>8}{'sd':>8}{'rmse':>8}")
for name, ps_rich, or_rich in SCENARIOS:
    res = np.array([estimates(*d, ps_rich, or_rich) for d in data])
    for j, label in enumerate(["OR", "IPW", "AIPW"]):
        col = res[:, j]
        rmse = np.sqrt(np.mean((col - TRUE_ATE) ** 2))
        print(f"{name:<24}{label:<10}{col.mean():8.3f}{col.mean() - TRUE_ATE:8.3f}"
              f"{col.std():8.3f}{rmse:8.3f}")

l1, l2, a, y, e, mu1 = simulate(np.random.default_rng(7), 100000)
print("\nPart 2: one data set, n = 100000; target E[Y(1)] = 2.000")
print(f"{'scenario':<24}{'AIPW mean':>10}{'error':>8}{'product':>9}")
for name, ps_rich, or_rich in SCENARIOS:
    e_hat, m1, _ = nuisance(l1, l2, a, y, ps_rich, or_rich)
    aipw1 = np.mean(m1 + a * (y - m1) / e_hat)
    product = np.mean((e - e_hat) / e_hat * (mu1 - m1))
    print(f"{name:<24}{aipw1:10.3f}{aipw1 - 2.0:8.3f}{product:9.3f}")
