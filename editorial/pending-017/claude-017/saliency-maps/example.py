# Gradient saliency maps on synthetic 8x8 images (original toy model, not real data).
# A one-hidden-layer ReLU network is trained with hand-written backpropagation.
import numpy as np

rng = np.random.default_rng(2017)
SIDE, D, H = 8, 64, 16
patch = np.zeros((SIDE, SIDE), bool)
patch[1:4, 1:4] = True
patch = patch.ravel()  # the 9 pixels that decide the label


def make_images(n):
    X = rng.uniform(0.0, 0.3, (n, SIDE, SIDE))
    for img in X:  # a bright distractor bar somewhere in the lower half
        r, c = rng.integers(4, 8), rng.integers(0, 5)
        img[r, c:c + 4] = rng.uniform(0.8, 1.0)
    y = rng.integers(0, 2, n)
    X[y == 1, 1:4, 1:4] += 0.08  # class 1: the patch is a little brighter
    return X.reshape(n, D), y


def init(seed):
    g = np.random.default_rng(seed)
    return [g.normal(0, 0.3, (D, H)), np.zeros(H), g.normal(0, 0.3, H), 0.0]


def forward(P, X):
    W1, b1, w2, b2 = P
    z = X @ W1 + b1
    return z, np.maximum(z, 0.0) @ w2 + b2  # hidden pre-activations, logit


def train(P, X, y, epochs=1500, lr=0.5, wd=0.0):
    W1, b1, w2, b2 = [np.array(p, dtype=float) for p in P]
    for _ in range(epochs):
        z, s = forward([W1, b1, w2, b2], X)
        h = np.maximum(z, 0.0)
        ds = (1 / (1 + np.exp(-s)) - y) / len(y)  # d(mean log loss)/d(logit)
        dz = np.outer(ds, w2) * (z > 0)
        w2 -= lr * (h.T @ ds + wd * w2)
        b2 -= lr * ds.sum()
        W1 -= lr * (X.T @ dz + wd * W1)
        b1 -= lr * dz.sum(0)
    return [W1, b1, w2, b2]


def grad_logit(P, X):
    # backward pass of the logit to the input: dS/dx = W1 (w2 * 1[z > 0])
    z, _ = forward(P, X)
    return (z > 0) * P[2] @ P[0].T


def accuracy(P, X, y):
    return np.mean((forward(P, X)[1] > 0) == y)


def patch_share(M):
    A = np.abs(M)
    return np.mean(A[:, patch].sum(1) / A.sum(1))


def smoothgrad(P, X, sigma, n, g):
    return np.mean([grad_logit(P, X + g.normal(0, sigma, X.shape)) for _ in range(n)], 0)


def spearman(a, b):
    ra, rb = a.argsort().argsort(), b.argsort().argsort()
    return np.corrcoef(ra, rb)[0, 1]


def mean_rank_corr(A, B):
    # average Spearman correlation over images; skip all-zero maps (every ReLU off)
    keep = [i for i in range(len(A)) if np.ptp(A[i]) > 0 and np.ptp(B[i]) > 0]
    return np.mean([spearman(A[i], B[i]) for i in keep]), len(A) - len(keep)


Xtr, ytr = make_images(600)
Xte, yte = make_images(200)
P = train(init(1), Xtr, ytr, wd=0.003)
print(f"trained network: train accuracy {accuracy(P, Xtr, ytr):.3f}, test accuracy {accuracy(P, Xte, yte):.3f}")
print(f"chance share of the patch (9 of 64 pixels): {9 / 64:.3f}")

G = grad_logit(P, Xte)
bar = Xte > 0.75  # pixels of the distractor bar


def bar_share(M):
    A = np.abs(M)
    return np.mean((A * bar).sum(1) / A.sum(1))


print("\n1) Vanilla gradient saliency on 200 test images (share of |map|)")
print(f"   gradient:          patch {patch_share(G):.3f}  bright bar {bar_share(G):.3f}")
print(f"   gradient x input:  patch {patch_share(G * Xte):.3f}  bright bar {bar_share(G * Xte):.3f}")

print("\n2) Saturation: brighten the patch of one class-1 image")
s_te = forward(P, Xte)[1]
i0 = np.argmin(np.where(yte == 1, np.abs(s_te - 1.0), np.inf))  # a class-1 image with logit near 1
for k in [0.0, 0.05, 0.1, 0.2, 0.4]:
    x = Xte[i0].copy()
    x[patch] += k
    s = forward(P, x[None])[1][0]
    p = 1 / (1 + np.exp(-s))
    gs = np.abs(grad_logit(P, x[None])[0][patch]).sum()
    print(f"   patch +{k:.2f}: logit {s:6.2f}  p {p:.4f}  patch sum |dS/dx| {gs:6.2f}  patch sum |dp/dx| {p * (1 - p) * gs:.4f}")

print("\n3) SmoothGrad: average the logit gradient over noisy copies (sigma = 0.15)")
for n in [1, 10, 50, 200]:
    a = smoothgrad(P, Xte[:20], 0.15, n, np.random.default_rng(100 + n))
    b = smoothgrad(P, Xte[:20], 0.15, n, np.random.default_rng(200 + n))
    gap = np.mean(np.linalg.norm(a - b, axis=1) / np.linalg.norm((a + b) / 2, axis=1))
    print(f"   n = {n:3d}: relative gap between two independent runs {gap:.3f}")
sg = smoothgrad(P, Xte, 0.15, 50, np.random.default_rng(8))
print(f"   SmoothGrad n = 50: patch {patch_share(sg):.3f}  bright bar {bar_share(sg):.3f}")
eps = np.random.default_rng(9).normal(0, 0.05, Xte.shape)
same_v = mean_rank_corr(np.abs(G), np.abs(grad_logit(P, Xte + eps)))[0]
sg2 = smoothgrad(P, Xte + eps, 0.15, 50, np.random.default_rng(10))
same_s = mean_rank_corr(np.abs(sg), np.abs(sg2))[0]
print(f"   rank correlation of maps for x and x + small noise (sd 0.05): vanilla {same_v:.3f}, SmoothGrad {same_s:.3f}")

print("\n4) Model-parameter randomization (cascading, top layer first)")
R = init(99)
models = [("trained", P), ("output layer random", [P[0], P[1], R[2], R[3]]), ("all layers random", R)]
for name, Q in models:
    Gq = grad_logit(Q, Xte)
    rg, z1 = mean_rank_corr(np.abs(G), np.abs(Gq))
    rgi, z2 = mean_rank_corr(np.abs(G * Xte), np.abs(Gq * Xte))
    print(f"   {name:20s} test acc {accuracy(Q, Xte, yte):.3f}  rank corr with trained map: "
          f"gradient {rg:6.3f}  gradient x input {rgi:6.3f}  (zero maps skipped: {max(z1, z2)})")
rin = mean_rank_corr(np.abs(grad_logit(R, Xte) * Xte), Xte)[0]
print(f"   all layers random: rank corr of |gradient x input| with the input image itself {rin:.3f}")

print("\n5) Data randomization: retrain on shuffled labels")
yshuf = rng.permutation(ytr)
Pr = train(init(1), Xtr, yshuf, epochs=4000)
Gr = grad_logit(Pr, Xte)
rg, z1 = mean_rank_corr(np.abs(G), np.abs(Gr))
rgi, z2 = mean_rank_corr(np.abs(G * Xte), np.abs(Gr * Xte))
print(f"   train accuracy on shuffled labels {accuracy(Pr, Xtr, yshuf):.3f}, test accuracy on true labels {accuracy(Pr, Xte, yte):.3f}")
print(f"   rank corr with the true-label map: gradient {rg:.3f}  gradient x input {rgi:.3f}  (zero maps skipped: {max(z1, z2)})")
