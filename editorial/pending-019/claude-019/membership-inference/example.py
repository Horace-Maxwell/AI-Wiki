# Membership inference as a privacy audit, on synthetic data: a global loss
# threshold versus a per-example likelihood-ratio test built from shadow models,
# scored by AUC and by TPR at low FPR, with more data and with DP-SGD.
import math
import numpy as np

D, M = 50, 64  # features; shadow models (each model is also the target once)


def make_pool(n_pool, seed):
    r = np.random.default_rng(seed)
    w = np.zeros(D)
    w[:10] = r.normal(0, 1, 10)
    w *= 3 / np.linalg.norm(w)
    X = r.normal(0, 1, (n_pool, D))
    y = (r.uniform(0, 1, n_pool) < 1 / (1 + np.exp(-X @ w))).astype(float)
    atypical = (X @ w > 0) != (y == 1)  # label disagrees with the true rule
    return X, y, atypical


def newton(X, y, r, lam=1e-3, steps=30):  # ordinary training, light L2 penalty
    w = np.zeros(D)
    for _ in range(steps):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        H = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(D)
        w -= np.linalg.solve(H, X.T @ (p - y) / len(y) + lam * w)
    return w


def dp_sgd(sigma, q=0.1, steps=300, lr=1.0, clip=1.0):
    def train(X, y, r):
        n, w = len(y), np.zeros(D)
        for _ in range(steps):
            lot = np.flatnonzero(r.uniform(0, 1, n) < q)
            p = 1 / (1 + np.exp(-X[lot] @ w))
            g = (p - y[lot])[:, None] * X[lot]
            g = g / np.maximum(1.0, np.linalg.norm(g, axis=1) / clip)[:, None]
            w -= lr * (g.sum(axis=0) + r.normal(0, sigma * clip, D)) / (q * n)
        return w
    return train


def tpr_at(scores, member, fpr):
    neg = np.sort(scores[~member])[::-1]
    return np.mean(scores[member] > neg[int(fpr * len(neg))])


def auc(scores, member):
    ranks = np.argsort(np.argsort(scores)) + 1
    npos, nneg = member.sum(), (~member).sum()
    return (ranks[member].sum() - npos * (npos + 1) / 2) / (npos * nneg)


def audit(n, train, seed):
    X, y, atypical = make_pool(2 * n, seed)
    r = np.random.default_rng(seed + 1)
    inside = np.zeros((M + 1, 2 * n), bool)
    s = np.zeros((M + 1, 2 * n))  # logit of the confidence in the true label
    gap = []
    for m in range(M + 1):
        idx = r.permutation(2 * n)[:n]
        inside[m, idx] = True
        w = train(X[idx], y[idx], r)
        s[m] = np.where(y == 1, X @ w, -(X @ w))
        right = s[m] > 0
        gap.append([right[inside[m]].mean(), right[~inside[m]].mean()])
    loss_sc, lira_sc, member, yeom = [], [], [], []
    for t in range(M + 1):
        S, I = np.delete(s, t, axis=0), np.delete(inside, t, axis=0)
        mu_in = (S * I).sum(0) / I.sum(0)
        mu_out = (S * ~I).sum(0) / (~I).sum(0)
        v_in = ((S - mu_in) ** 2 * I).sum(0) / I.sum(0)
        v_out = ((S - mu_out) ** 2 * ~I).sum(0) / (~I).sum(0)
        o = s[t]
        lira_sc.append(-0.5 * np.log(v_in / v_out)
                       - (o - mu_in) ** 2 / (2 * v_in) + (o - mu_out) ** 2 / (2 * v_out))
        loss = np.log1p(np.exp(-o))  # cross-entropy loss of the target model
        loss_sc.append(-loss)
        guess = loss < loss[inside[t]].mean()  # Yeom et al.: below average training loss
        yeom.append(guess[inside[t]].mean() - guess[~inside[t]].mean())
        member.append(inside[t])
    member = np.concatenate(member)
    out = {"train": np.mean(gap, axis=0)[0], "test": np.mean(gap, axis=0)[1],
           "yeom_adv": np.mean(yeom)}
    for name, sc in [("loss", np.concatenate(loss_sc)), ("lira", np.concatenate(lira_sc))]:
        out[name] = (auc(sc, member), tpr_at(sc, member, 0.001), tpr_at(sc, member, 0.01))
    lira = np.concatenate(lira_sc)
    thr = np.sort(lira[~member])[::-1][int(0.01 * (~member).sum())]
    hits = member & (lira > thr)
    out["atyp_hits"] = np.tile(atypical, M + 1)[hits].mean()
    out["atyp_base"] = atypical.mean()
    return out


def log_moment(q, sigma, lam):
    z = np.linspace(-30 * sigma, 30 * sigma + 1, 120001)
    dz = z[1] - z[0]
    l0 = -z ** 2 / (2 * sigma ** 2)
    l1 = -(z - 1) ** 2 / (2 * sigma ** 2)
    lmix = np.logaddexp(math.log1p(-q) + l0, math.log(q) + l1)
    const = -0.5 * math.log(2 * math.pi * sigma ** 2)

    def log_integral(f):
        m = f.max()
        return m + math.log(np.sum(np.exp(f - m)) * dz)

    return max(log_integral(const + l0 + lam * (l0 - lmix)),
               log_integral(const + lmix + lam * (lmix - l0)))


def moments_epsilon(q, sigma, steps, delta=1e-5):
    return min((steps * log_moment(q, sigma, lam) + math.log(1 / delta)) / lam
               for lam in range(1, 33))


def show(label, res):
    print("  %-14s %5.3f %5.3f | %5.3f %6.2f%% %5.2f%% | %5.3f %6.2f%% %5.2f%%"
          % (label, res["train"], res["test"], res["loss"][0], 100 * res["loss"][1],
             100 * res["loss"][2], res["lira"][0], 100 * res["lira"][1], 100 * res["lira"][2]))


header = ("  %-14s train  test  | LOSS: AUC  TPR@0.1%% TPR@1%% | LiRA: AUC TPR@0.1%% TPR@1%%"
          % "setting")
print("Synthetic logistic regression, %d features; %d shadow models per setting." % (D, M))
print("Each model trains on a random half of a pool of 2n records; scores pooled over")
print("%d target models. Chance level: TPR equals FPR, AUC 0.5." % (M + 1))
print("\n1. Ordinary training, more training data")
print(header)
results = {}
for n in [100, 400, 1600]:
    results[n] = audit(n, newton, seed=n)
    show("n = %d" % n, results[n])
print("\n  Yeom-style rule (member if loss < average training loss): advantage TPR - FPR")
for n in [100, 400, 1600]:
    res = results[n]
    print("  n = %4d: advantage %.3f; train-test accuracy gap %.3f"
          % (n, res["yeom_adv"], res["train"] - res["test"]))
res = results[100]
print("\n  n = 100: share of atypical records (label disagrees with the true rule)")
print("  among LiRA hits at 1%% FPR: %.2f, versus %.2f in the pool"
      % (res["atyp_hits"], res["atyp_base"]))

print("\n2. DP-SGD at n = 100 (lot q = 0.1, 300 steps, clip C = 1, delta = 1e-5)")
print(header)
for sigma in [0.0, 0.5, 1.0, 2.0]:
    res = audit(100, dp_sgd(sigma), seed=100)
    eps = "inf" if sigma == 0 else "%.1f" % moments_epsilon(0.1, sigma, 300)
    show("sigma %.1f" % sigma, res)
    # in and out training sets differ by swapping one record: two add/remove steps
    lb = math.log(max(res["lira"][2], 1e-9) / 0.01) / 2
    print("  %-14s accountant epsilon <= %s; LiRA at 1%% FPR implies epsilon >= %.2f"
          % ("", eps, max(lb, 0.0)))
