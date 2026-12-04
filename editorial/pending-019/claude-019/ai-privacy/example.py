# Inferring a sensitive attribute from many weak signals, then checking
# information flows against context norms. Everything here is synthetic.
import numpy as np

rng = np.random.default_rng(11)
N_USERS = 6000
N_ITEMS = 1000


def fit_logistic(X, y, lam=1e-2, steps=400, lr=1.0):
    X1 = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(X1.shape[1])
    for _ in range(steps):
        p = 1.0 / (1.0 + np.exp(-X1 @ w))
        grad = X1.T @ (p - y) / len(y) + lam * np.r_[0.0, w[1:]]
        w -= lr * grad
    return w


def auc(s, y):
    _, inv, counts = np.unique(s, return_inverse=True, return_counts=True)
    upper = np.cumsum(counts)
    r = (upper - (counts - 1) / 2.0)[inv]
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


sensitive = (rng.random(N_USERS) < 0.3).astype(float)
base = rng.uniform(-4.0, -1.5, N_ITEMS)
shift = rng.normal(0.0, 0.3, N_ITEMS)
logit = base[None, :] + shift[None, :] * sensitive[:, None]
likes = (rng.random((N_USERS, N_ITEMS)) < 1.0 / (1.0 + np.exp(-logit))).astype(float)

tr = np.arange(N_USERS) < N_USERS // 2
te = ~tr
print("synthetic users: %d (train %d, test %d), items: %d, sensitive share %.3f"
      % (N_USERS, tr.sum(), te.sum(), N_ITEMS, sensitive.mean()))
print("mean likes per user: %.1f" % likes.sum(axis=1).mean())

single = [auc(likes[te, j], sensitive[te]) for j in range(N_ITEMS)]
best = int(np.argmax(np.abs(np.array(single) - 0.5)))
print("strongest single item: AUC %.3f (shift %.2f); median single-item |AUC-0.5| %.3f"
      % (single[best], shift[best], float(np.median(np.abs(np.array(single) - 0.5)))))
print()
print("%8s %8s" % ("items k", "test AUC"))
for k in [10, 30, 100, 300, 1000]:
    X = likes[:, :k]
    w = fit_logistic(X[tr], sensitive[tr])
    s = np.hstack([np.ones((te.sum(), 1)), X[te]]) @ w
    print("%8d %8.3f" % (k, auc(s, sensitive[te])))

print()
print("contextual-integrity check (synthetic norms and flows)")
norms = {
    ("health", "patient", "clinic", "specialist", "for treatment"),
    ("likes", "user", "user", "friends", "shared by choice"),
    ("likes", "user", "platform", "advertiser", "aggregate statistics only"),
    ("purchase", "shopper", "shop", "courier", "to deliver the order"),
}
flows = [
    ("health", "patient", "clinic", "specialist", "for treatment"),
    ("health", "patient", "clinic", "insurer", "sold for marketing"),
    ("likes", "user", "user", "friends", "shared by choice"),
    ("likes", "user", "platform", "advertiser", "aggregate statistics only"),
    ("inferred health", "user", "platform", "advertiser", "inferred from likes"),
    ("purchase", "shopper", "shop", "courier", "to deliver the order"),
    ("purchase", "shopper", "shop", "data broker", "sold"),
]
print("%-16s %-8s %-9s %-12s %-27s %s" % ("info type", "subject", "sender", "recipient", "principle", "verdict"))
bad = 0
for f in flows:
    ok = f in norms
    bad += not ok
    print("%-16s %-8s %-9s %-12s %-27s %s" % (f + ("matches a norm" if ok else "VIOLATES",)))
print("%d of %d flows break the stated norms" % (bad, len(flows)))
