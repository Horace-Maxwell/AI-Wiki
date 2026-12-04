import numpy as np

# Synthetic federated logistic regression: 50 clients, 40 examples each.
rng = np.random.default_rng(0)
D, CLIENTS, PER = 5, 50, 40
LAM, ETA = 0.01, 0.1
w_true = 2.5 * rng.normal(size=D)


def make(n):
    X = rng.normal(size=(n, D))
    y = (rng.random(n) < 1 / (1 + np.exp(-X @ w_true))).astype(float)
    return np.hstack([X, np.ones((n, 1))]), y


Xtr, ytr = make(CLIENTS * PER)
Xte, yte = make(4000)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def loss(w, X, y):
    p = np.clip(sigmoid(X @ w), 1e-12, 1 - 1e-12)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + 0.5 * LAM * w @ w


def acc(w):
    return np.mean((Xte @ w > 0) == (yte == 1))


w_star = np.zeros(D + 1)
for _ in range(30):
    p = sigmoid(Xtr @ w_star)
    g = Xtr.T @ (p - ytr) / len(ytr) + LAM * w_star
    H = (Xtr.T * (p * (1 - p))) @ Xtr / len(ytr) + LAM * np.eye(D + 1)
    w_star -= np.linalg.solve(H, g)
L_STAR = loss(w_star, Xtr, ytr)
GAP = 0.002
print("centralized optimum: training loss %.4f, test accuracy %.3f; target: loss within %.3f of it"
      % (L_STAR, acc(w_star), GAP))

iid = rng.permutation(len(ytr)).reshape(CLIENTS, PER)
shards = np.argsort(ytr + 1e-6 * rng.random(len(ytr)), kind="stable").reshape(2 * CLIENTS, PER // 2)
order = rng.permutation(2 * CLIENTS).reshape(CLIENTS, 2)
noniid = np.concatenate([shards[order[:, 0]], shards[order[:, 1]]], axis=1)
for name, part in [("IID", iid), ("non-IID", noniid)]:
    pos = ytr[part].mean(axis=1)
    print("%-8s clients: share of positive labels %.2f-%.2f, %d of %d clients hold one class only"
          % (name, pos.min(), pos.max(), np.sum((pos == 0) | (pos == 1)), CLIENTS))


def local(Xs, ys, W, steps):
    for _ in range(steps):
        p = sigmoid(np.einsum("cnd,cd->cn", Xs, W))
        W = W - ETA * (np.einsum("cnd,cn->cd", Xs, p - ys) / PER + LAM * W)
    return W


def fedavg(part, steps, m, rounds, seed):
    r = np.random.default_rng(seed)
    Xc, yc = Xtr[part], ytr[part]
    w = np.zeros(D + 1)
    hit, gaps = None, []
    for t in range(1, rounds + 1):
        chosen = r.choice(CLIENTS, m, replace=False)
        w = local(Xc[chosen], yc[chosen], np.tile(w, (m, 1)), steps).mean(axis=0)
        gaps.append(loss(w, Xtr, ytr) - L_STAR)
        if hit is None and gaps[-1] <= GAP:
            hit = t
    return w, hit, gaps


print()
print("Rounds to reach the target, all %d clients every round (- = not within 600 rounds)" % CLIENTS)
print("%-8s %8s %8s %8s %8s" % ("data", "K=1", "K=5", "K=20", "K=50"))
for name, part in [("IID", iid), ("non-IID", noniid)]:
    cells = []
    for k in [1, 5, 20, 50]:
        _, hit, _ = fedavg(part, k, CLIENTS, 600, 1)
        cells.append("-" if hit is None else str(hit))
    print("%-8s %8s %8s %8s %8s" % tuple([name] + cells))

print()
print("Client drift: where FedAvg settles (full participation, 4000 local steps in total)")
print("%-8s %4s %12s %12s %10s %14s" % ("data", "K", "dist to w*", "loss gap", "test acc", "client spread"))
for name, part in [("IID", iid), ("non-IID", noniid)]:
    for k in [1, 5, 20, 50]:
        w, _, _ = fedavg(part, k, CLIENTS, 4000 // k, 1)
        W = local(Xtr[part], ytr[part], np.tile(w, (CLIENTS, 1)), k)
        spread = np.mean(np.linalg.norm(W - w, axis=1))
        print("%-8s %4d %12.4f %12.5f %10.3f %14.3f"
              % (name, k, np.linalg.norm(w - w_star), loss(w, Xtr, ytr) - L_STAR, acc(w), spread))

print()
print("Partial participation, K=5, 400 rounds: first round at target, uploads by then, loss gap over the last 100 rounds")
print("%-8s %8s %8s %8s %12s %12s" % ("data", "clients", "rounds", "uploads", "gap mean", "gap sd"))
for name, part in [("IID", iid), ("non-IID", noniid)]:
    for m in [5, 10, 50]:
        _, hit, gaps = fedavg(part, 5, m, 400, 2)
        print("%-8s %8d %8s %8s %12.5f %12.5f"
              % (name, m, hit, "-" if hit is None else hit * m, np.mean(gaps[-100:]), np.std(gaps[-100:])))

print()
print("Size per client: raw data %d numbers, sent once; one model update %d numbers, sent every round it joins"
      % (PER * (D + 1), D + 1))

print()
print("Leakage: one gradient of a logistic model with a bias, computed on a single example")
w_now = np.zeros(D + 1)
x, y = Xtr[7], ytr[7]
g = (sigmoid(x @ w_now) - y) * x
x_rec = g[:D] / g[D]
print("  true label %d; bias gradient %+.3f, which reveals label %d" % (y, g[D], 1 if g[D] < 0 else 0))
print("  true features    ", np.round(x[:D], 3))
print("  recovered        ", np.round(x_rec, 3))
print("  largest error: %.1e" % np.max(np.abs(x_rec - x[:D])))
for batch in [2, 8, 32]:
    idx = rng.choice(len(ytr), batch, replace=False)
    e = sigmoid(Xtr[idx] @ w_now) - ytr[idx]
    gb = (e[:, None] * Xtr[idx]).mean(axis=0)
    guess = gb[:D] / gb[D]
    near = np.min(np.linalg.norm(Xtr[idx][:, :D] - guess, axis=1))
    print("  same trick on a gradient averaged over %2d examples: nearest true example %.2f away" % (batch, near))
