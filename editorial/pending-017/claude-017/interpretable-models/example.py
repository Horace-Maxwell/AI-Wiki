# Interpretable models on synthetic data (original toy model, not real data).
import numpy as np

rng = np.random.default_rng(2019)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def logistic_l1(X, y, lam, steps=3000, lr=0.5):
    # proximal gradient (ISTA) for L1-penalized logistic regression; lam = 0 is plain logistic
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(steps):
        p = sigmoid(X @ w + b)
        w = w - lr * X.T @ (p - y) / len(y)
        b = b - lr * np.mean(p - y)
        w = np.sign(w) * np.maximum(np.abs(w) - lr * lam, 0.0)
    return w, b


def knn_predict(Xtr, ytr, Xte, k):
    d = ((Xte[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    idx = np.argpartition(d, k, axis=1)[:, :k]
    return ytr[idx].mean(1)


def best_split(X, y, min_leaf):
    # exhaustive search for the split with the lowest weighted Gini impurity
    best = (np.inf, None, None)
    n = len(y)
    for j in range(X.shape[1]):
        o = np.argsort(X[:, j], kind="stable")
        xs, ys = X[o, j], y[o]
        k = np.arange(1, n)
        pl = np.cumsum(ys)[:-1] / k
        pr = (ys.sum() - np.cumsum(ys)[:-1]) / (n - k)
        g = (k * 2 * pl * (1 - pl) + (n - k) * 2 * pr * (1 - pr)) / n
        ok = (xs[1:] > xs[:-1]) & (k >= min_leaf) & (n - k >= min_leaf)
        if ok.any():
            i = int(np.argmin(np.where(ok, g, np.inf)))
            if g[i] < best[0]:
                best = (g[i], j, (xs[i] + xs[i + 1]) / 2)
    return best[1], best[2]


def tree(X, y, depth, min_leaf=20):
    if depth == 0 or y.min() == y.max():
        return float(y.mean())
    j, t = best_split(X, y, min_leaf)
    if j is None:
        return float(y.mean())
    m = X[:, j] <= t
    return (j, t, tree(X[m], y[m], depth - 1, min_leaf), tree(X[~m], y[~m], depth - 1, min_leaf))


def tree_predict(node, x):
    while isinstance(node, tuple):
        j, t, lo, hi = node
        node = lo if x[j] <= t else hi
    return node


def rules(node, path=()):
    if not isinstance(node, tuple):
        cond = " AND ".join(path) if path else "always"
        print(f"    IF {cond} THEN P(y=1) = {node:.2f}")
        return 1
    j, t, lo, hi = node
    return rules(lo, path + (f"x{j + 1} <= {t:.2f}",)) + rules(hi, path + (f"x{j + 1} > {t:.2f}",))


def acc(p, y):
    return np.mean((p > 0.5) == y)


print("Part 1: sparse truth, 3 of 20 features matter (train 400, test 5000)")
p = 20
Xtr, Xte = rng.normal(size=(400, p)), rng.normal(size=(5000, p))
w_true = np.zeros(p)
w_true[:3] = [1.5, -1.0, 0.8]
ytr = (rng.random(400) < sigmoid(Xtr @ w_true)).astype(float)
yte = (rng.random(5000) < sigmoid(Xte @ w_true)).astype(float)
w_d, b_d = logistic_l1(Xtr, ytr, 0.0)
w_s, b_s = logistic_l1(Xtr, ytr, 0.05)
print(f"  dense logistic: {np.sum(w_d != 0)} nonzero weights, test accuracy {acc(sigmoid(Xte @ w_d + b_d), yte):.3f}")
print(f"  L1 logistic (lambda 0.05): {np.sum(w_s != 0)} nonzero weights, test accuracy {acc(sigmoid(Xte @ w_s + b_s), yte):.3f}")
print("    nonzero weights:", ", ".join(f"x{j + 1} {w_s[j]:+.2f}" for j in np.flatnonzero(w_s)))
print(f"  25-nearest-neighbour classifier: test accuracy {acc(knn_predict(Xtr, ytr, Xte, 25), yte):.3f}")
print(f"  true model (Bayes rule): test accuracy {acc(sigmoid(Xte @ w_true), yte):.3f}")

print("\nPart 2: rule-shaped truth, y = 1 if x1 > 0.5 and x2 > 0, 10% labels flipped")
Xtr, Xte = rng.normal(size=(1000, 5)), rng.normal(size=(5000, 5))


def rule_labels(X):
    y = ((X[:, 0] > 0.5) & (X[:, 1] > 0)).astype(float)
    flip = rng.random(len(y)) < 0.1
    return np.where(flip, 1 - y, y)


ytr, yte = rule_labels(Xtr), rule_labels(Xte)
T = tree(Xtr, ytr, depth=2)
print("  depth-2 tree, learned rules:")
leaves = rules(T)
pt = np.array([tree_predict(T, x) for x in Xte])
print(f"  depth-2 tree: {leaves} leaves, test accuracy {acc(pt, yte):.3f}")
w, b = logistic_l1(Xtr, ytr, 0.0)
print(f"  logistic regression (no interaction terms): test accuracy {acc(sigmoid(Xte @ w + b), yte):.3f}")
print(f"  25-nearest-neighbour classifier: test accuracy {acc(knn_predict(Xtr, ytr, Xte, 25), yte):.3f}")

print("\nPart 3: additive truth y = 2 sin(1.5 x1) + x2^2 + 0.5 x3 + noise (train 1000, test 2000)")


def backfit(X, y, bins=16, sweeps=20):
    # additive model with one piecewise-constant shape function per feature
    edges = np.linspace(-2, 2, bins + 1)
    B = np.clip(np.digitize(X, edges) - 1, 0, bins - 1)
    f = np.zeros((X.shape[1], bins))
    b0 = y.mean()
    for _ in range(sweeps):
        for j in range(X.shape[1]):
            r = y - b0 - sum(f[k][B[:, k]] for k in range(X.shape[1]) if k != j)
            cnt = np.bincount(B[:, j], minlength=bins)
            f[j] = np.bincount(B[:, j], weights=r, minlength=bins) / np.maximum(cnt, 1)
            f[j] -= np.average(f[j], weights=cnt)
    return b0, f, edges


def gam_predict(b0, f, edges, X):
    B = np.clip(np.digitize(X, edges) - 1, 0, len(edges) - 2)
    return b0 + sum(f[j][B[:, j]] for j in range(X.shape[1]))


def r2(pred, y):
    return 1 - np.mean((y - pred) ** 2) / np.var(y)


def make(n, inter):
    X = rng.uniform(-2, 2, size=(n, 5))
    y = 2 * np.sin(1.5 * X[:, 0]) + X[:, 1] ** 2 + 0.5 * X[:, 2] + inter * X[:, 0] * X[:, 1]
    return X, y + rng.normal(scale=0.5, size=n)


for inter in (0.0, 1.5):
    if inter:
        print("\n  same, plus an interaction term 1.5 x1 x2:")
    Xtr, ytr = make(1000, inter)
    Xte, yte = make(2000, inter)
    A = np.column_stack([np.ones(1000), Xtr])
    beta = np.linalg.lstsq(A, ytr, rcond=None)[0]
    b0, f, edges = backfit(Xtr, ytr)
    print(f"  linear regression test R^2 {r2(np.column_stack([np.ones(2000), Xte]) @ beta, yte):.3f}")
    print(f"  additive model (16 bins per feature) test R^2 {r2(gam_predict(b0, f, edges, Xte), yte):.3f}")
    print(f"  25-nearest-neighbour regression test R^2 {r2(knn_predict(Xtr, ytr, Xte, 25), yte):.3f}")
    if not inter:
        print("  shape of x2 at bins centred -1.875, -0.125, 1.875:",
              " ".join(f"{f[1][i]:+.2f}" for i in (0, 7, 15)),
              "(true x2^2 minus its mean: +2.18 -1.32 +2.18)")
        print("  range of the noise shapes x4, x5:",
              f"{np.ptp(f[3]):.2f} {np.ptp(f[4]):.2f}")
