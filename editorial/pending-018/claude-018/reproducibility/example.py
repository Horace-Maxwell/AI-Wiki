# Where does run-to-run spread in a benchmark score come from?
# A tiny one-hidden-layer network on synthetic data; every source of randomness
# has its own seed so that each can be varied alone. All numbers are synthetic.
import numpy as np
from math import erf, sqrt

POOL, N_TEST, D, H = 3000, 1000, 10, 16
data_rng = np.random.default_rng(7)
Xp = data_rng.normal(0, 1, (POOL, D))
w_true = data_rng.normal(0, 1, D)
logit = Xp @ w_true + 1.5 * np.sin(2 * Xp[:, 0]) * Xp[:, 1]
yp = (data_rng.uniform(0, 1, POOL) < 1 / (1 + np.exp(-logit))).astype(float)


def train_and_test(split=0, init=0, order=0, nudge=0.0, epochs=8, lr=0.3, batch=50,
                   probs=False):
    perm = np.random.default_rng(1000 + split).permutation(POOL)
    te, tr = perm[:N_TEST], perm[N_TEST:]
    r = np.random.default_rng(2000 + init)
    W1 = r.normal(0, 1 / np.sqrt(D), (D, H))
    W1[0, 0] += nudge  # a change in the last digits, like a different rounding
    b1, W2, b2 = np.zeros(H), r.normal(0, 1 / np.sqrt(H), H), 0.0
    o = np.random.default_rng(3000 + order)
    for _ in range(epochs):
        idx = tr[o.permutation(len(tr))]
        for s in range(0, len(idx), batch):
            X, y = Xp[idx[s:s + batch]], yp[idx[s:s + batch]]
            A = np.tanh(X @ W1 + b1)
            p = 1 / (1 + np.exp(-(A @ W2 + b2)))
            g = (p - y) / len(y)
            gA = np.outer(g, W2) * (1 - A ** 2)
            W2 -= lr * A.T @ g
            b2 -= lr * g.sum()
            W1 -= lr * X.T @ gA
            b1 -= lr * gA.sum(0)
    p = 1 / (1 + np.exp(-(np.tanh(Xp[te] @ W1 + b1) @ W2 + b2)))
    return p if probs else np.mean((p > 0.5) == yp[te])


K = 20
print("test accuracy over %d runs, varying one source at a time (others fixed at 0):" % K)
sources = {
    "last-digit nudge": [train_and_test(nudge=1e-7 * (i + 1)) for i in range(K)],
    "initialization": [train_and_test(init=i) for i in range(K)],
    "data order": [train_and_test(order=i) for i in range(K)],
    "train/test split": [train_and_test(split=i) for i in range(K)],
    "all together": [train_and_test(split=i, init=i, order=i) for i in range(K)],
}
sd = {}
for name, accs in sources.items():
    a = np.array(accs)
    sd[name] = a.std(ddof=1)
    print("  %-17s mean %.4f  sd %.4f  range %.3f to %.3f"
          % (name, a.mean(), sd[name], a.min(), a.max()))
p_hat = np.mean(sources["all together"])
print("  binomial sd for %d test examples at accuracy %.3f: %.4f"
      % (N_TEST, p_hat, sqrt(p_hat * (1 - p_hat) / N_TEST)))
p0 = train_and_test(probs=True)
shift = max(np.abs(train_and_test(nudge=1e-7 * (i + 1), probs=True) - p0).max() for i in range(K))
print("  largest change in any test probability after a nudge: %.1e" % shift)
print("  identical rerun (all seeds 0) twice: %.4f and %.4f"
      % (train_and_test(), train_and_test()))

print()
print("fixing the split makes repeated runs correlated:")
within = np.array([[train_and_test(split=s, init=i, order=i) for i in range(5)]
                   for s in range(6)])
split_means = within.mean(axis=1)
print("  mean of 5 runs (new init and order each) on each of 6 fixed splits: "
      + " ".join("%.4f" % m for m in split_means))
naive_se = np.sqrt(np.mean(within.var(axis=1, ddof=1)) / 5)
print("  sd of those means %.4f; standard error the 5 runs suggest %.4f"
      % (split_means.std(ddof=1), naive_se))

print()
sigma = sd["all together"]
print("how many runs per method to detect a true gap (80%% power, 5%% two-sided), "
      "single-run sd %.4f:" % sigma)
z = 1.959964 + 0.841621
for gap in (0.005, 0.01, 0.02):
    n = int(np.ceil(2 * (z * sigma / gap) ** 2))
    p_better = 0.5 * (1 + erf(gap / (sigma * sqrt(2)) / sqrt(2)))
    print("  gap %.3f: about %3d runs each; P(one run of B beats one run of A) = %.2f"
          % (gap, n, p_better))

print()
print("floating-point addition is not associative:")
print("  (0.1 + 0.2) + 0.3 = %r" % ((0.1 + 0.2) + 0.3))
print("  0.1 + (0.2 + 0.3) = %r" % (0.1 + (0.2 + 0.3)))
v = np.random.default_rng(5).normal(0, 1, 100000).astype(np.float32)
fwd = np.float32(0)
for t in v:
    fwd += t
rev = np.float32(0)
for t in v[::-1]:
    rev += t
print("  float32 sum of 100000 numbers: forward %.6f, reversed %.6f, "
      "pairwise %.6f, float64 %.6f" % (fwd, rev, v.sum(), v.astype(np.float64).sum()))
