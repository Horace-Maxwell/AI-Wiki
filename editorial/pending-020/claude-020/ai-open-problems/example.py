import numpy as np

# Illustration of ONE listed open problem (robustness and calibration under
# distribution shift) on synthetic data. Not a measurement of any real system.
rng = np.random.default_rng(7)


def sample(n, mean_x1):
    x = np.column_stack([rng.normal(mean_x1, 0.5, n), rng.normal(0.5, 1.5, n)])
    p_true = 1.0 / (1.0 + np.exp(-4.0 * (x[:, 1] - x[:, 0] ** 2)))   # same rule everywhere
    y = (rng.random(n) < p_true).astype(float)
    return x, y


def fit_logistic(x, y, steps=50):
    X = np.column_stack([np.ones(len(x)), x])
    w = np.zeros(3)
    for _ in range(steps):                                            # Newton's method
        p = 1.0 / (1.0 + np.exp(-X @ w))
        grad = X.T @ (p - y)
        hess = (X * (p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(3)
        w -= np.linalg.solve(hess, grad)
    return w


def predict(w, x):
    return 1.0 / (1.0 + np.exp(-(w[0] + x @ w[1:])))


def ece(conf, correct, bins=10):
    edges = np.linspace(0.5, 1.0, bins + 1)
    idx = np.clip(np.digitize(conf, edges) - 1, 0, bins - 1)
    return sum(np.mean(idx == b) * abs(correct[idx == b].mean() - conf[idx == b].mean())
               for b in range(bins) if np.any(idx == b))


x_tr, y_tr = sample(4000, 0.0)
w = fit_logistic(x_tr, y_tr)
mu, cov_inv = x_tr.mean(0), np.linalg.inv(np.cov(x_tr.T))
maha = lambda x: np.einsum("ij,jk,ik->i", x - mu, cov_inv, x - mu)   # squared Mahalanobis distance
limit = np.quantile(maha(x_tr), 0.99)
print("fitted weights (bias, x1, x2):", np.round(w, 3))
print("shift of x1 mean | accuracy | mean confidence | ECE (10 bins) | flagged by input check")
for shift in [0.0, 0.5, 1.0, 1.5, 2.0]:
    x_te, y_te = sample(20000, shift)
    p = predict(w, x_te)
    conf = np.maximum(p, 1 - p)
    correct = ((p > 0.5) == (y_te == 1)).astype(float)
    flagged = np.mean(maha(x_te) > limit)
    print(f"  {shift:3.1f}              | {correct.mean():.3f}    | {conf.mean():.3f}           | {ece(conf, correct):.3f}         | {flagged:.3f}")

print("reliability table at shift 2.0 (confidence bin: share of test points, accuracy)")
x_te, y_te = sample(20000, 2.0)
p = predict(w, x_te)
conf = np.maximum(p, 1 - p)
correct = ((p > 0.5) == (y_te == 1)).astype(float)
for lo, hi in [(0.5, 0.7), (0.7, 0.9), (0.9, 1.01)]:
    m = (conf >= lo) & (conf < hi)
    print(f"  {lo:.1f}-{min(hi, 1.0):.1f}: share {m.mean():.3f}, mean confidence {conf[m].mean():.3f}, accuracy {correct[m].mean():.3f}")
