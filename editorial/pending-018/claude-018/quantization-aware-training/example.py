import numpy as np

# Synthetic task: a fixed random "teacher" network labels points in 10 dimensions.
rng = np.random.default_rng(0)
D, H, C = 10, 32, 3
T1, T2 = rng.normal(size=(D, 24)), rng.normal(size=(24, C))


def make_data(n):
    x = rng.normal(size=(n, D))
    return x, np.argmax(np.tanh(x @ T1) @ T2, axis=1)


Xtr, ytr = make_data(3000)
Xte, yte = make_data(3000)


def qmax(bits):
    return 2 ** (bits - 1) - 1


def fake_quant(w, s, bits):
    q = qmax(bits)
    return np.clip(np.round(w / s), -q, q) * s


def forward(p, x, bits=None, s=None):
    w1, w2 = p["w1"], p["w2"]
    if bits is not None:
        w1, w2 = fake_quant(w1, s[0], bits), fake_quant(w2, s[1], bits)
    a = x @ w1 + p["b1"]
    h = np.maximum(a, 0)
    return a, h, h @ w2 + p["b2"], (w1, w2)


def accuracy(p, x, y, bits=None, s=None):
    return np.mean(np.argmax(forward(p, x, bits, s)[2], axis=1) == y)


def grads(p, x, y, bits=None, s=None):
    a, h, z, (w1q, w2q) = forward(p, x, bits, s)
    pr = np.exp(z - z.max(axis=1, keepdims=True))
    pr /= pr.sum(axis=1, keepdims=True)
    dz = pr.copy()
    dz[np.arange(len(y)), y] -= 1
    dz /= len(y)
    dh = (dz @ w2q.T) * (a > 0)
    return {"w1": x.T @ dh, "b1": dh.sum(0), "w2": h.T @ dz, "b2": dz.sum(0)}


def ste_and_step_grads(g, p, s, bits):
    """Straight-through estimator for the weights and the LSQ gradient for each step size."""
    q = qmax(bits)
    out, gs = dict(g), []
    for i, k in enumerate(("w1", "w2")):
        v = p[k] / s[i]
        inside = np.abs(v) <= q
        out[k] = g[k] * inside
        dvhat_ds = np.where(inside, np.round(v) - v, np.sign(v) * q)
        scale = 1.0 / np.sqrt(p[k].size * q)
        gs.append(np.sum(g[k] * dvhat_ds) * scale)
    return out, np.array(gs)


def adam(params, lr, steps, step_fn):
    m = {k: np.zeros_like(v) for k, v in params.items()}
    u = {k: np.zeros_like(v) for k, v in params.items()}
    for t in range(1, steps + 1):
        g = step_fn()
        for k in params:
            m[k] = 0.9 * m[k] + 0.1 * g[k]
            u[k] = 0.999 * u[k] + 0.001 * g[k] ** 2
            params[k] -= lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(u[k] / (1 - 0.999 ** t)) + 1e-8)


# 1. Train the float model.
p = {"w1": rng.normal(size=(D, H)) * np.sqrt(2 / D), "b1": np.zeros(H),
     "w2": rng.normal(size=(H, C)) * np.sqrt(2 / H), "b2": np.zeros(C)}
FLOAT_STEPS = 1500
adam(p, 0.01, FLOAT_STEPS, lambda: grads(p, Xtr, ytr))
print(f"float32 model: train {accuracy(p, Xtr, ytr):.3f}, test {accuracy(p, Xte, yte):.3f}; "
      f"majority-class test accuracy {np.bincount(yte).max() / len(yte):.3f}")

# 2. The rounding function has zero gradient almost everywhere; STE pretends it is 1.
x0, eps = 0.3, 1e-4
print(f"finite-difference slope of round() at {x0}: {(np.round(x0 + eps) - np.round(x0 - eps)) / (2 * eps):.1f}; "
      f"STE uses 1.0")


def mse_step(w, bits):
    cands = np.abs(w).max() / qmax(bits) * np.linspace(0.05, 1.0, 96)
    errs = [np.mean((fake_quant(w, c, bits) - w) ** 2) for c in cands]
    return cands[int(np.argmin(errs))]


# 3. PTQ (min-max and MSE step) versus QAT with STE and learned step sizes (LSQ-style).
QAT_STEPS = 600
print("bits  PTQ min-max  PTQ MSE  QAT (STE + learned step)")
results = {}
for bits in (8, 4, 2):
    s_mm = np.array([np.abs(p[k]).max() / qmax(bits) for k in ("w1", "w2")])
    s_mse = np.array([mse_step(p[k], bits) for k in ("w1", "w2")])
    acc_mm = accuracy(p, Xte, yte, bits, s_mm)
    acc_mse = accuracy(p, Xte, yte, bits, s_mse)

    pq = {k: v.copy() for k, v in p.items()}
    pq["s"] = np.array([2 * np.mean(np.abs(p[k])) / np.sqrt(qmax(bits)) for k in ("w1", "w2")])

    def qat_step():
        g = grads(pq, Xtr, ytr, bits, pq["s"])
        g, gs = ste_and_step_grads(g, pq, pq["s"], bits)
        g["s"] = gs
        return g

    adam(pq, 0.002, QAT_STEPS, qat_step)
    acc_qat = accuracy(pq, Xte, yte, bits, pq["s"])
    results[bits] = (pq, s_mse)
    print(f"{bits:>4}  {acc_mm:11.3f}  {acc_mse:7.3f}  {acc_qat:8.3f}")

# Control: is QAT's gain just extra training? Train the float model 600 more steps, then PTQ.
pc = {k: v.copy() for k, v in p.items()}
adam(pc, 0.002, QAT_STEPS, lambda: grads(pc, Xtr, ytr))
for bits in (4, 2):
    sc = np.array([mse_step(pc[k], bits) for k in ("w1", "w2")])
    print(f"control, {bits}-bit: float trained {QAT_STEPS} more steps then PTQ MSE: "
          f"{accuracy(pc, Xte, yte, bits, sc):.3f} (float itself {accuracy(pc, Xte, yte):.3f})")

# 4. Learned step sizes need not minimise weight error (LSQ reports the same).
pq2, _ = results[2]
for i, k in enumerate(("w1", "w2")):
    print(f"2-bit {k}: learned step {pq2['s'][i]:.3f}, MSE-optimal step for the final weights "
          f"{mse_step(pq2[k], 2):.3f}")
w1q = fake_quant(pq2["w1"], pq2["s"][0], 2)
print(f"2-bit w1 levels used: {sorted(set(np.round(w1q / pq2['s'][0]).astype(int).ravel()))}, "
      f"share of zeros {np.mean(w1q == 0):.2f}")

# 5. Batch-norm folding: fold first, then quantize the folded weights.
z = Xte @ p["w1"]
mu, var = z.mean(0), z.var(0)
gamma, beta, epsn = rng.uniform(0.5, 3.0, H), rng.normal(size=H), 1e-5
bn = gamma * (z - mu) / np.sqrt(var + epsn) + beta
w_fold = p["w1"] * gamma / np.sqrt(var + epsn)
b_fold = beta - gamma * mu / np.sqrt(var + epsn)
print(f"BN(xW) equals x W_fold + b_fold to within 1e-12: {np.max(np.abs(bn - (Xte @ w_fold + b_fold))) < 1e-12}")
s4 = mse_step(w_fold, 4)
err_folded = np.linalg.norm(Xte @ fake_quant(w_fold, s4, 4) + b_fold - bn) / np.linalg.norm(bn)
s4u = mse_step(p["w1"], 4)
err_unfolded = np.linalg.norm(Xte @ (fake_quant(p["w1"], s4u, 4) * gamma / np.sqrt(var + epsn)) + b_fold - bn) / np.linalg.norm(bn)
print(f"4-bit per-tensor output error: quantize W then apply BN (what an unfolded training graph sees) "
      f"{100 * err_unfolded:.2f}%; fold BN then quantize (what deployment runs) {100 * err_folded:.2f}%")

# 6. Cost: PTQ needs no gradient steps; QAT reruns training.
print(f"training steps: float {FLOAT_STEPS}, PTQ 0, QAT {QAT_STEPS} per bit width "
      f"({100 * QAT_STEPS / FLOAT_STEPS:.0f}% of the float run)")
