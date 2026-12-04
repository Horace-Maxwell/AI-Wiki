import numpy as np

rng = np.random.default_rng(2017)

# Part 1: synthetic county-year yields (all numbers invented)
R, C, YEARS = 4, 20, list(range(2010, 2022))
centers = np.array([[0.0, 0.0], [6.0, 0.0], [0.0, 6.0], [6.0, 6.0]])
rows = []
region_soil = rng.normal(0, 8, R)
national = rng.normal(0, 4, len(YEARS))
for g in range(R):
    xy = centers[g] + rng.normal(0, 1.0, (C, 2))
    soil = region_soil[g] + rng.normal(0, 3, C)
    for t, year in enumerate(YEARS):
        rain_rt, heat_rt = rng.normal(0, 1, 2)
        for c in range(C):
            rain = rain_rt + rng.normal(0, 0.3)
            heat = heat_rt + rng.normal(0, 0.3)
            y = 50 + soil[c] + 6 * rain - 5 * heat + national[t] + rng.normal(0, 2)
            ndvi = 0.55 + 0.004 * (y - 50) + rng.normal(0, 0.02)
            rows.append([g, year, xy[c, 0], xy[c, 1], rain, heat, ndvi, y])
D = np.array(rows)
region, year, X_all, y_all = D[:, 0], D[:, 1], D[:, 2:7], D[:, 7]
print(f"county-years: {len(y_all)}, mean yield {y_all.mean():.1f}, sd {y_all.std():.1f}")


def linear(Xtr, ytr, Xte):
    A = np.c_[np.ones(len(Xtr)), Xtr]
    w = np.linalg.lstsq(A, ytr, rcond=None)[0]
    return np.c_[np.ones(len(Xte)), Xte] @ w


def knn(Xtr, ytr, Xte, k=5):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    a, b = (Xtr - mu) / sd, (Xte - mu) / sd
    d = ((b[:, None, :] - a[None, :, :]) ** 2).sum(-1)
    idx = np.argsort(d, axis=1)[:, :k]
    return ytr[idx].mean(1)


models = {
    "weather only (linear)": (lambda a, b, c: linear(a, b, c), [2, 3]),
    "weather + NDVI (linear)": (lambda a, b, c: linear(a, b, c), [2, 3, 4]),
    "kNN on weather, NDVI, x, y": (lambda a, b, c: knn(a, b, c), [0, 1, 2, 3, 4]),
}
fold_random = rng.permutation(len(y_all)) % 5
splits = {"random 5-fold": fold_random, "leave-one-year-out": year,
          "leave-one-region-out": region}


def cv_rmse(fit, cols, folds):
    pred = np.empty_like(y_all)
    for f in np.unique(folds):
        te = folds == f
        pred[te] = fit(X_all[~te][:, cols], y_all[~te], X_all[te][:, cols])
    return np.sqrt(np.mean((pred - y_all) ** 2))


print("\nRMSE (bushels per acre, synthetic)")
print(f"{'model':28s}" + "".join(f"{s:>22s}" for s in splits))
for name, (fit, cols) in models.items():
    print(f"{name:28s}" + "".join(f"{cv_rmse(fit, cols, f):22.2f}" for f in splits.values()))
null = np.sqrt(np.mean([(y_all[region == g] - y_all[region != g].mean()) ** 2
                        for g in range(R)]))
print(f"{'predict training mean':28s}{'':44s}{null:22.2f}")

# Part 2: lab-to-field shift for a leaf-disease classifier
# features: lesion colour, lesion texture, background tint, image brightness
K = 4
lesion_mu = np.array([[0.0, 0.0], [1.6, 0.6], [0.7, 1.7], [2.0, 2.0]])
lab_bg = np.array([-1.5, -0.5, 0.5, 1.5])


def leaves(n, field):
    lab = rng.integers(0, K, n)
    les = lesion_mu[lab] + rng.normal(0, 0.55, (n, 2))
    if field:
        light = rng.normal(0, 1, n)
        les = les + 0.6 * light[:, None] + rng.normal(0, 0.5, (n, 2))
        bg = rng.normal(0, 1.2, n)
    else:
        light = rng.normal(0, 0.15, n)
        bg = lab_bg[lab] + rng.normal(0, 0.15, n)
    return np.c_[les, bg, light], lab


def softmax_fit(X, lab, steps=800, lr=0.5, l2=1e-3):
    A = np.c_[np.ones(len(X)), X]
    W = np.zeros((A.shape[1], K))
    Y = np.eye(K)[lab]
    for _ in range(steps):
        Z = A @ W
        P = np.exp(Z - Z.max(1, keepdims=True))
        P /= P.sum(1, keepdims=True)
        W -= lr * (A.T @ (P - Y) / len(X) + l2 * W)
    return W


def accuracy(W, X, lab):
    return np.mean((np.c_[np.ones(len(X)), X] @ W).argmax(1) == lab)


Xtr, ltr = leaves(4000, field=False)
Xlab, llab = leaves(2000, field=False)
Xfield, lfield = leaves(2000, field=True)
print("\nleaf-disease classifier, 4 classes (chance 0.25)")
for name, cols in [("all features", [0, 1, 2, 3]), ("lesion only (background masked)", [0, 1])]:
    W = softmax_fit(Xtr[:, cols], ltr)
    print(f"{name:32s} lab test {accuracy(W, Xlab[:, cols], llab):.3f}"
          f"   field test {accuracy(W, Xfield[:, cols], lfield):.3f}")
Xf_tr, lf_tr = leaves(200, field=True)
for name, cols in [("lesion only, + 200 field images", [0, 1]),
                   ("lesion + brightness, + 200 field", [0, 1, 3])]:
    W = softmax_fit(np.r_[Xtr[:, cols], Xf_tr[:, cols]], np.r_[ltr, lf_tr])
    print(f"{name:32s} lab test {accuracy(W, Xlab[:, cols], llab):.3f}"
          f"   field test {accuracy(W, Xfield[:, cols], lfield):.3f}")

# Part 3: spot spraying arithmetic for a weed detector
weed_share, recall, fpr = 0.10, 0.95, 0.02
sprayed = weed_share * recall + (1 - weed_share) * fpr
print(f"\nspot spraying: weeds in {weed_share:.0%} of camera frames,"
      f" recall {recall:.2f}, false-positive rate {fpr:.2f}")
print(f"frames sprayed {sprayed:.3f} (vs 1.000 for blanket spraying),"
      f" weed frames missed {weed_share * (1 - recall):.3f}")
