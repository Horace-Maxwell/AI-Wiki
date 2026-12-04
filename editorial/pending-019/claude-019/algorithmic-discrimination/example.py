# Proxy discrimination in a synthetic hiring screen. All people, features and
# labels are invented; nothing here describes a real employer or dataset.
from math import comb

import numpy as np

rng = np.random.default_rng(7)
N = 20000
SELECT = 0.30


def fit_logistic(X, y, lam=1e-3, steps=600, lr=0.5):
    X1 = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(X1.shape[1])
    for _ in range(steps):
        p = 1.0 / (1.0 + np.exp(-X1 @ w))
        grad = X1.T @ (p - y) / len(y) + lam * np.r_[0.0, w[1:]]
        w -= lr * grad
    return w


def scores(w, X):
    return np.hstack([np.ones((len(X), 1)), X]) @ w


def auc(s, y):
    _, inv, counts = np.unique(s, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    r = (upper - (counts - 1) / 2.0)[inv]
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def make_world(n):
    a = (rng.random(n) < 0.4).astype(float)
    skill = rng.normal(0.0, 1.0, n)
    zone = (rng.random(n) < np.where(a == 1, 0.75, 0.20)).astype(float)
    clubs = (rng.random((n, 12)) < np.where(a[:, None] == 1, 0.40, 0.25)).astype(float)
    past = skill - 0.9 * a + rng.normal(0.0, 0.8, n) > 0.3
    return a, skill, zone, clubs, past.astype(float)


a, skill, zone, clubs, past = make_world(N)
tr = np.arange(N) < N // 2
te = ~tr

feature_sets = {
    "A: group, skill, zone, clubs": np.column_stack([a, skill, zone, clubs]),
    "B: drop group": np.column_stack([skill, zone, clubs]),
    "C: drop group and zone": np.column_stack([skill, clubs]),
    "D: skill only": skill[:, None],
}

print("synthetic hiring screen: %d test applicants, %.0f%% in group 1" % (te.sum(), 100 * a[te].mean()))
print("historical label = past hire, biased by -0.9 against group 1; true skill has the same distribution in both groups")
print()
print("%-30s %6s %6s %6s %7s %7s %7s" % ("model", "SR g0", "SR g1", "ratio", "4/5?", "AUCpast", "AUCskill"))
for name, X in feature_sets.items():
    w = fit_logistic(X[tr], past[tr])
    s = scores(w, X[te])
    cut = np.quantile(s, 1 - SELECT)
    sel = s >= cut
    g = a[te]
    sr0 = sel[g == 0].mean()
    sr1 = sel[g == 1].mean()
    ratio = min(sr0, sr1) / max(sr0, sr1)
    good = (skill[te] > np.quantile(skill[te], 1 - SELECT)).astype(float)
    flag = "below" if ratio < 0.8 else "ok"
    print("%-30s %6.3f %6.3f %6.3f %7s %7.3f %7.3f" % (name, sr0, sr1, ratio, flag, auc(s, past[te]), auc(s, good)))

print()
print("audit: how well can the group be predicted from each model's inputs? (balanced error rate, 0.5 = no signal)")
proxy_sets = {
    "zone + clubs": np.column_stack([zone, clubs]),
    "clubs only": clubs,
    "skill only": skill[:, None],
}
for name, X in proxy_sets.items():
    w = fit_logistic(X[tr], a[tr])
    s = scores(w, X[te])
    pred = s >= np.quantile(s, 1 - a[tr].mean())
    g = a[te]
    ber = 0.5 * ((pred[g == 1] == 0).mean() + (pred[g == 0] == 1).mean())
    print("  %-14s BER %.3f   AUC %.3f" % (name, ber, auc(s, g)))

print()
print("small numbers: 3 of 10 selected in group 1, 6 of 15 in group 0")
r_small = (3 / 10) / (6 / 15)
k, n1, n0, K = 3, 10, 15, 9
p = sum(comb(n1, i) * comb(n0, K - i) for i in range(0, k + 1)) / comb(n1 + n0, K)
print("  impact ratio %.3f (below 0.8), one-sided Fisher exact p = %.3f" % (r_small, p))
