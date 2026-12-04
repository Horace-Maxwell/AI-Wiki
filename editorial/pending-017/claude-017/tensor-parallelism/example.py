import numpy as np


def gelu(x):
    return 0.5 * x * (1 + np.tanh(np.sqrt(2 / np.pi) * (x + 0.044715 * x**3)))


def gelu_grad(x):
    u = np.sqrt(2 / np.pi) * (x + 0.044715 * x**3)
    du = np.sqrt(2 / np.pi) * (1 + 3 * 0.044715 * x**2)
    return 0.5 * (1 + np.tanh(u)) + 0.5 * x * (1 - np.tanh(u) ** 2) * du


def softmax(z):
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


rng = np.random.default_rng(1909)
tokens, h, heads = 16, 64, 8
X = rng.standard_normal((tokens, h))
A = rng.standard_normal((h, 4 * h)) / np.sqrt(h)
B = rng.standard_normal((4 * h, h)) / np.sqrt(4 * h)
dZ = rng.standard_normal((tokens, h))

Z = gelu(X @ A) @ B
dX = ((dZ @ B.T) * gelu_grad(X @ A)) @ A.T

print("Part 1: MLP block, column-split A then row-split B")
for t in [1, 2, 4, 8]:
    cols = np.split(np.arange(4 * h), t)
    partial = [gelu(X @ A[:, c]) @ B[c, :] for c in cols]
    Z_tp = sum(partial)
    partial_dx = [((dZ @ B[c, :].T) * gelu_grad(X @ A[:, c])) @ A[:, c].T for c in cols]
    dX_tp = sum(partial_dx)
    print(f"t={t}: forward max |error| {np.abs(Z_tp - Z).max():.1e}, "
          f"backward dX max |error| {np.abs(dX_tp - dX).max():.1e}, "
          f"weights per device {A[:, cols[0]].size + B[cols[0], :].size}")

rows = np.split(np.arange(h), 2)
wrong = sum(gelu(X[:, r] @ A[r, :]) for r in rows) @ B
print(f"wrong split (row-split A, GeLU before the sum): max |error| {np.abs(wrong - Z).max():.2f}")

print()
print("Part 2: attention block, heads split across devices, output projection row-split")
Wq, Wk, Wv, Wo = (rng.standard_normal((h, h)) / np.sqrt(h) for _ in range(4))
dh = h // heads


def attention(cols):
    out = []
    for k in range(0, len(cols), dh):
        c = cols[k:k + dh]
        q, kk, v = X @ Wq[:, c], X @ Wk[:, c], X @ Wv[:, c]
        out.append(softmax(q @ kk.T / np.sqrt(dh)) @ v)
    return np.concatenate(out, axis=1) @ Wo[cols, :]


full = attention(np.arange(h))
for t in [2, 4, 8]:
    parts = [attention(c) for c in np.split(np.arange(h), t)]
    print(f"t={t}: heads per device {heads // t}, max |error| {np.abs(sum(parts) - full).max():.1e}")

print()
print("Part 3: cost per transformer layer as t grows (Megatron-style 8.3B configuration)")
b, s, h, a = 8, 1024, 3072, 32
flop_rate, intra_bw, inter_bw = 39e12, 300e9, 100e9 / 8
params = 12 * h * h
flops = 3 * (24 * b * s * h * h + 4 * b * s * s * h)
print(f"b={b}, s={s}, h={h}, a={a}; assumed {flop_rate / 1e12:.0f} TFLOP/s per GPU, "
      f"{intra_bw / 1e9:.0f} GB/s inside a server, {inter_bw / 1e9:.1f} GB/s per GPU between servers")
print("  t  params/GPU(M)  act/layer TP(MB)  act/layer TP+SP(MB)  comm/GPU(MB)  compute(ms)  comm in(ms)  comm out(ms)")
for t in [1, 2, 4, 8, 16, 32]:
    act_tp = s * b * h * (10 + 24 / t + 5 * a * s / (h * t))
    act_sp = s * b * h * (34 / t + 5 * a * s / (h * t))
    comm = 2 * 8 * b * s * h * (t - 1) / t
    compute = flops / t / flop_rate
    print(f"{t:3d}  {params / t / 1e6:12.1f}  {act_tp / 1e6:16.0f}  {act_sp / 1e6:19.0f}  {comm / 1e6:12.0f}"
          f"  {compute * 1e3:11.1f}  {comm / intra_bw * 1e3:11.2f}  {comm / inter_bw * 1e3:12.1f}")
pp = 2 * b * s * h
print(f"pipeline boundary, for comparison: {pp / 1e6:.0f} MB per micro-batch per direction, once per stage")
