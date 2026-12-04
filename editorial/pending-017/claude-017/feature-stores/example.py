# Point-in-time joins, label leakage and feature freshness in a toy feature store (synthetic data only).
import numpy as np

rng = np.random.default_rng(2017)
C, T, H = 3000, 240, 14  # customers, days of history, label horizon in days

base = rng.normal(5.0, 1.0, C)
churns = rng.uniform(0, 1, C) < 0.5
churn_day = np.where(churns, rng.integers(30, T, C), 10**6)
days = np.arange(T)
E = base[:, None] + rng.normal(0, 0.6, (C, T))  # daily engagement score, one row per customer
lead = churn_day[:, None] - days[None, :]
E -= np.where((lead > 0) & (lead <= 21), 3.0 * (21 - lead) / 21, 0.0)  # decline before churn
E[lead <= 0] = 0.0  # after churn the account is closed and the score is written as 0

rows = []  # entity dataframe: (customer, prediction day, label)
for c in range(C):
    for t in rng.integers(28, T - H, 4):
        if t < churn_day[c]:  # only predict for customers who are still active
            rows.append((c, t, float(t < churn_day[c] <= t + H)))
rows = np.array(rows)
cust, tday, y = rows[:, 0].astype(int), rows[:, 1].astype(int), rows[:, 2]
print("entity rows: %d, positive rate %.3f" % (len(y), y.mean()))


def features_as_of(c, t):
    # point-in-time lookup: the latest value at or before day t, and its 7-day change
    return np.c_[E[c, t], E[c, t] - E[c, t - 7]]


def features_latest(c):
    # what an online store holds: only the latest value per entity
    return features_as_of(c, np.full(len(c), T - 1))


def fit_logistic(X, y, steps=60, lam=1e-4):
    X = np.c_[np.ones(len(X)), X]
    w = np.zeros(X.shape[1])
    for _ in range(steps):  # Newton steps
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) / len(y) + lam * w
        Hs = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(X.shape[1])
        w -= np.linalg.solve(Hs, g)
    return w


def predict(w, X):
    return 1 / (1 + np.exp(-(w[0] + X @ w[1:])))


def auc(score, y):
    order = np.argsort(score, kind="stable")
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    pos = y == 1
    return (ranks[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * (~pos).sum())


def report(name, p, y):
    print("  %-38s AUC %.3f" % (name, auc(p, y)))


train, test = tday < 150, tday >= 150  # split by time, not at random
X_pit = features_as_of(cust, tday)
X_naive = features_latest(cust)
w_naive = fit_logistic(X_naive[train], y[train])
w_pit = fit_logistic(X_pit[train], y[train])
zero = (X_naive[:, 0] == 0)
print("rows whose naive feature is the post-churn 0: %d (%.1f%% of positives, %.1f%% of negatives)"
      % (zero.sum(), 100 * zero[y == 1].mean(), 100 * zero[y == 0].mean()))
print()
print("Naive join (latest value), trained on days < 150:")
report("offline test, naive features", predict(w_naive, X_naive[test]), y[test])
report("live, point-in-time features", predict(w_naive, X_pit[test]), y[test])
print("Point-in-time join, trained on days < 150:")
report("offline test, point-in-time features", predict(w_pit, X_pit[test]), y[test])
report("live, point-in-time features", predict(w_pit, X_pit[test]), y[test])

print()
print("Freshness: online store refreshed every k days, point-in-time model")
for k in [1, 3, 7, 14, 28]:
    served_day = (tday // k) * k  # value from the last materialization at or before t
    X_served = features_as_of(cust, served_day)
    p = predict(w_pit, X_served[test])
    print("  k = %2d  mean staleness %4.1f days  AUC %.3f" % (k, (tday - served_day)[test].mean(), auc(p, y[test])))

print()
print("TTL: a lookup older than the TTL returns nothing (k = 14 refresh)")
served_day = (tday // 14) * 14
for ttl in [7, 14]:
    missing = (tday - served_day)[test] > ttl
    print("  TTL %2d days: %.1f%% of test lookups return no value" % (ttl, 100 * missing.mean()))
