# Data leakage on synthetic data: five ways an evaluation sees information
# that would not exist at prediction time. Everything here is simulated.
import numpy as np

rng = np.random.default_rng(2012)


def centroid_fit(X, y):
    mu, sd = X.mean(0), X.std(0) + 1e-12  # scaling fitted on training rows only
    Z = (X - mu) / sd
    return mu, sd, Z[y == 0].mean(0), Z[y == 1].mean(0)


def centroid_acc(model, X, y):
    mu, sd, c0, c1 = model
    Z = (X - mu) / sd
    pred = ((Z - c1) ** 2).sum(1) < ((Z - c0) ** 2).sum(1)
    return np.mean(pred == y)


def top_k(X, y, k):
    Xc, yc = X - X.mean(0), y - y.mean()
    r = Xc.T @ yc / (np.sqrt((Xc ** 2).sum(0) * (yc ** 2).sum()) + 1e-12)
    return np.argsort(-np.abs(r))[:k]


def nn1_acc(Xtr, ytr, Xte, yte):
    d = (Xte ** 2).sum(1)[:, None] - 2 * Xte @ Xtr.T + (Xtr ** 2).sum(1)[None, :]
    return np.mean(ytr[np.argmin(d, 1)] == yte)


# 1. Pure noise: labels are coin flips, 5000 noise features, keep the best 25.
n, p, k, reps = 200, 5000, 25, 20
hold = {"select on all rows, then split": [], "split, then select on training rows": []}
cv = {"select once on all rows, then 5-fold CV": [], "select inside each training fold": []}
for _ in range(reps):
    X = rng.normal(size=(n, p))
    y = rng.integers(0, 2, n)
    idx = rng.permutation(n)
    tr, te = idx[:150], idx[150:]
    cols = top_k(X, y, k)
    hold["select on all rows, then split"].append(
        centroid_acc(centroid_fit(X[tr][:, cols], y[tr]), X[te][:, cols], y[te]))
    cols = top_k(X[tr], y[tr], k)
    hold["split, then select on training rows"].append(
        centroid_acc(centroid_fit(X[tr][:, cols], y[tr]), X[te][:, cols], y[te]))
    folds = np.array_split(rng.permutation(n), 5)
    leaky_cols = top_k(X, y, k)
    a, b = [], []
    for f in folds:
        trf = np.setdiff1d(np.arange(n), f)
        a.append(centroid_acc(centroid_fit(X[trf][:, leaky_cols], y[trf]), X[f][:, leaky_cols], y[f]))
        c = top_k(X[trf], y[trf], k)
        b.append(centroid_acc(centroid_fit(X[trf][:, c], y[trf]), X[f][:, c], y[f]))
    cv["select once on all rows, then 5-fold CV"].append(np.mean(a))
    cv["select inside each training fold"].append(np.mean(b))
print("1. pure-noise labels, %d rows, %d features, keep top %d, %d repeats" % (n, p, k, reps))
for name, v in list(hold.items()) + list(cv.items()):
    print("   %-44s accuracy %.3f (min %.3f, max %.3f)" % (name, np.mean(v), np.min(v), np.max(v)))

# 2. Target leak: a 'treated' flag that is recorded after the diagnosis.
def logistic_fit(X, y, steps=25):
    X = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(X.shape[1])
    for _ in range(steps):
        q = 1 / (1 + np.exp(-X @ w))
        H = X.T @ ((q * (1 - q))[:, None] * X) / len(y) + 1e-3 * np.eye(len(w))
        w -= np.linalg.solve(H, X.T @ (q - y) / len(y) + 1e-3 * w)
    return w


def logistic_acc(w, X, y):
    return np.mean(((w[0] + X @ w[1:]) > 0) == y)


n = 4000
x = rng.normal(size=(n, 3))
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(x @ np.array([1.0, -0.8, 0.5]))))).astype(float)
treated = np.where(rng.uniform(size=n) < 0.9, y, 1 - y)  # mostly equal to the outcome
tr, te = np.arange(3000), np.arange(3000, n)
with_leak = np.column_stack([x, treated])
w_leak, w_clean = logistic_fit(with_leak[tr], y[tr]), logistic_fit(x[tr], y[tr])
at_prediction = np.column_stack([x[te], np.zeros(len(te))])  # nobody is treated yet
print()
print("2. target leak: 'treated' flag equals the outcome for 90% of rows")
print("   %-44s accuracy %.3f" % ("with leak, offline test set", logistic_acc(w_leak, with_leak[te], y[te])))
print("   %-44s accuracy %.3f" % ("with leak, at prediction time (flag = 0)", logistic_acc(w_leak, at_prediction, y[te])))
print("   %-44s accuracy %.3f" % ("without leak (same offline and live)", logistic_acc(w_clean, x[te], y[te])))
print("   %-44s share    %.3f" % ("test rows with outcome 1", y[te].mean()))

# 3. Duplicates and near-duplicates across a random split.
base = rng.normal(size=(1000, 10))
yb = (base[:, 0] + base[:, 1] + rng.normal(scale=1.5, size=1000) > 0).astype(int)
copies = rng.integers(0, 1000, 600)
Xd = np.vstack([base, base[copies] + rng.normal(scale=0.01, size=(600, 10))])
yd = np.concatenate([yb, yb[copies]])
origin = np.concatenate([np.arange(1000), copies])
perm = rng.permutation(len(yd))
tr, te = perm[:1280], perm[1280:]
shared = np.isin(origin[te], origin[tr])
print()
print("3. 600 near-duplicate copies added to 1000 rows (noisy labels), 1-nearest neighbour")
print("   random row split: test rows with a copy in training %d of %d" % (shared.sum(), len(te)))
print("   %-44s accuracy %.3f" % ("random row split", nn1_acc(Xd[tr], yd[tr], Xd[te], yd[te])))
print("   %-44s accuracy %.3f" % ("  test rows with a copy in training", nn1_acc(Xd[tr], yd[tr], Xd[te][shared], yd[te][shared])))
print("   %-44s accuracy %.3f" % ("  test rows without a copy in training", nn1_acc(Xd[tr], yd[tr], Xd[te][~shared], yd[te][~shared])))
groups = rng.permutation(1000)
test_origin = np.isin(origin, groups[:200])
print("   %-44s accuracy %.3f" % ("split by original row (copies kept together)",
                                      nn1_acc(Xd[~test_origin], yd[~test_origin], Xd[test_origin], yd[test_origin])))

# 4. Group leakage: five records per patient, each patient has a personal signature.
patients, per = 300, 5
signature = rng.normal(size=(patients, 8))
risk = signature[:, 0] * 0.5 + rng.normal(size=patients)
label_p = (risk > 0).astype(int)
pid = np.repeat(np.arange(patients), per)
Xg = signature[pid] + rng.normal(scale=0.3, size=(patients * per, 8))
yg = label_p[pid]
perm = rng.permutation(len(yg))
tr, te = perm[:1200], perm[1200:]
test_patients = rng.permutation(patients)[:60]
gte = np.isin(pid, test_patients)
print()
print("4. group leakage: %d patients x %d records, label fixed per patient" % (patients, per))
print("   %-44s accuracy %.3f" % ("random record split", nn1_acc(Xg[tr], yg[tr], Xg[te], yg[te])))
print("   %-44s accuracy %.3f" % ("split by patient", nn1_acc(Xg[~gte], yg[~gte], Xg[gte], yg[gte])))

# 5. Temporal leakage: a drifting series, nearest-neighbour regression on time and x.
T = 1000
t = np.arange(T)
level = np.cumsum(rng.normal(scale=0.2, size=T))
xt = rng.normal(size=T)
yt = level + 0.5 * xt + rng.normal(scale=0.3, size=T)
F = np.column_stack([t / 50.0, xt])


def knn_mae(tr, te, kk=5):
    d = ((F[te][:, None, :] - F[tr][None, :, :]) ** 2).sum(2)
    nb = np.argsort(d, 1)[:, :kk]
    return np.mean(np.abs(yt[tr][nb].mean(1) - yt[te]))


perm = rng.permutation(T)
past, future = t[:800], t[800:]
print()
print("5. temporal leakage: random-walk level, predict the last 200 of 1000 steps")
print("   %-44s MAE      %.3f" % ("random split (neighbours from the future)", knn_mae(perm[:800], perm[800:])))
print("   %-44s MAE      %.3f" % ("train on past, test on future", knn_mae(past, future)))
print("   %-44s MAE      %.3f" % ("baseline: repeat the last training value", np.mean(np.abs(yt[799] - yt[future]))))
