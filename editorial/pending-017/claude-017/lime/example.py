# LIME from scratch on a synthetic black box (original toy model, not real data).
import numpy as np


def black_box(X):
    # the "unknown" model: curved in x1 and x2, linear in x3
    return 2 * np.sin(1.5 * X[:, 0]) + X[:, 1] ** 2 + 0.5 * X[:, 2]


def lime_tabular(f, x0, mu, sd, width, n, seed, lam=0.01):
    # tabular LIME: sample each feature from N(mean, sd) of the training data,
    # weight samples by an exponential kernel on standardized distance to x0,
    # then fit a weighted ridge regression on standardized features
    rng = np.random.default_rng(seed)
    Z = mu + sd * rng.standard_normal((n, len(x0)))
    U = (Z - x0) / sd
    w = np.exp(-(U ** 2).sum(1) / width ** 2)
    y = f(Z)
    A = np.column_stack([np.ones(n), U])
    P = lam * np.eye(A.shape[1])
    P[0, 0] = 0.0
    beta = np.linalg.solve(A.T @ (w[:, None] * A) + P, A.T @ (w * y))
    resid = y - A @ beta
    ybar = (w * y).sum() / w.sum()
    r2 = 1 - (w * resid ** 2).sum() / (w * (y - ybar) ** 2).sum()
    ess = w.sum() ** 2 / (w ** 2).sum()
    return beta[1:], r2, ess


rng = np.random.default_rng(2016)
Xtrain = rng.standard_normal((2000, 3))
mu, sd = Xtrain.mean(0), Xtrain.std(0)
x0 = np.array([1.0, 1.0, 0.5])
default_width = 0.75 * np.sqrt(3)

print("Part 1: one instance, three kernel widths")
print("instance x0 =", x0, " f(x0) = %.3f" % black_box(x0[None])[0])
grad = np.array([3 * np.cos(1.5 * x0[0]), 2 * x0[1], 0.5]) * sd
print("true local slopes per training SD: x1 %+.3f  x2 %+.3f  x3 %+.3f" % tuple(grad))
for width in [0.25, default_width, 3.0]:
    coef, r2, ess = lime_tabular(black_box, x0, mu, sd, width, 5000, seed=1)
    print("width %.2f: x1 %+.3f  x2 %+.3f  x3 %+.3f  weighted R2 %.3f  eff. samples %6.1f"
          % (width, *coef, r2, ess))

print()
print("Part 2: same instance, five random seeds, n = 1000 samples")
for width in [0.25, default_width]:
    C = np.array([lime_tabular(black_box, x0, mu, sd, width, 1000, seed=s)[0] for s in range(5)])
    ranks = ["".join("123"[j] for j in np.argsort(-np.abs(c))) for c in C]
    print("width %.2f: x1 from %+.3f to %+.3f, x2 from %+.3f to %+.3f, ranking by |coef|: %s"
          % (width, C[:, 0].min(), C[:, 0].max(), C[:, 1].min(), C[:, 1].max(), " ".join(ranks)))

print()
print("Part 3: a scaffolded model that hides its use of x1")
# real data: x3 is a near copy of x1; the scaffold checks that relation
Xreal = rng.standard_normal((2000, 3))
Xreal[:, 2] = Xreal[:, 0] + 0.05 * rng.standard_normal(2000)
mu_r, sd_r = Xreal.mean(0), Xreal.std(0)


def biased(X):
    return (X[:, 0] > 0).astype(float)


def innocuous(X):
    return (X[:, 1] > 0).astype(float)


def in_dist(X):
    return np.abs(X[:, 2] - X[:, 0]) < 0.2


def scaffold(X):
    return np.where(in_dist(X), biased(X), innocuous(X))


print("agreement of scaffold with biased model on real data: %.1f%%"
      % (100 * np.mean(scaffold(Xreal) == biased(Xreal))))
Zcheck = mu_r + sd_r * np.random.default_rng(7).standard_normal((20000, 3))
print("share of LIME samples that pass the in-distribution check: %.1f%%"
      % (100 * np.mean(in_dist(Zcheck))))
tests = Xreal[:50]
top = {"biased": [], "scaffold": []}
for i, x in enumerate(tests):
    for name, model in [("biased", biased), ("scaffold", scaffold)]:
        coef, _, _ = lime_tabular(model, x, mu_r, sd_r, default_width, 2000, seed=100 + i)
        top[name].append(int(np.argmax(np.abs(coef))))
for name in ["biased", "scaffold"]:
    t = np.array(top[name])
    print("%-8s: top feature is x1 in %2d/50, x2 in %2d/50, x3 in %2d/50"
          % (name, np.sum(t == 0), np.sum(t == 1), np.sum(t == 2)))
coef_b, _, _ = lime_tabular(biased, tests[0], mu_r, sd_r, default_width, 2000, seed=100)
coef_s, _, _ = lime_tabular(scaffold, tests[0], mu_r, sd_r, default_width, 2000, seed=100)
print("first test point", np.round(tests[0], 2))
print("  biased   coefficients: x1 %+.3f  x2 %+.3f  x3 %+.3f" % tuple(coef_b))
print("  scaffold coefficients: x1 %+.3f  x2 %+.3f  x3 %+.3f" % tuple(coef_s))
