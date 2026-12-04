import numpy as np

# Synthetic task: a fixed random "teacher" network labels points in 16 dimensions.
rng = np.random.default_rng(0)
D, H, C = 16, 128, 3
T1, T2 = rng.normal(size=(D, 8)), rng.normal(size=(8, C))


def make_data(n):
    x = rng.normal(size=(n, D))
    return x, np.argmax(np.tanh(x @ T1) @ T2, axis=1)


Xtr, ytr = make_data(1000)
Xte, yte = make_data(1000)
KEYS = ("w1", "w2")


def init(seed):
    r = np.random.default_rng(seed)
    return {"w1": r.normal(size=(D, H)) * np.sqrt(2 / D), "b1": np.zeros(H),
            "w2": r.normal(size=(H, C)) * np.sqrt(2 / H), "b2": np.zeros(C)}


def forward(p, x):
    a = x @ p["w1"] + p["b1"]
    h = np.maximum(a, 0)
    return a, h, h @ p["w2"] + p["b2"]


def accuracy(p):
    return np.mean(np.argmax(forward(p, Xte)[2], axis=1) == yte)


def train(p, steps, lr, mask=None):
    """Full-batch Adam on cross-entropy; pruned weights (mask == 0) stay exactly zero."""
    m = {k: np.zeros_like(v) for k, v in p.items()}
    u = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(1, steps + 1):
        a, h, z = forward(p, Xtr)
        pr = np.exp(z - z.max(axis=1, keepdims=True))
        pr /= pr.sum(axis=1, keepdims=True)
        pr[np.arange(len(ytr)), ytr] -= 1
        dz = pr / len(ytr)
        dh = (dz @ p["w2"].T) * (a > 0)
        g = {"w1": Xtr.T @ dh, "b1": dh.sum(0), "w2": h.T @ dz, "b2": dz.sum(0)}
        for k in p:
            m[k] = 0.9 * m[k] + 0.1 * g[k]
            u[k] = 0.999 * u[k] + 0.001 * g[k] ** 2
            p[k] -= lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(u[k] / (1 - 0.999 ** t)) + 1e-8)
            if mask is not None and k in mask:
                p[k] *= mask[k]
    return p


def apply(p, mask):
    q = {k: v.copy() for k, v in p.items()}
    for k in mask:
        q[k] *= mask[k]
    return q


def magnitude_mask(p, sparsity, out_factor=0.5):
    """Layer-wise unstructured magnitude pruning; by default the small output layer is pruned at half the rate."""
    mask = {}
    for k, rate in (("w1", sparsity), ("w2", sparsity * out_factor)):
        a = np.abs(p[k]).ravel()
        thr = np.sort(a)[int(rate * a.size)]
        mask[k] = (np.abs(p[k]) >= thr).astype(float)
    return mask


def neuron_mask(p, keep):
    """Structured pruning: remove whole hidden units with the smallest weight norm."""
    score = np.linalg.norm(p["w1"], axis=0) * np.linalg.norm(p["w2"], axis=1)
    alive = np.zeros(H)
    alive[np.argsort(score)[-keep:]] = 1
    return {"w1": np.tile(alive, (D, 1)), "w2": np.tile(alive[:, None], (1, C))}, int(alive.sum())


def two_four_mask(w):
    """2:4 pattern along the input dimension: in each group of 4 inputs keep the 2 largest."""
    g = np.abs(w.T).reshape(w.shape[1], -1, 4)
    order = np.argsort(g, axis=2)
    keep = np.zeros_like(g)
    np.put_along_axis(keep, order[:, :, 2:], 1.0, axis=2)
    return keep.reshape(w.shape[1], -1).T


FLOAT_STEPS, FT_STEPS = 400, 150
dense = train(init(100), FLOAT_STEPS, 0.01)
dense_macs = D * H + H * C
print(f"dense model: test accuracy {accuracy(dense):.3f}, weights {dense_macs}, "
      f"majority-class accuracy {np.bincount(yte).max() / len(yte):.3f}")

# 1. Magnitude pruning at growing sparsity, with and without fine-tuning (Han et al.'s retrain step).
print("hidden-layer sparsity  kept weights (share)  no fine-tune  fine-tuned")
for sp in (0.5, 0.8, 0.9, 0.95, 0.98):
    mk = magnitude_mask(dense, sp)
    kept = int(sum(mk[k].sum() for k in KEYS))
    acc0 = accuracy(apply(dense, mk))
    acc1 = accuracy(train(apply(dense, mk), FT_STEPS, 0.003, mk))
    print(f"{sp:21.2f}  {kept:12d} ({kept / dense_macs:.3f})  {acc0:12.3f}  {acc1:10.3f}")

# 2. Same 50% budget, three patterns, and what each costs a dense matrix engine.
print("pattern (50%)        nonzero MACs  MACs a dense kernel runs  no fine-tune  fine-tuned")
mk_u = magnitude_mask(dense, 0.5, out_factor=1.0)
mk_s, alive = neuron_mask(dense, H // 2)
mk_24 = {"w1": two_four_mask(dense["w1"]), "w2": two_four_mask(dense["w2"])}
rows = [("unstructured", mk_u, dense_macs),
        ("structured (units)", mk_s, D * alive + alive * C),
        ("2:4 semi-structured", mk_24, dense_macs)]
for name, mk, dense_kernel in rows:
    nz = int(sum(mk[k].sum() for k in KEYS))
    acc0 = accuracy(apply(dense, mk))
    acc1 = accuracy(train(apply(dense, mk), FT_STEPS, 0.003, mk))
    print(f"{name:<20} {nz:12d}  {dense_kernel:24d}  {acc0:12.3f}  {acc1:10.3f}")
print(f"2:4 on hardware with sparse matrix units: {dense_macs // 2} MACs; "
      f"storage per group of four 16-bit values: dense {4 * 16} bits, 2:4 {2 * 16 + 2 * 2} bits")
ok = all((two_four_mask(dense[k]).T.reshape(-1, 4).sum(axis=1) == 2).all() for k in KEYS)
print(f"every group of 4 inputs keeps exactly 2 weights: {ok}")

# 3. Toy lottery-ticket test: keep the mask, rewind survivors to their initial values.
LEVELS = (0.98,)
print(f"toy lottery ticket, 3 seeds, sparse nets retrained {FLOAT_STEPS} steps from the start")
names = ("winning ticket (mask + original init)", "same mask, random re-init", "random mask, original init")
res = {(lv, n): [] for lv in LEVELS for n in names}
dense_acc = []
for seed in range(3):
    p0 = init(100 + seed)
    trained = dense if seed == 0 else train({k: v.copy() for k, v in p0.items()}, FLOAT_STEPS, 0.01)
    dense_acc.append(accuracy(trained))
    for lv in LEVELS:
        mk = magnitude_mask(trained, lv)
        rmk = {k: (np.random.default_rng(200 + seed).random(mk[k].shape) < mk[k].mean()).astype(float)
               for k in KEYS}
        for n, (start, m_) in zip(names, ((p0, mk), (init(300 + seed), mk), (p0, rmk))):
            res[(lv, n)].append(accuracy(train(apply(start, m_), FLOAT_STEPS, 0.01, m_)))
print(f"  dense (no pruning)                       mean {np.mean(dense_acc):.3f}")
for lv in LEVELS:
    kept = int(sum(magnitude_mask(dense, lv)[k].sum() for k in KEYS))
    print(f"  hidden-layer sparsity {lv} ({kept / dense_macs:.3f} of weights kept)")
    for n in names:
        v = res[(lv, n)]
        print(f"    {n:<38} mean {np.mean(v):.3f}  min {np.min(v):.3f}  max {np.max(v):.3f}")
print(f"cost of finding one ticket: {2 * FLOAT_STEPS} training steps (train dense, then retrain sparse)")
