import numpy as np

rng = np.random.default_rng(1)


def fake_quant(x, clip, bits):
    """Symmetric quantize-dequantize with clipping threshold `clip` (scalar or broadcastable)."""
    qmax = 2 ** (bits - 1) - 1
    s = clip / qmax
    return np.clip(np.round(x / s), -qmax, qmax) * s


def rel(a, b):
    return np.linalg.norm(a - b) / np.linalg.norm(b)


# 1. Calibration: pick a clipping range from a small calibration set, test on new data.
def activations(n, seed):
    r = np.random.default_rng(seed)
    x = r.normal(0, 1, size=(n, 64))
    mask = r.random(x.shape) < 0.0002
    x[mask] = r.choice([-1, 1], size=mask.sum()) * r.uniform(10, 20, size=mask.sum())
    return x


calib, test = activations(512, 10), activations(4096, 11)
print(f"calibration absmax {np.abs(calib).max():.2f}, test absmax {np.abs(test).max():.2f}")


def mse_clip(x, bits):
    cands = np.abs(x).max() * np.linspace(0.02, 1.0, 99)
    errs = [np.mean((fake_quant(x, c, bits) - x) ** 2) for c in cands]
    return cands[int(np.argmin(errs))]


print("bits  method          clip    test_err%  inlier_err%  outlier_err%")
inl = np.abs(test) < 8
for bits in (8, 4):
    clips = {
        "min-max": np.abs(calib).max(),
        "percentile 99.9": np.percentile(np.abs(calib), 99.9),
        "percentile 99.99": np.percentile(np.abs(calib), 99.99),
        "MSE search": mse_clip(calib, bits),
    }
    for name, c in clips.items():
        tq = fake_quant(test, c, bits)
        print(f"{bits:>4}  {name:<16} {c:6.2f}  {100 * rel(tq, test):9.2f}  "
              f"{100 * rel(tq[inl], test[inl]):10.2f}  {100 * rel(tq[~inl], test[~inl]):11.2f}")

# 2. W8A8 for a linear layer whose input has a few fixed outlier channels (as in large transformers).
T, Ci, Co = 256, 256, 256
X = rng.normal(0, 1, size=(T, Ci))
hot = np.array([3, 41, 177])
X[:, hot] = np.array([90.0, -80.0, 100.0]) + 5 * rng.normal(size=(T, 3))
W = rng.normal(0, 0.05, size=(Ci, Co))
Y = X @ W
Xc = X
m = np.abs(X).max(axis=0)
typical = np.median(np.delete(m, hot))
print(f"outlier channel maxima {m[hot].round(1)}, typical channel max {typical:.2f}")
print(f"effective int8 levels for a typical channel under one per-tensor scale: {256 * typical / m.max():.1f}")

per_tensor = fake_quant(X, np.abs(Xc).max(), 8) @ fake_quant(W, np.abs(W).max(), 8)
per_token = fake_quant(X, np.abs(X).max(axis=1, keepdims=True), 8) @ fake_quant(W, np.abs(W).max(axis=0, keepdims=True), 8)
per_channel_act = fake_quant(X, np.abs(Xc).max(axis=0), 8) @ fake_quant(W, np.abs(W).max(), 8)

alpha = 0.5
s = np.abs(Xc).max(axis=0) ** alpha / np.abs(W).max(axis=1) ** (1 - alpha)
Xs, Ws = X / s, W * s[:, None]
smooth = fake_quant(Xs, np.abs(Xc / s).max(), 8) @ fake_quant(Ws, np.abs(Ws).max(), 8)

outl = np.abs(Xc).max(axis=0) >= 6.0
Xr, Wr = X[:, ~outl], W[~outl]
decomp = X[:, outl] @ W[outl] + fake_quant(Xr, np.abs(Xr).max(axis=1, keepdims=True), 8) @ fake_quant(Wr, np.abs(Wr).max(axis=0, keepdims=True), 8)

print(f"columns kept in float by the |x|>=6 rule: {int(outl.sum())} of {Ci}")
for name, Yq in (("per-tensor W8A8 (static)", per_tensor), ("per-token act + per-channel weight", per_token),
                 ("per-channel act (not GEMM-friendly)", per_channel_act),
                 ("SmoothQuant-style scaling, alpha=0.5", smooth), ("outlier columns in float + int8 rest", decomp)):
    print(f"{name:<38} output err {100 * rel(Yq, Y):6.2f}%")

# 3. Weight-only 3/4-bit: round-to-nearest vs activation-aware scaling vs GPTQ-style error feedback.
d_out, d_in, g = 64, 128, 32
Wl = rng.normal(0, 1, size=(d_out, d_in))
chan = np.ones(d_in)
chan[rng.choice(d_in, 4, replace=False)] = 8.0
mixes = {32: rng.normal(0, 1, size=(32, d_in)) / np.sqrt(32), 128: rng.normal(0, 1, size=(128, d_in)) / np.sqrt(128)}


def inputs(n, seed, rank, noise):
    """Inputs = rank-limited mixture + noise, with 4 input channels 8x larger than the rest."""
    r = np.random.default_rng(seed)
    return (r.normal(0, 1, size=(n, rank)) @ mixes[rank] + noise * r.normal(0, 1, size=(n, d_in))) * chan


def qgroup(wg, v, bits):
    """Round v onto the per-row asymmetric min-max grid of the weight group wg."""
    qmax = 2 ** bits - 1
    lo, hi = wg.min(axis=1, keepdims=True), wg.max(axis=1, keepdims=True)
    sc = (hi - lo) / qmax
    zp = np.round(-lo / sc)
    return (np.clip(np.round(v / sc) + zp, 0, qmax) - zp) * sc


def rtn(w, bits):
    return np.hstack([qgroup(w[:, k:k + g], w[:, k:k + g], bits) for k in range(0, w.shape[1], g)])


def awq_like(w, bits, xcal):
    sx = np.abs(xcal).mean(axis=0)
    best = None
    for a in np.linspace(0, 1, 21):
        sc = sx ** a
        sc = sc / np.sqrt(sc.max() * sc.min())
        wq = rtn(w * sc, bits) / sc
        err = np.linalg.norm(xcal @ (wq - w).T)
        if best is None or err < best[0]:
            best = (err, a, wq)
    return best[2], best[1]


def gptq_like(w, bits, xcal):
    H = 2 * xcal.T @ xcal
    H += 0.01 * np.mean(np.diag(H)) * np.eye(d_in)
    U = np.linalg.cholesky(np.linalg.inv(H)).T
    w = w.copy()
    Q = np.zeros_like(w)
    for j in range(d_in):
        if j % g == 0:
            wg = w[:, j:j + g].copy()
        Q[:, j] = qgroup(wg, w[:, [j]], bits)[:, 0]
        err = (w[:, j] - Q[:, j]) / U[j, j]
        w[:, j + 1:] -= np.outer(err, U[j, j + 1:])
    return Q


print("inputs                 bits  RTN err%  AWQ-like err% (alpha)  GPTQ-like err%")
for label, rank, noise in (("correlated (rank 32)", 32, 0.2), ("weakly correlated", 128, 0.5)):
    Xcal, Xtest = inputs(1024, 20, rank, noise), inputs(4096, 21, rank, noise)
    Yt = Xtest @ Wl.T
    for bits in (4, 3):
        e_rtn = rel(Xtest @ rtn(Wl, bits).T, Yt)
        wa, a_best = awq_like(Wl, bits, Xcal)
        e_awq = rel(Xtest @ wa.T, Yt)
        e_gptq = rel(Xtest @ gptq_like(Wl, bits, Xcal).T, Yt)
        print(f"{label:<22} {bits:>4}  {100 * e_rtn:8.2f}  {100 * e_awq:8.2f} ({a_best:.2f})        {100 * e_gptq:8.2f}")
