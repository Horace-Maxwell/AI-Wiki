import numpy as np

rng = np.random.default_rng(2020)
D = 12  # synthetic "artifact" features per face crop


def faces(n, shift):
    return rng.normal(0.0, 1.0, (n, D)) + shift


real = np.zeros(D)
fam_a = np.zeros(D); fam_a[0:4] = 1.2   # generator family A leaves traces in features 0-3
fam_b = np.zeros(D); fam_b[4:8] = 1.2   # family B leaves traces in features 4-7
fam_c = np.zeros(D); fam_c[8:12] = 1.2  # family C leaves traces in features 8-11
for f in (fam_a, fam_b, fam_c):
    f[11] += 0.3  # one weak trace shared by every family


def train_logreg(x, y, steps=2000, lr=0.1):
    w, b = np.zeros(D), 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(x @ w + b)))
        w -= lr * (x.T @ (p - y) / len(y) + 1e-3 * w)
        b -= lr * np.mean(p - y)
    return w, b


def accuracy(w, b, xr, xf):
    return (np.mean(xr @ w + b < 0) + np.mean(xf @ w + b >= 0)) / 2


n = 2000
x_tr = np.vstack([faces(n, real), faces(n, fam_a)])
y_tr = np.r_[np.zeros(n), np.ones(n)]
w, b = train_logreg(x_tr, y_tr)

test_real = faces(n, real)
print("Detector trained on real vs family A")
print(f"  test on family A (same generator):  accuracy {accuracy(w, b, test_real, faces(n, fam_a)):.3f}")
print(f"  test on family B (unseen generator): accuracy {accuracy(w, b, test_real, faces(n, fam_b)):.3f}")
print(f"  test on family C (unseen generator): accuracy {accuracy(w, b, test_real, faces(n, fam_c)):.3f}")


def compress(x, keep):
    return keep * x + rng.normal(0.0, 0.5, x.shape)


print("Same detector after heavy compression (traces shrink to 40%, noise added)")
print(f"  family A: accuracy {accuracy(w, b, compress(test_real, 0.4), compress(faces(n, fam_a), 0.4)):.3f}")

x_ab = np.vstack([faces(n, real), faces(n // 2, fam_a), faces(n // 2, fam_b)])
w2, b2 = train_logreg(x_ab, y_tr)
print("Detector trained on real vs families A and B")
print(f"  test on family A: accuracy {accuracy(w2, b2, test_real, faces(n, fam_a)):.3f}")
print(f"  test on family C (still unseen): accuracy {accuracy(w2, b2, test_real, faces(n, fam_c)):.3f}")

val_real = faces(20000, real) @ w + b
thr = np.quantile(val_real, 0.99)  # threshold that flags 1% of real faces
tpr = np.mean(faces(20000, fam_a) @ w + b >= thr)
fpr = np.mean(faces(20000, real) @ w + b >= thr)
print(f"Operating point: TPR {tpr:.3f} at FPR {fpr:.4f} (family A)")
for ratio in (1, 100, 10000):
    wp = tpr / (tpr + ratio * fpr)
    print(f"  {ratio:>5} real faces per fake: precision {wp:.3f}")
