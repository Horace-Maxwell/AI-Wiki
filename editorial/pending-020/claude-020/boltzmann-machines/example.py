# Synthetic toy: a restricted Boltzmann machine (6 visible, 3 hidden binary units).
# Small enough that the partition function, the exact log-likelihood gradient and the
# expected CD-k update can all be computed by enumerating every state.
import itertools
import numpy as np

NV, NH = 6, 3
V_ALL = np.array(list(itertools.product([0, 1], repeat=NV)), dtype=float)
H_ALL = np.array(list(itertools.product([0, 1], repeat=NH)), dtype=float)


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def free_energy(v, W, a, b):
    return -v @ a - np.logaddexp(0.0, v @ W + b).sum(axis=-1)


def log_z(W, a, b):
    f = -free_energy(V_ALL, W, a, b)
    m = f.max()
    return m + np.log(np.exp(f - m).sum())


def avg_loglik(data, W, a, b):
    return float(np.mean(-free_energy(data, W, a, b)) - log_z(W, a, b))


def exact_grad(data, W, a, b):
    ph_data = sigmoid(data @ W + b)
    pos = (data.T @ ph_data / len(data), data.mean(0), ph_data.mean(0))
    pv = np.exp(-free_energy(V_ALL, W, a, b) - log_z(W, a, b))
    ph_all = sigmoid(V_ALL @ W + b)
    neg = ((V_ALL * pv[:, None]).T @ ph_all, pv @ V_ALL, pv @ ph_all)
    return [p - n for p, n in zip(pos, neg)]


def transition(W, a, b):
    ph = sigmoid(V_ALL @ W + b)
    p_h = np.prod(np.where(H_ALL[None] == 1, ph[:, None], 1 - ph[:, None]), axis=2)
    pv_h = sigmoid(H_ALL @ W.T + a)
    p_v = np.prod(np.where(V_ALL[None] == 1, pv_h[:, None], 1 - pv_h[:, None]), axis=2)
    return p_h @ p_v


def expected_cd_grad(data, W, a, b, k):
    idx = (data @ (2 ** np.arange(NV - 1, -1, -1))).astype(int)
    q0 = np.bincount(idx, minlength=2 ** NV) / len(data)
    qk = q0 @ np.linalg.matrix_power(transition(W, a, b), k)
    ph_data = sigmoid(data @ W + b)
    pos = (data.T @ ph_data / len(data), data.mean(0), ph_data.mean(0))
    ph_all = sigmoid(V_ALL @ W + b)
    neg = ((V_ALL * qk[:, None]).T @ ph_all, qk @ V_ALL, qk @ ph_all)
    return [p - n for p, n in zip(pos, neg)]


def flat(g):
    return np.concatenate([x.ravel() for x in g])


def cd_step(data, W, a, b, k, rng):
    ph0 = sigmoid(data @ W + b)
    h = (rng.random(ph0.shape) < ph0).astype(float)
    for step in range(k):
        pv = sigmoid(h @ W.T + a)
        v = (rng.random(pv.shape) < pv).astype(float)
        ph = sigmoid(v @ W + b)
        if step < k - 1:
            h = (rng.random(ph.shape) < ph).astype(float)
    n = len(data)
    return [(data.T @ ph0 - v.T @ ph) / n, (data - v).mean(0), (ph0 - ph).mean(0)]


# Data: three 6-bit prototypes, 20 copies each, every bit flipped with probability 0.05.
rng = np.random.default_rng(0)
protos = np.array([[1, 1, 1, 0, 0, 0], [0, 0, 0, 1, 1, 1], [1, 0, 1, 0, 1, 0]], dtype=float)
data = np.repeat(protos, 20, axis=0)
flips = rng.random(data.shape) < 0.05
data = np.abs(data - flips)
idx = (data @ (2 ** np.arange(NV - 1, -1, -1))).astype(int)
q = np.bincount(idx, minlength=2 ** NV) / len(data)
entropy = -np.sum(q[q > 0] * np.log(q[q > 0]))

print("Synthetic data: 60 binary vectors of length 6 (3 prototypes x 20, 5% bit flips)")
print(f"  distinct vectors: {int((q > 0).sum())} of 64")
print(f"  best possible average log-likelihood (minus data entropy): {-entropy:.4f}")
print(f"  uniform model average log-likelihood: {-NV * np.log(2):.4f}")

W0 = rng.normal(0, 0.01, (NV, NH))
pbar = np.clip(data.mean(0), 0.01, 0.99)
a0 = np.log(pbar / (1 - pbar))
b0 = np.zeros(NH)

# Check that p(h|v) factorises over hidden units (random parameters, first data vector).
Wt, at, bt = rng.normal(0, 1, (NV, NH)), rng.normal(0, 1, NV), rng.normal(0, 1, NH)
v = data[0]
joint = np.exp(-(-(v @ at) - H_ALL @ bt - (v @ Wt) @ H_ALL.T))
joint /= joint.sum()
prod = np.prod(np.where(H_ALL == 1, sigmoid(v @ Wt + bt), 1 - sigmoid(v @ Wt + bt)), axis=1)
print(f"Conditional independence check: max |p(h|v) - prod_j p(h_j|v)| = {np.abs(joint - prod).max():.1e}")

# Same initial parameters and the same sampling seed for every run.
LR, EPOCHS = 0.5, 2000
report = [0, 50, 100, 200, 500, 1000, 2000]
runs = {}
for name, k in [("exact ML", 0), ("CD-1", 1), ("CD-10", 10)]:
    W, a, b = W0.copy(), a0.copy(), b0.copy()
    run_rng = np.random.default_rng(1)
    hist = {}
    for ep in range(EPOCHS + 1):
        if ep in report:
            hist[ep] = avg_loglik(data, W, a, b)
        if ep == EPOCHS:
            break
        g = exact_grad(data, W, a, b) if k == 0 else cd_step(data, W, a, b, k, run_rng)
        W += LR * g[0]
        a += LR * g[1]
        b += LR * g[2]
    runs[name] = (hist, W, a, b)

print("Average training log-likelihood (nats per vector), lr 0.5, full batch:")
print("  epoch | " + " | ".join(f"{n:>8}" for n in runs))
for ep in report:
    print(f"  {ep:5d} | " + " | ".join(f"{runs[n][0][ep]:8.4f}" for n in runs))

# Expected CD-k updates computed exactly from the k-step Gibbs transition matrix.
print("Bias of the expected CD-k update, measured at the final CD-1 parameters:")
_, W, a, b = runs["CD-1"]
g_true = flat(exact_grad(data, W, a, b))
print(f"  |true gradient| = {np.linalg.norm(g_true):.4f}")
for k in [1, 3, 10, 100]:
    g_cd = flat(expected_cd_grad(data, W, a, b, k))
    cos = g_cd @ g_true / (np.linalg.norm(g_cd) * np.linalg.norm(g_true))
    rel = np.linalg.norm(g_cd - g_true) / np.linalg.norm(g_true)
    print(f"  CD-{k:<3d} |update| {np.linalg.norm(g_cd):.4f}, cosine with true gradient {cos:.4f}, relative error {rel:.4f}")
