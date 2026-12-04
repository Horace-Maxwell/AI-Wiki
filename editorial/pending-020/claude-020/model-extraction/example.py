# Model extraction against a toy prediction "API" that wraps a secret logistic
# regression. Everything is synthetic and runs locally; no real service is involved.
import numpy as np

rng = np.random.default_rng(2016)
d = 8
w_secret = rng.normal(0, 1.5, d)
b_secret = 0.3


def api(X, decimals=None, label_only=False):
    p = 1 / (1 + np.exp(-(X @ w_secret + b_secret)))
    if label_only:
        return (p > 0.5).astype(float)
    return p if decimals is None else np.round(p, decimals)


def queries(n):
    return rng.uniform(-1, 1, (n, d))  # features scaled to [-1, 1]


fresh = queries(10000)  # held-out inputs for measuring agreement


def agreement(w, b):
    return np.mean(((fresh @ w + b) > 0) == (api(fresh) > 0.5))


def solve(X, p):
    keep = (p > 0) & (p < 1)  # rounded scores of exactly 0 or 1 carry no usable log-odds
    A = np.column_stack([X[keep], np.ones(keep.sum())])
    theta = np.linalg.lstsq(A, np.log(p[keep] / (1 - p[keep])), rcond=None)[0]
    return theta[:d], theta[d]


def fit_labels(X, y, steps=50, lam=1e-4):
    A = np.column_stack([X, np.ones(len(X))])
    t = np.zeros(d + 1)
    for _ in range(steps):
        q = 1 / (1 + np.exp(-A @ t))
        H = A.T @ ((q * (1 - q))[:, None] * A) / len(y) + lam * np.eye(d + 1)
        t -= np.linalg.solve(H, A.T @ (q - y) / len(y) + lam * t)
    return t[:d], t[d]


print(f"secret model: {d} weights and a bias, so {d + 1} unknowns")
print(f"share of fresh inputs labelled 1: {np.mean(api(fresh) > 0.5):.3f}")
print()
print("1. Full-precision probabilities, equation solving")
X = queries(d + 1)
w_hat, b_hat = solve(X, api(X))
err = max(np.max(np.abs(w_hat - w_secret)), abs(b_hat - b_secret))
print(f"   queries {d + 1}: largest parameter error below 1e-9: {err < 1e-9}, agreement {agreement(w_hat, b_hat):.4f}")
print()
print("2. Rounded probabilities, equation solving (least squares)")
for decimals in [4, 2, 1]:
    for n in [d + 1, 10 * (d + 1)]:
        X = queries(n)
        p = api(X, decimals)
        w_hat, b_hat = solve(X, p)
        print(f"   round to {decimals} dp, queries {n:>3}: usable {int(np.sum((p > 0) & (p < 1))):>2}, "
              f"agreement {agreement(w_hat, b_hat):.4f}")
print()
print("3. Labels only, retraining on random queries")
for n in [9, 30, 100, 300, 1000, 3000, 10000]:
    scores = []
    for rep in range(5):
        X = queries(n)
        y = api(X, label_only=True)
        scores.append(agreement(*fit_labels(X, y)))
    print(f"   queries {n:>5}: mean agreement over 5 runs {np.mean(scores):.4f}")
