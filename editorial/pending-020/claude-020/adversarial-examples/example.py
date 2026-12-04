# Adversarial examples on synthetic data: FGSM and PGD in an l-infinity ball,
# the linearity argument, transfer between models, and a gradient-masking trap.
# Everything is synthetic and runs with numpy only.
import numpy as np

rng = np.random.default_rng(1312)


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


# ---------- 1. A linear model: logistic regression on weak, spread-out evidence
def weak_features(n, d, eta):
    y = rng.choice([-1.0, 1.0], n)
    return rng.normal(0, 1, (n, d)) + eta * y[:, None], y


def fit_logistic(X, y, steps=300, lr=0.5, lam=1e-3):
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(steps):
        g = -y * sigmoid(-y * (X @ w + b))  # d loss / d score
        w -= lr * (X.T @ g / len(y) + lam * w)
        b -= lr * g.mean()
    return w, b


d = 100
Xtr, ytr = weak_features(4000, d, 3 / np.sqrt(d))
Xte, yte = weak_features(4000, d, 3 / np.sqrt(d))
w, b = fit_logistic(Xtr, ytr)
margin = yte * (Xte @ w + b)
print("1) logistic regression, d=%d, each feature shifted by 0.30 toward its class" % d)
print("   eps   FGSM acc   random-sign acc")
for eps in [0.0, 0.05, 0.1, 0.2, 0.3]:
    fgsm = margin - eps * np.abs(w).sum()  # exact worst case for a linear score
    signs = rng.choice([-1.0, 1.0], Xte.shape)
    rand = yte * ((Xte + eps * signs) @ w + b)
    print("   %.2f   %.3f      %.3f" % (eps, np.mean(fgsm > 0), np.mean(rand > 0)))
print("   ||w||_1 = %.2f, ||w||_2 = %.2f, median margin = %.2f"
      % (np.abs(w).sum(), np.linalg.norm(w), np.median(margin)))
X2, y2 = weak_features(4000, d, 3 / np.sqrt(d))
w2, b2 = fit_logistic(X2, y2)  # a second model trained on fresh data
adv1 = Xte - 0.2 * np.sign(w) * yte[:, None]  # FGSM examples built on model 1
print("   second model: cosine(w, w2) = %.3f; its accuracy on model 1's eps=0.2 FGSM = %.3f"
      % (w @ w2 / np.linalg.norm(w) / np.linalg.norm(w2), np.mean(yte * (adv1 @ w2 + b2) > 0)))

# ---------- 2. The linearity argument: the needed l-infinity budget shrinks with d
print()
print("2) best linear classifier w = (1,...,1), signal 3/sqrt(d) per feature")
print("   d       clean acc  median eps_inf to flip  median l2 distance  acc at eps=0.1")
for dim in [10, 100, 1000, 10000]:
    X, y = weak_features(2000, dim, 3 / np.sqrt(dim))
    s = y * X.sum(1)  # margin of w = ones
    eps_inf = np.abs(s) / dim  # |w.x| / ||w||_1
    l2 = np.abs(s) / np.sqrt(dim)  # |w.x| / ||w||_2
    print("   %-6d  %.3f      %.4f                  %.2f                %.3f"
          % (dim, np.mean(s > 0), np.median(eps_inf[s > 0]), np.median(l2[s > 0]),
             np.mean(s - 0.1 * dim > 0)))


# ---------- 3. A small nonlinear model: one-hidden-layer MLP
def mixture(n, d, centers):
    y = rng.choice([-1.0, 1.0], n)
    sign = np.where(rng.uniform(size=n) < 0.5, 1.0, -1.0)
    mu = np.where((y > 0)[:, None], centers[0][None, :], centers[1][None, :])
    return rng.normal(0, 1, (n, d)) + sign[:, None] * mu, y


def init_mlp(d, h, seed):
    r = np.random.default_rng(seed)
    return [r.normal(0, 1 / np.sqrt(d), (d, h)), np.zeros(h), r.normal(0, 1 / np.sqrt(h), h), 0.0]


def forward(p, X):
    H = np.tanh(X @ p[0] + p[1])
    return H, H @ p[2] + p[3]


def train_mlp(X, y, seed, steps=600, lr=0.1):
    p = init_mlp(X.shape[1], 32, seed)
    v = [np.zeros_like(np.asarray(q, float)) for q in p]
    for _ in range(steps):
        H, s = forward(p, X)
        g = -y * sigmoid(-y * s) / len(y)
        dH = np.outer(g, p[2]) * (1 - H ** 2)
        grads = [X.T @ dH, dH.sum(0), H.T @ g, g.sum()]
        for i in range(4):
            v[i] = 0.9 * v[i] + grads[i]
            p[i] = p[i] - lr * v[i]
    return p


def input_grad(p, X, y):
    H, s = forward(p, X)
    g = -y * sigmoid(-y * s)
    return (np.outer(g, p[2]) * (1 - H ** 2)) @ p[0].T


def accuracy(p, X, y):
    return np.mean(np.sign(forward(p, X)[1]) == y)


def fgsm(p, X, y, eps, grad=input_grad):
    return X + eps * np.sign(grad(p, X, y))


def pgd(p, X, y, eps, steps=20, restarts=3, grad=input_grad, seed=0, predict=None):
    r = np.random.default_rng(seed)
    best = X.copy()
    fooled = np.zeros(len(y), bool)
    for _ in range(restarts):
        Z = X + r.uniform(-eps, eps, X.shape)
        for _ in range(steps):
            Z = np.clip(Z + 2.5 * eps / steps * np.sign(grad(p, Z, y)), X - eps, X + eps)
        score = forward(p, Z)[1] if predict is None else predict(Z)  # judge success end to end
        wrong = np.sign(score) != y
        best[wrong & ~fooled] = Z[wrong & ~fooled]
        fooled |= wrong
    return best


D = 50
centers = rng.normal(0, 1, (2, D))
centers *= 3.0 / np.linalg.norm(centers, axis=1, keepdims=True)
XA, yA = mixture(2000, D, centers)
XB, yB = mixture(2000, D, centers)
Xt, yt = mixture(1000, D, centers)
A = train_mlp(XA, yA, seed=1)
B = train_mlp(XB, yB, seed=2)  # disjoint data, different initialisation
print()
print("3) MLP (50 inputs, 32 tanh units), two-cluster-per-class data")
print("   eps   clean   random-sign  FGSM    PGD-20x3")
for eps in [0.05, 0.1, 0.2, 0.3]:
    noise = Xt + eps * rng.choice([-1.0, 1.0], Xt.shape)
    print("   %.2f  %.3f   %.3f        %.3f   %.3f"
          % (eps, accuracy(A, Xt, yt), accuracy(A, noise, yt),
             accuracy(A, fgsm(A, Xt, yt, eps), yt), accuracy(A, pgd(A, Xt, yt, eps), yt)))

eps = 0.2
print("   sanity checks at eps=0.2: PGD steps 10/20/40 -> %.3f / %.3f / %.3f; eps=1.0 -> %.3f"
      % tuple([accuracy(A, pgd(A, Xt, yt, eps, steps=k), yt) for k in (10, 20, 40)]
              + [accuracy(A, pgd(A, Xt, yt, 1.0), yt)]))

# ---------- 4. Transfer: examples crafted on model A, tested on model B
print()
print("4) transfer from A to B (B never seen by the attacker); B clean acc %.3f" % accuracy(B, Xt, yt))
print("   eps   B white-box PGD   B on A's PGD examples   B on random signs")
for eps in [0.1, 0.2, 0.3]:
    advA = pgd(A, Xt, yt, eps)
    noise = Xt + eps * rng.choice([-1.0, 1.0], Xt.shape)
    print("   %.2f  %.3f             %.3f                   %.3f"
          % (eps, accuracy(B, pgd(B, Xt, yt, eps), yt), accuracy(B, advA, yt),
             accuracy(B, noise, yt)))

# ---------- 5. A gradient-masking trap: rounding the input before the model
q = 0.5


def rounded(X):
    return q * np.round(X / q)


def masked_grad(p, X, y):  # what naive autodiff returns: d round / dx = 0
    return np.zeros_like(X)


def bpda_grad(p, X, y):  # backward pass treats rounding as the identity
    return input_grad(p, rounded(X), y)


def defended(X):  # the full pipeline the attacker must fool
    return forward(A, rounded(X))[1]


def acc_def(X, y):
    return np.mean(np.sign(defended(X)) == y)


eps = 0.2
naive = pgd(A, Xt, yt, eps, grad=masked_grad, predict=defended)
bpda = pgd(A, Xt, yt, eps, grad=lambda p, Z, y: bpda_grad(p, Z, y), predict=defended)
transfer = pgd(B, Xt, yt, eps)
print()
print("5) 'defence' = round inputs to multiples of %.1f before model A, eps=%.1f" % (q, eps))
print("   clean %.3f | naive gradient PGD %.3f | transfer from B %.3f | BPDA PGD %.3f"
      % (acc_def(Xt, yt), acc_def(naive, yt), acc_def(transfer, yt), acc_def(bpda, yt)))
