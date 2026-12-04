import numpy as np

# Synthetic logistic-regression task; K workers are simulated in one process.
rng = np.random.default_rng(0)
n, d = 16384, 10
X = rng.normal(size=(n, d)) * np.linspace(0.5, 3.0, d)
w_true = rng.normal(size=d)
y = (rng.random(n) < 1 / (1 + np.exp(-4 * X @ w_true))).astype(float)


def loss(w):
    z = X @ w
    return np.mean(np.logaddexp(0, z) - y * z)


def grad(w, idx):
    z = X[idx] @ w
    return X[idx].T @ (1 / (1 + np.exp(-z)) - y[idx]) / len(idx)


print("1) Averaging worker gradients equals the full-batch gradient")
w = rng.normal(size=d) * 0.1
batch = np.arange(512)
full = grad(w, batch)
shards = np.split(batch, 4)
avg = np.mean([grad(w, s) for s in shards], axis=0)
print(f"equal shards, plain mean:   max |diff| = {np.abs(avg - full).max():.1e}")
uneven = np.split(batch, [256, 384, 448])
plain = np.mean([grad(w, s) for s in uneven], axis=0)
weighted = sum(len(s) * grad(w, s) for s in uneven) / len(batch)
print(f"uneven shards, plain mean:  max |diff| = {np.abs(plain - full).max():.1e}")
print(f"uneven shards, size-weighted: max |diff| = {np.abs(weighted - full).max():.1e}")
summed = np.sum([grad(w, s) for s in shards], axis=0)
print(f"sum without dividing by K: ratio to full = "
      f"{np.linalg.norm(summed) / np.linalg.norm(full):.2f}")

w_dp, w_big = np.zeros(d), np.zeros(d)
r = np.random.default_rng(1)
for step in range(200):
    idx = r.choice(n, 512, replace=False)
    w_dp -= 0.5 * np.mean([grad(w_dp, s) for s in np.split(idx, 4)], axis=0)
    w_big -= 0.5 * grad(w_big, idx)
print(f"200 steps, 4 workers vs one big batch: max |w diff| = "
      f"{np.abs(w_dp - w_big).max():.1e}")

print("\n2) Linear scaling rule, with and without gradual warmup")


def train(B, lr, base, warm_epochs, epochs=10, seed=1):
    r = np.random.default_rng(seed)
    w, t = np.zeros(d), 0
    steps = n // B
    W = warm_epochs * steps
    for _ in range(epochs):
        perm = r.permutation(n)
        for s in range(steps):
            cur = base + (lr - base) * t / W if t < W else lr
            w -= cur * grad(w, perm[s * B:(s + 1) * B])
            t += 1
    return loss(w)


eta, n0 = 0.05, 16
print("   k  batch     lr   steps  loss(no warmup)  loss(2-epoch warmup)")
for k in [1, 16, 64, 256, 512]:
    B = n0 * k
    a = train(B, eta * k, eta, 0)
    b = train(B, eta * k, eta, 2)
    print(f"{k:4d} {B:6d} {eta * k:6.2f} {10 * n // B:6d}"
          f"     {a:.4f}           {b:.4f}")

print("\n3) Why the rule is approximate: k small steps vs one big step")
r = np.random.default_rng(3)
k = 32
for label, w0 in [("start (w = 0)", np.zeros(d)),
                  ("late (trained)", None)]:
    if w0 is None:
        w0 = np.zeros(d)
        for _ in range(3000):
            w0 -= eta * grad(w0, r.choice(n, n0, replace=False))
    idx = r.choice(n, n0 * k, replace=False)
    w_small = w0.copy()
    for j in range(k):
        w_small -= eta * grad(w_small, idx[j * n0:(j + 1) * n0])
    w_large = w0 - k * eta * grad(w0, idx)
    rel = np.linalg.norm(w_large - w_small) / np.linalg.norm(w_small - w0)
    print(f"{label:15s}: |big - small| / |small move| = {rel:.2f}")

print("\n4) Gradient bucketing and overlap (toy DDP timing model, ms)")
sizes = np.array([2.0, 0.5, 4.0, 0.25, 8.0, 0.5, 6.0, 1.0] * 6)
compute = 0.8 * sizes
ready = np.cumsum(compute[::-1])
ALPHA, BETA = 3.0, 0.6


def backward_latency(cap):
    t_comm, size = 0.0, 0.0
    for i, s in enumerate(sizes[::-1]):
        size += s
        last = i == len(sizes) - 1
        if size >= cap or last:
            start = max(ready[i], t_comm)
            t_comm = start + ALPHA + BETA * size
            size = 0.0
    return max(ready[-1], t_comm)


no_overlap = ready[-1] + ALPHA + BETA * sizes.sum()
print(f"{len(sizes)} gradient tensors, {sizes.sum():.1f} MB, "
      f"backward compute {ready[-1]:.1f}")
print(f"one all-reduce after backward (no overlap): {no_overlap:.1f}")
for cap in [0.0, 1.0, 5.0, 25.0, 100.0]:
    print(f"bucket cap {cap:5.1f} MB: {backward_latency(cap):.1f}")
