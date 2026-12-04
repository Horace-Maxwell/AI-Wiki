import numpy as np

rng = np.random.default_rng(2019)
N = 72  # image is N x N pixels; every number below is synthetic


def smooth_field(scale):
    # Gaussian-smoothed white noise on a periodic grid, rescaled to sd 1
    f = np.fft.fftfreq(N)
    kernel = np.exp(-2 * (np.pi * scale) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    z = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N))) * kernel))
    return (z - z.mean()) / z.std()


# land cover: water, cropland, forest, built-up, as blobs
names = ["water", "cropland", "forest", "built-up"]
cover = np.argmax(np.stack([smooth_field(4) + b for b in (-0.6, 0.3, 0.2, -0.2)]), axis=0)
# band order: blue, green, red, NIR, SWIR (reflectance, invented values)
means = np.array([[0.06, 0.05, 0.03, 0.02, 0.01],
                  [0.05, 0.08, 0.06, 0.32, 0.20],
                  [0.03, 0.05, 0.03, 0.29, 0.13],
                  [0.10, 0.11, 0.12, 0.20, 0.22]])
site = np.stack([0.04 * smooth_field(8) for _ in range(5)], axis=-1)


def scene():
    return np.clip(means[cover] + site + rng.normal(0, 0.015, (N, N, 5)), 0.005, None)


img = scene()
print("class shares:", ", ".join(f"{n} {np.mean(cover == k):.2f}" for k, n in enumerate(names)))

red, nir = img[..., 2], img[..., 3]
ndvi = (nir - red) / (nir + red)
print("mean NDVI:", ", ".join(f"{n} {ndvi[cover == k].mean():.2f}" for k, n in enumerate(names)))
veg_true = (cover == 1) | (cover == 2)
print(f"NDVI > 0.4 as 'vegetation': accuracy {np.mean((ndvi > 0.4) == veg_true):.3f}")

yy, xx = np.mgrid[0:N, 0:N]
labels = cover.ravel()
spec = img.reshape(-1, 5)
coords = np.c_[yy.ravel(), xx.ravel()].astype(float)


def knn_predict(Xtr, ytr, Xte, k=5):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    a, b = (Xtr - mu) / sd, (Xte - mu) / sd
    d = (b ** 2).sum(1)[:, None] + (a ** 2).sum(1)[None, :] - 2 * b @ a.T
    idx = np.argpartition(d, k, axis=1)[:, :k]
    votes = np.zeros((len(Xte), 4))
    for j in range(k):
        votes[np.arange(len(Xte)), ytr[idx[:, j]]] += 1
    return votes.argmax(1)


def cv_accuracy(X, folds):
    pred = np.empty_like(labels)
    for f in range(5):
        te = folds == f
        pred[te] = knn_predict(X[~te], labels[~te], X[te])
    return np.mean(pred == labels)


random_folds = rng.permutation(N * N) % 5
B = 18
block_id = (yy // B * (N // B) + xx // B).ravel()
block_folds = rng.permutation(np.arange(block_id.max() + 1) % 5)[block_id]
print("\nper-pixel kNN (k=5), 5-fold cross-validated accuracy")
for name, X in [("spectral bands", spec), ("bands + pixel x, y", np.c_[spec, coords]),
                ("pixel x, y only", coords)]:
    print(f"{name:20s} random pixels {cv_accuracy(X, random_folds):.3f}"
          f"   {B}x{B} spatial blocks {cv_accuracy(X, block_folds):.3f}")

# clouds: train on the clear scene, apply to two cloudy dates
train = rng.random(N * N) < 0.5


def cloudy(alpha):
    clear = scene()
    return (1 - alpha[..., None]) * clear + alpha[..., None] * 0.45


def alpha_field():
    return np.clip(smooth_field(6) - 0.6, 0, 1)


alpha1, alpha2 = alpha_field(), alpha_field()
date1, date2 = cloudy(alpha1), cloudy(alpha2)
print(f"\ncloud-affected pixels (alpha > 0.05): date 1 {np.mean(alpha1 > 0.05):.2f},"
      f" date 2 {np.mean(alpha2 > 0.05):.2f}")
mask1 = date1[..., 0] > 0.12
pred1 = knn_predict(spec[train], labels[train], date1.reshape(-1, 5)).reshape(N, N)
ok = pred1 == cover
print(f"date 1, no mask: accuracy {ok.mean():.3f}; under cloud {ok[alpha1 > 0.05].mean():.3f}")
print(f"blue > 0.12 mask flags {mask1.mean():.2f} of pixels;"
      f" accuracy on unflagged {ok[~mask1].mean():.3f}")
print(f"cloud-affected pixels the mask misses: {np.mean(~mask1[alpha1 > 0.05]):.2f}")
mask2 = date2[..., 0] > 0.12
composite = np.where(mask1[..., None], date2, date1)
both = mask1 & mask2
predc = knn_predict(spec[train], labels[train], composite.reshape(-1, 5)).reshape(N, N)
print(f"two-date composite: still flagged {both.mean():.2f};"
      f" accuracy on usable pixels {(predc == cover)[~both].mean():.3f}")

# change detection: clear one forest block, compare two clear dates
after = cover.copy()
cut = (cover == 2) & (yy >= 36) & (xx < 36)
after[cut] = 4
bare = np.array([0.12, 0.14, 0.17, 0.24, 0.30])
img_a = scene()
img_b = means[np.minimum(after, 3)] + site + rng.normal(0, 0.015, (N, N, 5))
img_b[cut] = bare + site[cut] + rng.normal(0, 0.015, (cut.sum(), 5))
img_b = np.clip(img_b, 0.005, None)
map_a = knn_predict(spec[train], labels[train], img_a.reshape(-1, 5)).reshape(N, N)
map_b = knn_predict(spec[train], labels[train], img_b.reshape(-1, 5)).reshape(N, N)
flag_maps = map_a != map_b


def nd(im):
    return (im[..., 3] - im[..., 2]) / (im[..., 3] + im[..., 2])


flag_ndvi = (nd(img_a) > 0.4) & (nd(img_b) - nd(img_a) < -0.3)
print(f"\ntrue change: {cut.mean():.3f} of pixels (forest cleared)")
for name, flag in [("compare two class maps", flag_maps), ("NDVI drop > 0.3", flag_ndvi)]:
    print(f"{name:22s} flags {flag.mean():.3f}; precision {cut[flag].mean():.2f};"
          f" recall {flag[cut].mean():.2f}")
