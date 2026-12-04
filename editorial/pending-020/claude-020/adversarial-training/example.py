# Adversarial training on synthetic data: PGD training of a small MLP, the
# clean-versus-robust trade-off, and certified radii from randomized smoothing.
# Everything is synthetic and runs with numpy and the standard library only.
from math import lgamma, log
from statistics import NormalDist

import numpy as np

rng = np.random.default_rng(1706)
D, ETA, P_ROBUST = 100, 0.3, 0.9  # 100 weak features (shift 0.3) + 1 robust feature


def data(n):
    # Modelled on the toy distribution of Tsipras et al. (2019): one feature agrees
    # with the label 90% of the time; many weak features each carry a little signal.
    y = rng.choice([-1.0, 1.0], n)
    x1 = np.where(rng.uniform(size=n) < P_ROBUST, y, -y)
    weak = rng.normal(0, 1, (n, D)) + ETA * y[:, None]
    return np.column_stack([x1, weak]), y


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def forward(p, X):
    H = np.tanh(X @ p[0] + p[1])
    return H, H @ p[2] + p[3]


def input_grad(p, X, y):
    H, s = forward(p, X)
    return (np.outer(-y * sigmoid(-y * s), p[2]) * (1 - H ** 2)) @ p[0].T


def pgd(p, X, y, eps, steps, restarts, r):
    best, fooled = X.copy(), np.zeros(len(y), bool)
    for _ in range(restarts):
        Z = X + r.uniform(-eps, eps, X.shape)
        for _ in range(steps):
            Z = np.clip(Z + 2.5 * eps / steps * np.sign(input_grad(p, Z, y)), X - eps, X + eps)
        wrong = np.sign(forward(p, Z)[1]) != y
        best[wrong & ~fooled] = Z[wrong & ~fooled]
        fooled |= wrong
    return best


def train(X, y, eps=0.0, noise=0.0, steps=200, lr=0.15, seed=0):
    r = np.random.default_rng(seed)
    p = [r.normal(0, 1 / np.sqrt(X.shape[1]), (X.shape[1], 16)), np.zeros(16),
         r.normal(0, 0.25, 16), 0.0]
    v = [np.zeros_like(np.asarray(q, float)) for q in p]
    for _ in range(steps):
        Z = X
        if eps > 0:  # inner maximisation: a short PGD attack on the current model
            Z = pgd(p, X, y, eps, steps=3, restarts=1, r=r)
        if noise > 0:  # Gaussian data augmentation for the smoothing base model
            Z = X + noise * r.normal(0, 1, X.shape)
        H, s = forward(p, Z)  # outer minimisation: an ordinary gradient step on Z
        g = -y * sigmoid(-y * s) / len(y)
        dH = np.outer(g, p[2]) * (1 - H ** 2)
        grads = [Z.T @ dH, dH.sum(0), H.T @ g, g.sum()]
        for i in range(4):
            v[i] = 0.9 * v[i] + grads[i]
            p[i] = p[i] - lr * v[i]
    return p


def acc(p, X, y):
    return np.mean(np.sign(forward(p, X)[1]) == y)


Xtr, ytr = data(1000)
Xte, yte = data(1000)
test_eps = [0.0, 0.15, 0.3, 0.6]
print("1) clean and PGD-20x3 accuracy on fresh test data (rows: training eps)")
print("   train eps  " + "  ".join("test %.2f" % e for e in test_eps) + "   bound at 0.6")
models = {}
for e_train in [0.0, 0.3, 0.45, 0.6]:
    p = train(Xtr, ytr, eps=e_train, seed=7)
    models[e_train] = p
    r = np.random.default_rng(99)
    row = [acc(p, Xte, yte)] + [acc(p, pgd(p, Xte, yte, e, 20, 3, r), yte) for e in test_eps[1:]]
    bound = min(1.0, P_ROBUST / (1 - P_ROBUST) * (1 - row[0]))  # Tsipras et al., Thm 2.1
    print("   %.2f       " % e_train + "  ".join("   %.3f " % a for a in row) + "   <= %.3f" % bound)

p = models[0.3]
r = np.random.default_rng(5)
print("   eps=0.3 model at eps=0.3: FGSM %.3f, PGD-20x3 %.3f, PGD-40x3 %.3f"
      % (acc(p, Xte + 0.3 * np.sign(input_grad(p, Xte, yte)), yte),
         acc(p, pgd(p, Xte, yte, 0.3, 20, 3, r), yte), acc(p, pgd(p, Xte, yte, 0.3, 40, 3, r), yte)))
for e_train in [0.0, 0.6]:
    agree = np.mean(np.sign(forward(models[e_train], Xte)[1]) == Xte[:, 0])
    print("   train eps %.1f: prediction equals the robust feature on %.3f of test points"
          % (e_train, agree))


# ---------- 2. Randomized smoothing (Cohen, Rosenfeld and Kolter, 2019)
def clopper_pearson_lower(k, n, alpha):
    # one-sided (1 - alpha) lower bound for a binomial proportion, by bisection
    if k == 0:
        return 0.0
    j = np.arange(k, n + 1)
    log_choose = np.array([lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) for i in j])
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        tail = np.exp(log_choose + j * log(mid) + (n - j) * log(1 - mid)).sum()  # P(X >= k)
        lo, hi = (lo, mid) if tail > alpha else (mid, hi)
    return lo


def certify(predict, x, sigma, n0, n, alpha, r):
    votes0 = predict(x + sigma * r.normal(0, 1, (n0, len(x))))
    top = 1.0 if np.mean(votes0 > 0) >= 0.5 else -1.0
    k = int(np.sum(predict(x + sigma * r.normal(0, 1, (n, len(x)))) == top))
    p_low = clopper_pearson_lower(k, n, alpha)
    if p_low <= 0.5:
        return top, None
    return top, sigma * NormalDist().inv_cdf(p_low)


SIGMA = 1.0
N = NormalDist()
print()
print("2) randomized smoothing, sigma=%.1f, n0=100, n=10000, alpha=0.001" % SIGMA)
w = np.zeros(D + 1)
w[1:] = 1.0  # a linear base classifier: the sum of the weak features
print("   linear base: smoothing certifies (at most) the exact distance to the boundary")
r = np.random.default_rng(11)
for i in range(3):
    x = Xte[i]
    dist = abs(x @ w) / np.linalg.norm(w)
    exact = SIGMA * N.inv_cdf(N.cdf(dist / SIGMA))  # radius if p_A were known exactly
    top, radius = certify(lambda Z: np.sign(Z @ w), x, SIGMA, 100, 10000, 0.001, r)
    print("   point %d: distance %.3f | radius with exact p_A %.3f | certified radius %s"
          % (i, dist, exact, "abstain" if radius is None else "%.3f" % radius))
base = train(Xtr, ytr, noise=SIGMA, seed=7)
print("   MLP base trained with Gaussian noise: clean acc %.3f" % acc(base, Xte, yte))
for i in range(3, 8):
    top, radius = certify(lambda Z: np.sign(forward(base, Z)[1]), Xte[i], SIGMA, 100, 10000, 0.001, r)
    shown = "abstain" if radius is None else "l2 radius %.3f = l_inf %.4f" % (radius, radius / np.sqrt(D + 1))
    print("   point %d: label %+d, smoothed prediction %+d, %s" % (i, yte[i], top, shown))
print("   largest radius any point can get with n=10000: %.3f"
      % (SIGMA * N.inv_cdf(0.001 ** (1 / 10000))))
