import numpy as np

N_TR, N_VA, N_TE = 2000, 1000, 4000


def make_data(rng, n_noise, target):
    n = N_TR + N_VA + N_TE
    X = rng.normal(size=(n, 4 + n_noise))
    x1, x2, x3, x4 = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
    if target == "irregular":
        f = (np.sign(np.sin(4 * x1)) + np.where(np.abs(x2) < 0.6, 1.0, -1.0)
             + np.where(x3 > 0.8, 1.5, 0.0) - np.where(x3 < -0.3, 1.0, 0.0) + 0.5 * x4)
    else:
        f = 0.9 * x1 + 0.9 * x2 - 0.9 * x3 + 0.5 * x4
    p = 1 / (1 + np.exp(-2.0 * f))
    y = (rng.random(n) < p).astype(float)
    bayes = ((p > 0.5) == y)[N_TR + N_VA:].mean()
    return X, y, bayes


def split(X, y):
    a, b = N_TR, N_TR + N_VA
    mu, sd = X[:a].mean(0), X[:a].std(0)
    Z = (X - mu) / sd
    return (Z[:a], y[:a]), (Z[a:b], y[a:b]), (Z[b:], y[b:])


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def logloss(p, y):
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def logistic(tr, va, te):
    (X, y) = tr
    A = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(A.shape[1])
    for _ in range(1500):
        w -= 0.5 * (A.T @ (sigmoid(A @ w) - y) / len(y) + 1e-3 * np.r_[0, w[1:]])
    return sigmoid(np.column_stack([np.ones(len(te[0])), te[0]]) @ w)


def mlp(tr, va, te, hidden=64, epochs=400, seed=0):
    rng = np.random.default_rng(seed)
    (X, y), (Xv, yv) = tr, va
    d = X.shape[1]
    P = [rng.normal(0, np.sqrt(2 / d), (d, hidden)), np.zeros(hidden),
         rng.normal(0, np.sqrt(1 / hidden), hidden), np.zeros(1)]
    m = [np.zeros_like(q) for q in P]
    v = [np.zeros_like(q) for q in P]

    def forward(Z, P):
        h = np.maximum(Z @ P[0] + P[1], 0)
        return h, sigmoid(h @ P[2] + P[3][0])

    best, best_P = np.inf, None
    for t in range(1, epochs + 1):
        h, p = forward(X, P)
        g = (p - y) / len(y)
        gh = np.outer(g, P[2]) * (h > 0)
        grads = [X.T @ gh + 1e-4 * P[0], gh.sum(0), h.T @ g + 1e-4 * P[2], np.array([g.sum()])]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]
            v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            P[i] = P[i] - 0.01 * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
        lv = logloss(forward(Xv, P)[1], yv)
        if lv < best:
            best, best_P = lv, [q.copy() for q in P]
    return forward(te[0], best_P)[1]


def boosted_stumps(tr, va, te, rounds=600, lr=0.2, n_bins=32, lam=1.0):
    (X, y), (Xv, yv) = tr, va
    n, d = X.shape
    edges = np.quantile(X, np.linspace(0, 1, n_bins + 1)[1:-1], axis=0)
    B = np.stack([np.searchsorted(edges[:, j], X[:, j]) for j in range(d)], 1)
    flat = (B + n_bins * np.arange(d)).ravel()
    F, Fv, Ft = np.zeros(n), np.zeros(len(yv)), np.zeros(len(te[0]))
    stumps, best, best_k = [], np.inf, 0
    for k in range(rounds):
        p = sigmoid(F)
        g, h = p - y, p * (1 - p)
        G = np.bincount(flat, np.repeat(g, d), n_bins * d).reshape(d, n_bins).cumsum(1)
        H = np.bincount(flat, np.repeat(h, d), n_bins * d).reshape(d, n_bins).cumsum(1)
        GL, HL = G[:, :-1], H[:, :-1]
        GR, HR = G[:, -1:] - GL, H[:, -1:] - HL
        gain = GL ** 2 / (HL + lam) + GR ** 2 / (HR + lam)
        j, b = np.unravel_index(np.argmax(gain), gain.shape)
        left, right = -GL[j, b] / (HL[j, b] + lam), -GR[j, b] / (HR[j, b] + lam)
        thr = edges[b, j]
        stumps.append((j, thr, lr * left, lr * right))
        F += np.where(X[:, j] <= thr, lr * left, lr * right)
        Fv += np.where(Xv[:, j] <= thr, lr * left, lr * right)
        lv = logloss(sigmoid(Fv), yv)
        if lv < best:
            best, best_k = lv, k + 1
    for j, thr, a, c in stumps[:best_k]:
        Ft += np.where(te[0][:, j] <= thr, a, c)
    return sigmoid(Ft), best_k


def run(label, n_noise, target, rotate=False, seed=19):
    rng = np.random.default_rng(seed)
    X, y, bayes = make_data(rng, n_noise, target)
    tr, va, te = split(X, y)
    if rotate:
        Q, R = np.linalg.qr(rng.normal(size=(X.shape[1], X.shape[1])))
        Q = Q * np.sign(np.diag(R))
        tr, va, te = [(Z @ Q, t) for Z, t in (tr, va, te)]
    acc = lambda p: np.mean((p > 0.5) == te[1])
    pb, k = boosted_stumps(tr, va, te)
    print(f"{label:30s} {acc(logistic(tr, va, te)):6.3f} {acc(mlp(tr, va, te)):6.3f} "
          f"{acc(pb):6.3f} {bayes:6.3f} {k:5d}")


print("Synthetic tabular data: 2000 train / 1000 validation / 4000 test rows")
print(f"{'setting':30s} {'logreg':>6s} {'mlp':>6s} {'stumps':>6s} {'bayes':>6s} {'rounds':>5s}")
run("irregular, 0 noise cols", 0, "irregular")
run("irregular, 16 noise cols", 16, "irregular")
run("irregular, 64 noise cols", 64, "irregular")
run("irregular, 16 noise, rotated", 16, "irregular", rotate=True)
run("linear, 16 noise cols", 16, "linear")
