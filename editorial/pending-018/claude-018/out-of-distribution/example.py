# Out-of-distribution evaluation on synthetic data (numpy and standard library only).
# Part 1: one classifier under covariate shift and under label shift.
# Part 2: a family of linear models, ID vs OOD accuracy on the probit scale.
# Part 3: maximum-softmax-probability OOD detection, scored by AUROC and FPR at 95% TPR.
from statistics import NormalDist
import numpy as np

rng = np.random.default_rng(2107)
probit = NormalDist().inv_cdf
cdf = NormalDist().cdf


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def fit_logistic(X, y, steps=3000, lr=0.5):
    Xb = np.hstack([X, np.ones((len(X), 1))])
    w = np.zeros(Xb.shape[1])
    for _ in range(steps):
        w -= lr * Xb.T @ (sigmoid(Xb @ w) - y) / len(y)
    return w


def predict(w, X):
    return (np.hstack([X, np.ones((len(X), 1))]) @ w > 0).astype(int)


# ---- Part 1a: covariate shift. p(y|x) stays fixed, p(x) moves. ----
def p_true(X):
    return sigmoid(3.0 * (X[:, 0] + 0.5 * X[:, 1] ** 2 - 0.5))


def sample_world(n, centre):
    X = rng.normal(size=(n, 2)) + np.array(centre)
    y = (rng.random(n) < p_true(X)).astype(int)
    return X, y


Xtr, ytr = sample_world(4000, (0.0, 0.0))
w = fit_logistic(Xtr, ytr)
Xid, yid = sample_world(20000, (0.0, 0.0))
Xcs, ycs = sample_world(20000, (0.0, 2.0))
acc_id = np.mean(predict(w, Xid) == yid)
acc_cs = np.mean(predict(w, Xcs) == ycs)
Xt2, yt2 = sample_world(4000, (0.0, 2.0))
w_target = fit_logistic(Xt2, yt2)
acc_t2t = np.mean(predict(w_target, Xcs) == ycs)
bayes_id = np.mean(np.maximum(p_true(Xid), 1 - p_true(Xid)))
bayes_cs = np.mean(np.maximum(p_true(Xcs), 1 - p_true(Xcs)))
print("Part 1a: covariate shift (train centre (0,0), shifted test centre (0,2))")
print(f"  trained on source, tested on source:  {acc_id:.3f}  (Bayes {bayes_id:.3f})")
print(f"  trained on source, tested on shifted: {acc_cs:.3f}  (Bayes {bayes_cs:.3f})")
print(f"  trained on shifted, tested on shifted: {acc_t2t:.3f}")
print(f"  naive gap {acc_id - acc_cs:.3f} = difficulty difference {acc_id - acc_t2t:.3f}"
      f" + shift itself {acc_t2t - acc_cs:.3f}")

# ---- Part 1b: label shift. p(x|y) stays fixed, p(y) moves. ----
mu = np.array([1.0, 0.5])


def sample_labels(n, prior1):
    y = (rng.random(n) < prior1).astype(int)
    spread = np.where(y[:, None] == 1, 1.6, 1.0)
    X = rng.normal(size=(n, 2)) * spread + np.where(y[:, None] == 1, mu, -mu)
    return X, y


Xtr, ytr = sample_labels(4000, 0.5)
w = fit_logistic(Xtr, ytr)
print("Part 1b: label shift (positive share 0.5 in training, 0.1 at test)")
for prior in (0.5, 0.1):
    X, y = sample_labels(40000, prior)
    pred = predict(w, X)
    r1 = np.mean(pred[y == 1] == 1)
    r0 = np.mean(pred[y == 0] == 0)
    prec = np.mean(y[pred == 1] == 1)
    print(f"  positive share {prior:.1f}: accuracy {np.mean(pred == y):.3f}, "
          f"recall(pos) {r1:.3f}, recall(neg) {r0:.3f}, precision {prec:.3f}, "
          f"predicted positive share {pred.mean():.3f}")
print(f"  check: 0.1*recall(pos) + 0.9*recall(neg) = {0.1 * r1 + 0.9 * r0:.3f}")

# ---- Part 2: accuracy on the line (Gaussian model with exact accuracies). ----
d = 400
mu = np.zeros(d)
mu[0] = 1.5
delta = rng.normal(size=d)
delta[0] = 0.0
delta /= np.linalg.norm(delta)
alpha, beta, gamma = 0.7, 0.5, 1.0


def ridge(n, lam):
    y = rng.choice([-1.0, 1.0], size=n)
    X = y[:, None] * mu + rng.normal(size=(n, d))
    return np.linalg.solve(X.T @ X + lam * np.eye(d), X.T @ y)


def acc(theta, mean, cov):
    return cdf(theta @ mean / np.sqrt(theta @ cov @ theta))


def fit_line(a, b):
    slope, icpt = np.polyfit(a, b, 1)
    r2 = 1 - np.sum((b - (slope * a + icpt)) ** 2) / np.sum((b - b.mean()) ** 2)
    return slope, icpt, r2


eye = np.eye(d)
models = [(n, lam) for n in (10, 20, 40, 80, 160, 320, 640, 1280, 2560)
          for lam in (1.0, 30.0, 300.0)]
ids, oods = [], []
for n, lam in models:
    th = ridge(n, lam)
    ids.append(acc(th, mu, eye))
    oods.append(acc(th, alpha * mu + beta * delta, gamma ** 2 * eye))
ids, oods = np.array(ids), np.array(oods)
pa = np.array([probit(v) for v in ids])
pb = np.array([probit(v) for v in oods])
s, c, r2 = fit_line(pa, pb)
print(f"Part 2: {len(models)} ridge models, isotropic classes, mean shift")
print(f"  ID accuracy {ids.min():.3f}-{ids.max():.3f}, OOD accuracy {oods.min():.3f}-{oods.max():.3f}")
print(f"  probit fit: OOD = {s:.3f} * ID + {c:.3f}, R^2 = {r2:.4f}")
_, _, r2raw = fit_line(ids, oods)
print(f"  same fit on the raw accuracy scale: R^2 = {r2raw:.4f}")
th = ridge(1280, 30.0)
th_pre = th + 0.15 * np.linalg.norm(th) * delta
a_id, a_ood = acc(th_pre, mu, eye), acc(th_pre, alpha * mu + beta * delta, eye)
pred_ood = cdf(s * probit(a_id) + c)
print(f"  'pretrained' model with knowledge of the shift: ID {a_id:.3f}, OOD {a_ood:.3f}, "
      f"line predicts {pred_ood:.3f}, above line by {a_ood - pred_ood:.3f}")

d2 = 100
mu2 = np.full(d2, 0.12)
scales = np.linspace(0.3, 3.0, d2)
cov_id = np.diag(scales ** 2)
cov_ood = cov_id + np.eye(d2)


def ridge2(n, lam):
    y = rng.choice([-1.0, 1.0], size=n)
    X = y[:, None] * mu2 + rng.normal(size=(n, d2)) * scales
    return np.linalg.solve(X.T @ X + lam * np.eye(d2), X.T @ y)


ids2, oods2 = [], []
for n, lam in models:
    th = ridge2(n, lam)
    ids2.append(acc(th, mu2, cov_id))
    oods2.append(acc(th, mu2, cov_ood))
ids2, oods2 = np.array(ids2), np.array(oods2)
pa2 = np.array([probit(v) for v in ids2])
pb2 = np.array([probit(v) for v in oods2])
s2, c2, r22 = fit_line(pa2, pb2)
print("Part 2b: unequal feature variances, white noise added at test")
print(f"  ID accuracy {ids2.min():.3f}-{ids2.max():.3f}, OOD accuracy {oods2.min():.3f}-{oods2.max():.3f}")
print(f"  probit fit: OOD = {s2:.3f} * ID + {c2:.3f}, R^2 = {r22:.4f}")
best = (0.0, 0, 0)
for i in range(len(models)):
    for j in range(len(models)):
        if abs(ids2[i] - ids2[j]) < 0.005 and oods2[i] - oods2[j] > best[0]:
            best = (oods2[i] - oods2[j], i, j)
_, i, j = best
print(f"  models (n={models[i][0]}, lambda={models[i][1]:g}) and (n={models[j][0]}, "
      f"lambda={models[j][1]:g}): ID {ids2[i]:.3f} vs {ids2[j]:.3f}, "
      f"OOD {oods2[i]:.3f} vs {oods2[j]:.3f}")

# ---- Part 3: maximum softmax probability as an OOD score. ----
angles = np.deg2rad([0.0, 120.0, 240.0])
centres = 2.5 * np.stack([np.cos(angles), np.sin(angles)], axis=1)


def sample_classes(n):
    y = rng.integers(0, 3, size=n)
    return centres[y] + rng.normal(size=(n, 2)), y


def softmax(Z):
    Z = Z - Z.max(axis=1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(axis=1, keepdims=True)


X, y = sample_classes(3000)
Xb = np.hstack([X, np.ones((len(X), 1))])
W = np.zeros((3, 3))
Y = np.eye(3)[y]
for _ in range(3000):
    W -= 0.5 * Xb.T @ (softmax(Xb @ W) - Y) / len(y)


def msp(X):
    return softmax(np.hstack([X, np.ones((len(X), 1))]) @ W).max(axis=1)


def auroc(pos, neg):
    s = np.concatenate([pos, neg])
    ranks = np.empty(len(s))
    ranks[np.argsort(s, kind="mergesort")] = np.arange(1, len(s) + 1)
    return (ranks[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def fpr_at_95_tpr(pos, neg):
    thr = np.quantile(pos, 0.05)
    return np.mean(neg >= thr)


Xte, yte = sample_classes(3000)
p_te = softmax(np.hstack([Xte, np.ones((len(Xte), 1))]) @ W)
print("Part 3: MSP detector (in-distribution = positive class)")
print(f"  classifier accuracy {np.mean(p_te.argmax(axis=1) == yte):.3f}, "
      f"mean MSP in-distribution {p_te.max(axis=1).mean():.3f}")
s_in = p_te.max(axis=1)
ood_sets = {
    "centre blob": rng.normal(size=(2000, 2)) * 0.7,
    "between classes 0 and 1, r=4": 4.0 * np.array([np.cos(np.pi / 3), np.sin(np.pi / 3)])
    + rng.normal(size=(2000, 2)) * 0.7,
    "beyond class 0, r=7": np.array([7.0, 0.0]) + rng.normal(size=(2000, 2)) * 0.7,
}
for name, Xo in ood_sets.items():
    s_out = msp(Xo)
    print(f"  {name:30s} mean MSP {s_out.mean():.3f}  AUROC {auroc(s_in, s_out):.3f}  "
          f"FPR@95%TPR {fpr_at_95_tpr(s_in, s_out):.3f}")
