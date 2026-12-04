# Heterogeneous treatment effects on synthetic data (original toy model, not real data).
import numpy as np


def mu0(x):
    return 2.0 * np.sin(2 * np.pi * x) + 1.0 * (x > 0.5)


def tau(x):
    return 0.5 + 2.0 * x


def poly(x, degree):
    return np.column_stack([x ** k for k in range(degree + 1)])


def ols(features, y):
    coef, *_ = np.linalg.lstsq(features, y, rcond=None)
    return coef


def learners(x, a, y, grid, p):
    t, c = a == 1, a == 0
    # S-learner: one additive model with the treatment as a feature
    coef = ols(np.column_stack([poly(x, 5), a]), y)
    s_hat = np.full_like(grid, coef[-1])
    # T-learner: separate flexible fits, then subtract
    c1, c0 = ols(poly(x[t], 5), y[t]), ols(poly(x[c], 5), y[c])
    t_hat = poly(grid, 5) @ c1 - poly(grid, 5) @ c0
    # X-learner: impute individual effects, fit a simple (linear) model to them
    d1 = y[t] - poly(x[t], 5) @ c0
    d0 = poly(x[c], 5) @ c1 - y[c]
    tau1 = poly(grid, 1) @ ols(poly(x[t], 1), d1)
    tau0 = poly(grid, 1) @ ols(poly(x[c], 1), d0)
    x_hat = p * tau0 + (1 - p) * tau1
    return {"S": s_hat, "T": t_hat, "X": x_hat}


rng = np.random.default_rng(2019)
n, p, reps = 2000, 0.1, 200
grid = (np.arange(300) + 0.5) / 300
thirds = [grid < 1 / 3, (grid >= 1 / 3) & (grid < 2 / 3), grid >= 2 / 3]
errors = {k: [] for k in "STX"}
for _ in range(reps):
    x = rng.random(n)
    a = (rng.random(n) < p).astype(float)
    y = mu0(x) + a * tau(x) + rng.normal(size=n)
    for k, est in learners(x, a, y, grid, p).items():
        errors[k].append(est - tau(grid))
print(f"Part A: n = {n}, treated share {p}, {reps} synthetic data sets")
print("true mean CATE by third of x: "
      + "  ".join(f"{tau(grid[m]).mean():.3f}" for m in thirds))
print(f"{'learner':<10}{'rmse all':>9}{'rmse low':>9}{'rmse mid':>9}{'rmse high':>10}"
      f"{'bias low':>9}{'bias high':>10}")
for k in "STX":
    err = np.array(errors[k])
    rmse = [np.sqrt(np.mean(err[:, m] ** 2)) for m in thirds]
    bias = [err[:, m].mean() for m in (thirds[0], thirds[2])]
    print(f"{k + '-learner':<10}{np.sqrt(np.mean(err ** 2)):9.3f}{rmse[0]:9.3f}{rmse[1]:9.3f}"
          f"{rmse[2]:10.3f}{bias[0]:9.3f}{bias[1]:10.3f}")


def subgroup_z(xb, a, y):
    # z statistic for "effect when X_j = 1" minus "effect when X_j = 0", for each column j
    zs, highs = [], []
    for j in range(xb.shape[1]):
        eff, var = [], []
        for v in (1, 0):
            m = xb[:, j] == v
            y1, y0 = y[m & (a == 1)], y[m & (a == 0)]
            eff.append(y1.mean() - y0.mean())
            var.append(y1.var(ddof=1) / y1.size + y0.var(ddof=1) / y0.size)
        zs.append((eff[0] - eff[1]) / np.sqrt(var[0] + var[1]))
        highs.append(max(eff))
    return np.array(zs), np.array(highs)


rng = np.random.default_rng(2016)
n, k, reps = 1000, 20, 500
found_naive, found_honest, best_naive, best_honest = 0, 0, [], []
for _ in range(reps):
    xb = (rng.random((n, k)) < 0.5).astype(int)
    a = (rng.random(n) < 0.5).astype(float)
    y = 0.2 * a + rng.normal(size=n)
    z, highs = subgroup_z(xb, a, y)
    j = np.argmax(np.abs(z))
    found_naive += np.abs(z[j]) > 1.96
    best_naive.append(highs.max())
    half = np.arange(n) < n // 2
    z_a, _ = subgroup_z(xb[half], a[half], y[half])
    j = np.argmax(np.abs(z_a))
    z_b, _ = subgroup_z(xb[~half][:, [j]], a[~half], y[~half])
    found_honest += np.abs(z_b[0]) > 1.96
    m = xb[~half][:, j] == (1 if z_a[j] > 0 else 0)
    ab, yb = a[~half][m], y[~half][m]
    best_honest.append(yb[ab == 1].mean() - yb[ab == 0].mean())
print(f"\nPart B: randomized, n = {n}, {k} binary covariates, true effect 0.2 for everyone,"
      f" {reps} synthetic data sets")
print(f"search all {k} splits on all data: share with some |z| > 1.96 = {found_naive / reps:.3f};"
      f" mean of the largest subgroup effect = {np.mean(best_naive):.3f}")
print(f"choose on half A, test on half B:  share with |z| > 1.96 = {found_honest / reps:.3f};"
      f" mean effect of the chosen subgroup = {np.mean(best_honest):.3f}")
