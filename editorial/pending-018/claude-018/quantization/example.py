import numpy as np

rng = np.random.default_rng(0)


def quant_sym(x, bits, axis=None):
    """Symmetric signed quantizer: x ~ s * q with q in [-(2^(b-1)-1), 2^(b-1)-1]."""
    qmax = 2 ** (bits - 1) - 1
    amax = np.max(np.abs(x), axis=axis, keepdims=axis is not None)
    s = amax / qmax
    q = np.clip(np.round(x / s), -qmax, qmax)
    return q, s


def quant_asym(x, bits):
    """Asymmetric (affine) quantizer: x ~ s * (q - z) with q in [0, 2^b - 1]."""
    qmax = 2 ** bits - 1
    lo, hi = min(x.min(), 0.0), max(x.max(), 0.0)
    s = (hi - lo) / qmax
    z = int(np.round(-lo / s))
    q = np.clip(np.round(x / s) + z, 0, qmax)
    return q, s, z


def rel(a, b):
    return np.linalg.norm(a - b) / np.linalg.norm(b)


# 1. A weight matrix whose rows (output channels) have very different ranges.
out_dim, in_dim = 64, 128
row_scale = 10 ** rng.uniform(-1, 1, size=(out_dim, 1))
W = rng.normal(0, 0.02, size=(out_dim, in_dim)) * row_scale
X = rng.normal(0, 1, size=(256, in_dim))
Y = X @ W.T
ranges = np.max(np.abs(W), axis=1)
print(f"largest/smallest row range: {ranges.max() / ranges.min():.0f}x")

print("bits  granularity  weight_err%  output_err%")
for bits in (8, 4, 3):
    q, s = quant_sym(W, bits)
    Wt = q * s
    q, s = quant_sym(W, bits, axis=1)
    Wc = q * s
    Wg3 = W.reshape(out_dim, in_dim // 32, 32)
    q, s = quant_sym(Wg3, bits, axis=2)
    Wg = (q * s).reshape(out_dim, in_dim)
    for name, Wq in (("per-tensor", Wt), ("per-channel", Wc), ("per-group32", Wg)):
        print(f"{bits:>4}  {name:<11}  {100 * rel(Wq, W):10.2f}  {100 * rel(X @ Wq.T, Y):10.2f}")

# 2. Symmetric vs asymmetric for GELU-like outputs (small negative part, long positive tail).
g = rng.normal(0, 1, size=10000)
a = g / (1 + np.exp(-1.702 * g))
print(f"GELU-like range: [{a.min():.3f}, {a.max():.3f}]")
for bits in (8, 4):
    q, s = quant_sym(a, bits)
    e_sym = rel(q * s, a)
    q, s, z = quant_asym(a, bits)
    e_asym = rel(s * (q - z), a)
    print(f"GELU-like {bits}-bit: symmetric err {100 * e_sym:.2f}%, asymmetric err {100 * e_asym:.2f}% (z={z})")

# 3. Integer-only matrix multiplication (uint8 weights and activations, int32 accumulator).
N = 64
r1 = rng.normal(0.1, 0.5, size=(16, N))
r2 = np.maximum(rng.normal(0.3, 1.0, size=(N, 8)), 0)
q1, S1, Z1 = quant_asym(r1, 8)
q2, S2, Z2 = quant_asym(r2, 8)
q1, q2 = q1.astype(np.int64), q2.astype(np.int64)
direct = (q1 - Z1) @ (q2 - Z2)
a2 = q2.sum(axis=0)
a1 = q1.sum(axis=1, keepdims=True)
acc = N * Z1 * Z2 - Z1 * a2 - Z2 * a1 + q1 @ q2
print("int32 accumulator equals zero-point expansion:", bool(np.array_equal(acc, direct)))
print(f"largest |accumulator|: {np.abs(acc).max()} (int32 limit {2**31 - 1})")
deq = (S1 * (q1 - Z1)) @ (S2 * (q2 - Z2))
print(f"max |S1*S2*acc - dequantized product|: {np.abs(S1 * S2 * acc - deq).max():.1e}")
r3 = r1 @ r2
print(f"error of the integer product vs float product: {100 * rel(S1 * S2 * acc, r3):.2f}%")

_, S3, Z3 = quant_asym(r3, 8)
M = S1 * S2 / S3
M0, e = np.frexp(M)
n = -int(e)
M0_int = int(np.round(M0 * 2**31))
shift = 31 + n
q3_int = Z3 + ((acc * M0_int + (1 << (shift - 1))) >> shift)
q3_int = np.clip(q3_int, 0, 255)
q3_float = np.clip(Z3 + np.round(M * acc), 0, 255)
print(f"M = {M:.6f} = 2^-{n} * {M0:.6f}; M0 as int32 = {M0_int}")
print(f"fixed-point vs float requantization: {int(np.sum(q3_int != q3_float))} of {q3_int.size} outputs differ, max diff {int(np.abs(q3_int - q3_float).max())}")
print(f"final uint8 output error vs float product: {100 * rel(S3 * (q3_int - Z3), r3):.2f}%")

# 4. Storage for a 7-billion-parameter model.
P = 7e9
for name, bits in (("fp32", 32), ("fp16", 16), ("int8", 8), ("int4", 4), ("int4 + fp16 scale per 128", 4 + 16 / 128)):
    print(f"{name:<26} {bits:6.3f} bits/weight  {P * bits / 8 / 1e9:6.2f} GB")
