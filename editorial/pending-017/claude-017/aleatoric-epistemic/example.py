# Aleatoric vs epistemic uncertainty with bootstrap ensembles (synthetic data only).
import numpy as np

rng = np.random.default_rng(1703)


def true_mean(x):
    return np.sin(x)


def true_sd(x):
    return 0.1 * np.exp(0.5 * x)  # noise grows with x: heteroscedastic


centers = np.linspace(-0.5, 3.5, 9)


def features(x):
    x = np.atleast_1d(x)
    return np.exp(-0.5 * ((x[:, None] - centers[None, :]) / 0.5) ** 2)


def var_features(x):
    x = np.atleast_1d(x)
    return np.c_[np.ones_like(x), x]  # log variance is linear in x


def fit_mean_and_logvar(x, y, iters=20, ridge=1e-2):
    # Gaussian negative log-likelihood 0.5*exp(-s)*(y-mu)^2 + 0.5*s with s = log variance:
    # weighted least squares for the mean, Fisher scoring steps for the log variance
    P, Q = features(x), var_features(x)
    k = P.shape[1]
    gamma = np.array([np.log(np.var(y)), 0.0])
    for _ in range(iters):
        wts = np.exp(-(Q @ gamma))
        beta = np.linalg.solve(P.T @ (wts[:, None] * P) + ridge * np.eye(k), P.T @ (wts * y))
        r2 = (y - P @ beta) ** 2
        g = Q.T @ (0.5 - 0.5 * r2 * wts) / len(y)
        H = 0.5 * Q.T @ Q / len(y)  # expected Hessian (Fisher scoring)
        gamma -= np.linalg.solve(H, g)
    return beta, gamma


def ensemble(x, y, M=30):
    members = []
    for _ in range(M):
        idx = rng.integers(0, len(x), len(x))  # bootstrap resample
        members.append(fit_mean_and_logvar(x[idx], y[idx]))
    return members


def decompose(members, xq):
    P, Q = features(xq), var_features(xq)
    mus = np.array([P @ b for b, g in members])
    vars_ = np.array([np.exp(Q @ g) for b, g in members])
    aleatoric = vars_.mean(0)
    epistemic = mus.var(0)
    return mus.mean(0), aleatoric, epistemic, vars_


xq = np.array([0.5, 2.5, 4.5])
print("Part 1: regression, training inputs uniform on [0, 3], query points", xq)
print("true noise variance at the queries:", " ".join("%.4f" % v for v in true_sd(xq) ** 2))
for n in [50, 200, 800, 3200]:
    x = rng.uniform(0, 3, n)
    y = true_mean(x) + true_sd(x) * rng.normal(0, 1, n)
    mean, ale, epi, vars_ = decompose(ensemble(x, y), xq)
    print("N = %4d  aleatoric %s   epistemic %s   member noise variances at 4.5: %.2f to %.2f"
          % (n, " ".join("%.4f" % v for v in ale), " ".join("%.5f" % v for v in epi),
             vars_[:, 2].min(), vars_[:, 2].max()))

members = ensemble(x, y)
mean, ale, epi, vars_ = decompose(members, xq)
print("new ensemble on the N = 3200 data: mean prediction %s, true mean %s"
      % (" ".join("%+.3f" % v for v in mean), " ".join("%+.3f" % v for v in true_mean(xq))))
P, Q = features(xq), var_features(xq)
mus = np.array([P @ b for b, g in members])
sds = np.sqrt(np.array([np.exp(Q @ g) for b, g in members]))
draws = mus[:, None, :] + sds[:, None, :] * rng.normal(0, 1, (len(members), 4000, len(xq)))
print("law of total variance: aleatoric + epistemic %s, variance of mixture draws %s"
      % (" ".join("%.4f" % v for v in ale + epi), " ".join("%.4f" % v for v in draws.reshape(-1, len(xq)).var(0))))


def H(p):
    p = np.clip(p, 1e-12, 1.0)
    return -np.sum(p * np.log2(p), axis=-1)


def decompose_probs(probs):
    # probs: members x classes; returns total, aleatoric, epistemic in bits
    total = H(probs.mean(0))
    aleatoric = H(probs).mean()
    return total, aleatoric, total - aleatoric


print()
print("Part 2: entropy decomposition in bits")
for name, probs in [("agree at 0.5", np.array([[0.5, 0.5], [0.5, 0.5]])),
                    ("disagree 0.9 / 0.1", np.array([[0.9, 0.1], [0.1, 0.9]]))]:
    print("%-20s total %.3f  aleatoric %.3f  epistemic %.3f" % ((name,) + decompose_probs(probs)))


def fit_logistic(X, y, steps=300, lam=1e-2):
    w = np.zeros(X.shape[1])
    for _ in range(steps):  # Newton steps
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) / len(y) + lam * w
        Hs = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(X.shape[1])
        w -= np.linalg.solve(Hs, g)
        if np.abs(g).max() < 1e-10:
            break
    return w


n = 200
x1 = rng.normal(0, 1.5, n)
x2 = rng.normal(0, 0.2, n)  # training data barely vary along x2
y = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-2 * x1))).astype(float)  # label depends on x1 only
X = np.c_[np.ones(n), x1, x2]
W = []
for m in range(30):
    idx = rng.integers(0, n, n)
    W.append(fit_logistic(X[idx], y[idx]))
W = np.array(W)
print("bootstrap logistic ensemble, 30 members; weight on x2: mean %+.2f, sd %.2f" % (W[:, 2].mean(), W[:, 2].std()))
for q in [(0.0, 0.0), (2.0, 0.0), (0.0, 6.0)]:
    pq = 1 / (1 + np.exp(-(W @ np.r_[1.0, q])))
    probs = np.c_[pq, 1 - pq]
    print("query x = (%.1f, %.1f): mean p %.3f  total %.3f  aleatoric %.3f  epistemic %.3f"
          % ((q[0], q[1], pq.mean()) + decompose_probs(probs)))
