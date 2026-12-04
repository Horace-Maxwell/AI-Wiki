# Shortcut learning and a segmentation score on synthetic "scans".
# Everything here is simulated with numpy; no real patient data or images.
import numpy as np

rng = np.random.default_rng(2019)
SIDE = 8                      # each toy scan is 8 x 8 pixels
LESION = (slice(3, 5), slice(3, 5))
MARKER = {"A": (0, 0), "B": (0, 7), "C": (7, 0)}   # corner token per hospital


def make_scans(n, prevalence, hospital):
    """Noise everywhere, a faint 2x2 lesion if diseased, a bright token in one corner."""
    y = (rng.random(n) < prevalence).astype(float)
    x = rng.normal(0.0, 1.0, size=(n, SIDE, SIDE))
    x[:, LESION[0], LESION[1]] += 0.6 * y[:, None, None]
    r, c = MARKER[hospital]
    x[:, r, c] += 3.0
    return x.reshape(n, -1), y


def fit_logistic(x, y, steps=400, lr=0.5, l2=1e-3):
    xb = np.hstack([np.ones((len(x), 1)), x])
    w = np.zeros(xb.shape[1])
    for _ in range(steps):
        p = 1.0 / (1.0 + np.exp(-xb @ w))
        grad = xb.T @ (p - y) / len(y) + l2 * np.r_[0.0, w[1:]]
        w -= lr * grad
    return w


def score(w, x):
    return np.hstack([np.ones((len(x), 1)), x]) @ w


def auroc(s, y):
    """Probability that a random positive outranks a random negative (ties count half)."""
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s))
    sorted_s = s[order]
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and sorted_s[j + 1] == sorted_s[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    n_pos = y.sum()
    n_neg = len(y) - n_pos
    return (ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def pooled(*parts):
    return np.vstack([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


# 1. Training hospitals with very different disease prevalence (as in a pooled multi-site set)
train_a = make_scans(2000, 0.40, "A")
train_b = make_scans(2000, 0.05, "B")
test_a = make_scans(1000, 0.40, "A")
test_b = make_scans(1000, 0.05, "B")
external_c = make_scans(2000, 0.10, "C")

w_conf = fit_logistic(*pooled(train_a, train_b))
xi, yi = pooled(test_a, test_b)
print("Model trained on pooled hospitals A (prevalence 0.40) and B (0.05)")
print(f"  internal AUROC, pooled A+B test : {auroc(score(w_conf, xi), yi):.3f}")
print(f"  internal AUROC, A only          : {auroc(score(w_conf, test_a[0]), test_a[1]):.3f}")
print(f"  internal AUROC, B only          : {auroc(score(w_conf, test_b[0]), test_b[1]):.3f}")
print(f"  external AUROC, hospital C      : {auroc(score(w_conf, external_c[0]), external_c[1]):.3f}")

# 2. A 'model' that only knows which hospital a scan came from
hospital_only = np.r_[np.full(1000, 0.40), np.full(1000, 0.05)]
print(f"  hospital-only score, pooled test: {auroc(hospital_only, yi):.3f}")

idx = np.arange(SIDE * SIDE).reshape(SIDE, SIDE)
lesion_w = w_conf[1:][idx[LESION].ravel()].mean()
token_w = (w_conf[1 + idx[MARKER['A']]], w_conf[1 + idx[MARKER['B']]])
print(f"  mean lesion-pixel weight {lesion_w:.3f}; token weights A {token_w[0]:.3f}, B {token_w[1]:.3f}")

# 3. Same pipeline, but both training hospitals have the same prevalence
bal_a = make_scans(2000, 0.20, "A")
bal_b = make_scans(2000, 0.20, "B")
w_bal = fit_logistic(*pooled(bal_a, bal_b))
print("Model trained on A and B with equal prevalence (0.20 each)")
print(f"  internal AUROC, pooled A+B test : {auroc(score(w_bal, xi), yi):.3f}")
print(f"  external AUROC, hospital C      : {auroc(score(w_bal, external_c[0]), external_c[1]):.3f}")
lesion_w = w_bal[1:][idx[LESION].ravel()].mean()
token_w = (w_bal[1 + idx[MARKER['A']]], w_bal[1 + idx[MARKER['B']]])
print(f"  mean lesion-pixel weight {lesion_w:.3f}; token weights A {token_w[0]:.3f}, B {token_w[1]:.3f}")

# 4. Segmentation: Dice and IoU when the predicted outline is one pixel too wide
def disk(size, radius):
    yy, xx = np.indices((size, size))
    c = (size - 1) / 2.0
    return (yy - c) ** 2 + (xx - c) ** 2 <= radius ** 2


def dice(pred, true):
    return 2.0 * np.logical_and(pred, true).sum() / (pred.sum() + true.sum())


def iou(pred, true):
    return np.logical_and(pred, true).sum() / np.logical_or(pred, true).sum()


print("Segmentation of a round lesion, prediction one pixel too wide all round")
for radius in (10, 3):
    truth = disk(32, radius)
    pred = disk(32, radius + 1)
    d, j = dice(pred, truth), iou(pred, truth)
    print(f"  radius {radius:2d}: true pixels {truth.sum():3d}, predicted {pred.sum():3d}, "
          f"Dice {d:.3f}, IoU {j:.3f}, IoU from Dice {d / (2 - d):.3f}")
