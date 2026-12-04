# Permutation importance on synthetic data (original toy example, not real data).
import numpy as np

rng = np.random.default_rng(2017)


def make_data(n, beta, rho):
    # x1 and x2 are standard normal with correlation rho; x3 and x4 are independent
    x1 = rng.normal(size=n)
    x2 = rho * x1 + np.sqrt(1 - rho ** 2) * rng.normal(size=n)
    X = np.column_stack([x1, x2, rng.normal(size=n), rng.normal(size=n)])
    y = X @ np.array(beta) + 0.5 * rng.normal(size=n)
    return X, y


def fit_linear(X, y):
    A = np.column_stack([np.ones(len(X)), X])
    coef = np.linalg.lstsq(A, y, rcond=None)[0]
    return lambda Z: coef[0] + Z @ coef[1:]


def fit_knn(X, y, k):
    def predict(Z):
        d2 = (Z ** 2).sum(1)[:, None] - 2 * Z @ X.T + (X ** 2).sum(1)[None, :]
        idx = np.argpartition(d2, k - 1, axis=1)[:, :k]
        return y[idx].mean(1)
    return predict


def mse(model, X, y):
    return float(np.mean((y - model(X)) ** 2))


def shuffle(X, j, groups=None):
    # groups=None: plain permutation of column j; otherwise permute only inside each group
    Xp = X.copy()
    if groups is None:
        Xp[:, j] = rng.permutation(X[:, j])
    else:
        for g in np.unique(groups):
            rows = np.flatnonzero(groups == g)
            Xp[rows, j] = X[rng.permutation(rows), j]
    return Xp


def importance(model, X, y, j, repeats=5, groups=None):
    base = mse(model, X, y)
    rises = [mse(model, shuffle(X, j, groups), y) - base for _ in range(repeats)]
    return base, float(np.mean(rises)), float(np.std(rises))


def num(v):
    # print 3 decimals without a "-0.000"
    return f"{round(v, 3) + 0.0:.3f}"


def bins_of(v, count=20):
    # quantile bins of a conditioning feature (a coarse stand-in for P(x_j | x_k))
    edges = np.quantile(v, np.linspace(0, 1, count + 1)[1:-1])
    return np.searchsorted(edges, v)


names = ["x1", "x2", "x3", "x4"]

print("Part 1: training data vs test data (y = x1 + x2 + x3 + noise; x4 is pure noise)")
Xtr, ytr = make_data(1000, [1.0, 1.0, 1.0, 0.0], 0.0)
Xte, yte = make_data(1000, [1.0, 1.0, 1.0, 0.0], 0.0)
knn = fit_knn(Xtr, ytr, 5)
print(f"  5-NN mean squared error: train {mse(knn, Xtr, ytr):.3f}, test {mse(knn, Xte, yte):.3f}")
for j in range(4):
    _, tr, _ = importance(knn, Xtr, ytr, j)
    _, te, sd = importance(knn, Xte, yte, j)
    print(f"  {names[j]}: importance on train {tr:6.3f}, on test {te:6.3f} (sd over 5 shuffles {sd:.3f})")

print()
print("Part 2: linear model, x1 and x2 correlated (rho = 0.9), y = x1 + x2 + x3 + noise")
Xtr, ytr = make_data(2000, [1.0, 1.0, 1.0, 0.0], 0.9)
Xte, yte = make_data(2000, [1.0, 1.0, 1.0, 0.0], 0.9)
lin = fit_linear(Xtr, ytr)
coef = np.linalg.lstsq(np.column_stack([np.ones(len(Xtr)), Xtr]), ytr, rcond=None)[0]
print("  fitted slopes " + " ".join(f"{c:.3f}" for c in coef[1:]))
groups = {0: bins_of(Xte[:, 1]), 1: bins_of(Xte[:, 0])}
base = mse(lin, Xte, yte)
print(f"  test mean squared error {base:.3f}")
for j in range(3):
    _, plain, _ = importance(lin, Xte, yte, j)
    line = f"  {names[j]}: plain {plain:.3f}  ratio {(base + plain) / base:.2f}"
    if j in groups:
        _, cond, _ = importance(lin, Xte, yte, j, groups=groups[j])
        line += f"  | conditional (permute within 20 bins of the partner) {cond:.3f}"
    print(line)
print(f"  theory for beta = 1, unit variance: plain 2.000, conditional 2(1 - rho^2) = {2 * (1 - 0.9 ** 2):.3f}")

print()
print("Part 3: x2 does not enter y (y = x1 + x3 + noise) but is correlated with x1 (rho = 0.9)")
Xtr, ytr = make_data(1000, [1.0, 0.0, 1.0, 0.0], 0.9)
Xte, yte = make_data(1000, [1.0, 0.0, 1.0, 0.0], 0.9)
models = {"linear": fit_linear(Xtr, ytr), "10-NN": fit_knn(Xtr, ytr, 10)}
groups = {0: bins_of(Xte[:, 1]), 1: bins_of(Xte[:, 0])}
for label, model in models.items():
    base = mse(model, Xte, yte)
    out = []
    for j in range(3):
        _, plain, _ = importance(model, Xte, yte, j)
        text = f"{names[j]} {num(plain)}"
        if j in groups:
            _, cond, _ = importance(model, Xte, yte, j, groups=groups[j])
            text += f" (cond {num(cond)})"
        out.append(text)
    print(f"  {label:6s} test MSE {base:.3f}: " + ", ".join(out))

Xp = shuffle(Xte, 1)
far = np.abs(Xp[:, 1] - 0.9 * Xp[:, 0]) > 3 * np.sqrt(1 - 0.9 ** 2)
far0 = np.abs(Xte[:, 1] - 0.9 * Xte[:, 0]) > 3 * np.sqrt(1 - 0.9 ** 2)
print(f"  rows more than 3 conditional SDs off the x1-x2 band: original {far0.mean():.3f}, after shuffling x2 {far.mean():.3f}")
