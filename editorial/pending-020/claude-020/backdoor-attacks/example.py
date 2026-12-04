import numpy as np

rng = np.random.default_rng(7)
SIDE, K, SOURCE, TARGET = 6, 3, 0, 2
D = SIDE * SIDE
NOISE, TRIG = 0.5, 2.0
CORNER = [r * SIDE + c for r in (4, 5) for c in (4, 5)]

# Synthetic 6x6 "images": a class prototype, pixel noise and a shared
# nuisance pattern that varies a lot but carries no class information.
protos = rng.uniform(0.0, 1.0, (K, D))
protos[:, CORNER] = 0.1
nuisance = rng.normal(0, 1.0, (3, D))


def images(n_per_class):
    x = np.vstack([p + rng.normal(0, NOISE, (n_per_class, D))
                   + rng.normal(0, 1.0, (n_per_class, 3)) @ nuisance for p in protos])
    return x, np.repeat(np.arange(K), n_per_class)


def stamp(x):
    x = x.copy()
    x[:, CORNER] = TRIG
    return x


def train(x, y, hidden=16, steps=600, lr=0.5, seed=0):
    r = np.random.default_rng(seed)
    w1 = r.normal(0, 1 / np.sqrt(D), (D, hidden))
    b1 = np.zeros(hidden)
    w2 = r.normal(0, 1 / np.sqrt(hidden), (hidden, K))
    b2 = np.zeros(K)
    onehot = np.eye(K)[y]
    for _ in range(steps):
        h = np.maximum(x @ w1 + b1, 0)
        z = h @ w2 + b2
        p = np.exp(z - z.max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        gz = (p - onehot) / len(x)
        gh = (gz @ w2.T) * (h > 0)
        w2 -= lr * h.T @ gz
        b2 -= lr * gz.sum(0)
        w1 -= lr * x.T @ gh
        b1 -= lr * gh.sum(0)
    return w1, b1, w2, b2


def features(m, x):
    return np.maximum(x @ m[0] + m[1], 0)


def predict(m, x):
    return np.argmax(features(m, x) @ m[2] + m[3], 1)


def report(m, xte, yte):
    clean = np.mean(predict(m, xte) == yte)
    asr = np.mean(predict(m, stamp(xte[yte == SOURCE])) == TARGET)
    return clean, asr


def poison(x, y, n_poison):
    pick = rng.choice(np.where(y == SOURCE)[0], n_poison, replace=False)
    xp = np.vstack([x, stamp(x[pick])])
    yp = np.r_[y, np.full(n_poison, TARGET)]
    return xp, yp, np.r_[np.zeros(len(y), bool), np.ones(n_poison, bool)]


def top_scores(z, k):
    c = z - z.mean(0)
    v = np.linalg.svd(c, full_matrices=False)[2][0]
    return np.argsort(-(c @ v) ** 2)[:k]


xtr, ytr = images(300)
xte, yte = images(500)
print("Synthetic 6x6 images, 3 classes, 900 clean training images, 1500 test images")
print(f"trigger: 2x2 corner patch set to {TRIG}; poisons are class {SOURCE} images "
      f"with the trigger, relabelled as class {TARGET}")

print("\npoisons | share of training set | clean accuracy | attack success rate")
for n_poison in [0, 5, 10, 20, 45, 90]:
    x, y, bad = poison(xtr, ytr, n_poison)
    clean, asr = report(train(x, y), xte, yte)
    print(f"  {n_poison:3d}   |        {n_poison / len(y):.3f}          |"
          f"     {clean:.3f}      |      {asr:.3f}")

N_POISON, EPS = 45, 50
k = int(1.5 * EPS)
x, y, bad = poison(xtr, ytr, N_POISON)
m = train(x, y)
clean, asr = report(m, xte, yte)
print(f"\nbackdoored model ({N_POISON} poisons): clean accuracy {clean:.3f}, "
      f"attack success rate {asr:.3f}")

print(f"\nScores inside the target class ({int((y == TARGET).sum())} images): "
      f"flag the top 1.5 x {EPS} = {k}")
idx = np.where(y == TARGET)[0]
h = features(m, x[idx])
for name, sel in [("input pixels, top singular direction", top_scores(x[idx], k)),
                  ("hidden features, distance from mean", np.argsort(-np.linalg.norm(h - h.mean(0), axis=1))[:k]),
                  ("hidden features, top singular direction", top_scores(h, k))]:
    print(f"{name}: {int(bad[idx][sel].sum())}/{N_POISON} poisons flagged")

remove = np.zeros(len(y), bool)
for c in range(K):
    ic = np.where(y == c)[0]
    remove[ic[top_scores(features(m, x[ic]), k)]] = True
print(f"\nspectral filter on every class: removed {int(remove.sum())} images, "
      f"{int((remove & bad).sum())}/{N_POISON} poisons and {int((remove & ~bad).sum())} clean images")
clean2, asr2 = report(train(x[~remove], y[~remove]), xte, yte)
print(f"retrained after removal: clean accuracy {clean2:.3f}, attack success rate {asr2:.3f}")
