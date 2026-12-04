# Learning analytics on synthetic data: next-answer prediction and an early-warning list.
# All students, skills, parameters and groups are simulated; no real learner data.
import numpy as np

rng = np.random.default_rng(2019)


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    return np.log(p / (1 - p))


def auc(y, s):
    y = np.asarray(y, bool)
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s))
    sorted_s = np.asarray(s)[order]
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and sorted_s[j + 1] == sorted_s[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    n1, n0 = y.sum(), (~y).sum()
    return (ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def fit_logistic(X, y, ridge=1e-3, iters=25):
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = sigmoid(X @ w)
        grad = X.T @ (p - y) + ridge * w
        hess = (X * (p * (1 - p))[:, None]).T @ X + ridge * np.eye(len(w))
        w -= np.linalg.solve(hess, grad)
    return w


# Part 1: simulated answer logs. Five skills, BKT-style learning, plus a
# student ability that shifts guess and slip (so BKT's model is slightly wrong).
K, N, TRIALS = 5, 1200, 40
L0 = np.array([0.10, 0.20, 0.30, 0.15, 0.25])
TR = np.array([0.08, 0.12, 0.20, 0.25, 0.15])
ability = rng.normal(0, 1, N)
guess = sigmoid(logit(0.20) + 0.8 * ability)
slip = sigmoid(logit(0.10) - 0.8 * ability)
skill = rng.integers(0, K, (N, TRIALS))
known = rng.random((N, K)) < L0
correct = np.zeros((N, TRIALS), bool)
for t in range(TRIALS):
    k = skill[:, t]
    kn = known[np.arange(N), k]
    correct[:, t] = rng.random(N) < np.where(kn, 1 - slip, guess)
    learn = (~kn) & (rng.random(N) < TR[k])
    known[np.arange(N), k] |= learn

train = np.arange(N) < N // 2
test = ~train


def features():
    rows = []
    for s in range(N):
        succ, fail = np.zeros(K), np.zeros(K)
        tot_c = tot_n = 0
        for t in range(TRIALS):
            k, c = skill[s, t], correct[s, t]
            rows.append((s, t, k, c, succ[k], fail[k], (tot_c + 1) / (tot_n + 2)))
            succ[k] += c
            fail[k] += 1 - c
            tot_c += c
            tot_n += 1
    return np.array(rows, float)


R = features()
stu, trial, sk, y = R[:, 0].astype(int), R[:, 1], R[:, 2].astype(int), R[:, 3]
succ, fail, overall = R[:, 4], R[:, 5], R[:, 6]
is_tr = train[stu]

pred = {}
pred["running accuracy"] = (succ + 1) / (succ + fail + 2)

grid = np.array([0.05, 0.15, 0.3, 0.5])
gs = np.array([0.1, 0.2, 0.3])
bkt = np.zeros(len(y))
for k in range(K):
    best = None
    for l0 in grid:
        for tr in grid:
            for g in gs:
                for s_ in gs:
                    out = np.zeros((N, TRIALS))
                    p = np.full(N, l0)
                    for t in range(TRIALS):
                        on = skill[:, t] == k
                        out[on, t] = p[on] * (1 - s_) + (1 - p[on]) * g
                        c = correct[:, t]
                        post = np.where(c, p * (1 - s_) / (p * (1 - s_) + (1 - p) * g),
                                        p * s_ / (p * s_ + (1 - p) * (1 - g)))
                        p = np.where(on, post + (1 - post) * tr, p)
                    out = out.ravel()
                    m = (sk == k) & is_tr
                    ll = np.sum(y[m] * np.log(out[m]) + (1 - y[m]) * np.log(1 - out[m]))
                    if best is None or ll > best[0]:
                        best = (ll, out, (l0, tr, g, s_))
    bkt[sk == k] = best[1][sk == k]
    print(f"skill {k}: fitted BKT (L0, T, G, S) = {best[2]}")
pred["BKT per skill"] = bkt

for name, extra in [("logistic per skill", False), ("logistic + ability proxy", True)]:
    out = np.zeros(len(y))
    for k in range(K):
        cols = [np.ones(len(y)), succ, fail] + ([logit(overall)] if extra else [])
        X = np.column_stack(cols)
        m = (sk == k)
        w = fit_logistic(X[m & is_tr], y[m & is_tr])
        out[m] = sigmoid(X[m] @ w)
    pred[name] = out

te = ~is_tr & (trial > 0)
print()
print(f"test predictions: {te.sum()}, share correct {y[te].mean():.3f}")
print("model                      pooled AUC  mean per-skill AUC")
for name, p in pred.items():
    per = np.mean([auc(y[te & (sk == k)], p[te & (sk == k)]) for k in range(K)])
    print(f"{name:26s} {auc(y[te], p[te]):10.3f} {per:19.3f}")

# Part 2: an early-warning list with fixed capacity, and a subgroup gap.
M = 4000
group_b = rng.random(M) < 0.3
risk = rng.normal(0, 1, M)
fails = (risk + rng.normal(0, 0.8, M)) > 1.35
quiz = -0.8 * risk + rng.normal(0, 0.8, M)
logins = -0.6 * risk + rng.normal(0, 0.6, M)
logins = np.where(group_b, logins - 0.8 + rng.normal(0, 0.8, M), logins)
X = np.column_stack([np.ones(M), quiz, logins])
half = np.arange(M) < M // 2
w = fit_logistic(X[half], fails[half].astype(float))
score = sigmoid(X @ w)
ev = ~half
cap = int(0.10 * ev.sum())
flag = np.zeros(M, bool)
flag[np.flatnonzero(ev)[np.argsort(-score[ev], kind="mergesort")[:cap]]] = True
print()
print(f"early warning (synthetic): {ev.sum()} students, failure rate "
      f"{fails[ev].mean():.3f}, capacity {cap} flags (10%)")
n_fail = (fails & ev).sum()
print(f"failing students {n_fail}; best possible recall at this capacity "
      f"{cap / n_fail:.3f}")


def report(label, m):
    tp = (flag & fails & m).sum()
    fp = (flag & ~fails & m).sum()
    print(f"{label:9s} n={m.sum():5d} fail rate {fails[m].mean():.3f} "
          f"flagged {flag[m].mean():.3f} precision {tp / max(flag[m].sum(), 1):.3f} "
          f"recall {tp / (fails & m).sum():.3f} false-alarm rate {fp / (~fails & m).sum():.3f}")


report("all", ev)
report("group A", ev & ~group_b)
report("group B", ev & group_b)
