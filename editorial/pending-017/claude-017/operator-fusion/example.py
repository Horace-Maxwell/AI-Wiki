import numpy as np

# Synthetic teaching model of operator fusion. Nothing runs on a GPU: arrays
# in a dict stand for HBM, and every load or store from it is counted.


class HBM:
    def __init__(self):
        self.data, self.reads, self.writes, self.kernels = {}, 0, 0, 0

    def load(self, name, index=slice(None)):
        block = self.data[name][index]
        self.reads += block.size
        return block

    def store(self, name, index, block):
        self.data[name][index] = block
        self.writes += block.size

    def traffic(self):
        return self.reads + self.writes


def gelu(x):
    c = np.float32(np.sqrt(2.0 / np.pi))
    return np.float32(0.5) * x * (np.float32(1.0) + np.tanh(c * (x + np.float32(0.044715) * x * x * x)))


rng = np.random.default_rng(0)
R, C = 1024, 1024
x = rng.normal(size=(R, C)).astype(np.float32)
bias = rng.normal(size=C).astype(np.float32)
res = rng.normal(size=(R, C)).astype(np.float32)

# Part 1: y = gelu(x + bias) + res, as three kernels or as one.


def unfused():
    m = HBM()
    m.data.update(x=x, bias=bias, res=res)
    for name in ["t1", "t2", "y"]:
        m.data[name] = np.empty((R, C), np.float32)
    m.kernels += 1
    m.store("t1", slice(None), m.load("x") + m.load("bias"))
    m.kernels += 1
    m.store("t2", slice(None), gelu(m.load("t1")))
    m.kernels += 1
    m.store("y", slice(None), m.load("t2") + m.load("res"))
    return m


def fused(rows_per_tile=64, save_for_backward=False):
    m = HBM()
    m.data.update(x=x, bias=bias, res=res)
    m.data["y"] = np.empty((R, C), np.float32)
    if save_for_backward:
        m.data["t1"] = np.empty((R, C), np.float32)
    m.kernels += 1
    b = m.load("bias")
    for r in range(0, R, rows_per_tile):
        rows = slice(r, r + rows_per_tile)
        t1 = m.load("x", rows) + b
        if save_for_backward:
            m.store("t1", rows, t1)
        m.store("y", rows, gelu(t1) + m.load("res", rows))
    return m


u, f, ft = unfused(), fused(), fused(save_for_backward=True)
n = R * C
print(f"1) y = gelu(x + bias) + res on a {R} x {C} float32 tensor (n = {n})")
for label, m in [("unfused, 3 kernels", u), ("fused, 1 kernel", f),
                 ("fused, also saves t1", ft)]:
    print(f"   {label:22s} kernels {m.kernels}  elements moved {m.traffic():9d} "
          f"({m.traffic() * 4 / 1e6:6.2f} MB)  unfused/this {u.traffic() / m.traffic():.2f}")
print(f"   outputs bitwise equal: {np.array_equal(u.data['y'], f.data['y'])}")

# Part 2: fusing bias and ReLU into the epilogue of a matrix multiply.
M, K, N = 512, 256, 512
A = rng.integers(-2, 3, size=(M, K)).astype(np.float32)
W = rng.integers(-2, 3, size=(K, N)).astype(np.float32)
b2 = rng.integers(-2, 3, size=N).astype(np.float32)


def matmul_then_epilogue():
    m = HBM()
    m.data.update(A=A, W=W, b=b2)
    for name in ["Y0", "Y1", "Y"]:
        m.data[name] = np.empty((M, N), np.float32)
    m.kernels += 3
    m.store("Y0", slice(None), m.load("A") @ m.load("W"))
    m.store("Y1", slice(None), m.load("Y0") + m.load("b"))
    m.store("Y", slice(None), np.maximum(m.load("Y1"), np.float32(0)))
    return m


def matmul_with_epilogue(rows_per_tile=128):
    m = HBM()
    m.data.update(A=A, W=W, b=b2)
    m.data["Y"] = np.empty((M, N), np.float32)
    m.kernels += 1
    Wt, bt = m.load("W"), m.load("b")
    for r in range(0, M, rows_per_tile):
        rows = slice(r, r + rows_per_tile)
        acc = m.load("A", rows) @ Wt
        m.store("Y", rows, np.maximum(acc + bt, np.float32(0)))
    return m


e0, e1 = matmul_then_epilogue(), matmul_with_epilogue()
print(f"\n2) Y = relu(A W + b), A {M}x{K}, W {K}x{N} (inputs read once in both)")
print(f"   separate kernels: {e0.kernels} launches, {e0.traffic():8d} elements")
print(f"   fused epilogue:   {e1.kernels} launch,   {e1.traffic():8d} elements, "
      f"ratio {e0.traffic() / e1.traffic():.2f}, bitwise equal "
      f"{np.array_equal(e0.data['Y'], e1.data['Y'])}")

# Part 3: attention. Standard (S and P written to HBM) versus a tiled kernel
# with online softmax that keeps one block of scores on chip at a time.
Nq, d = 1024, 64
Q = rng.normal(size=(Nq, d)) / np.sqrt(d)
Kx = rng.normal(size=(Nq, d))
V = rng.normal(size=(Nq, d))


def standard_attention():
    m = HBM()
    m.data.update(Q=Q, K=Kx, V=V, S=np.empty((Nq, Nq)), P=np.empty((Nq, Nq)),
                  O=np.empty((Nq, d)))
    m.store("S", slice(None), m.load("Q") @ m.load("K").T)
    S = m.load("S")
    E = np.exp(S - S.max(axis=1, keepdims=True))
    m.store("P", slice(None), E / E.sum(axis=1, keepdims=True))
    m.store("O", slice(None), m.load("P") @ m.load("V"))
    return m


def tiled_attention(Br, Bc):
    m = HBM()
    m.data.update(Q=Q, K=Kx, V=V, O=np.zeros((Nq, d)), l=np.zeros(Nq),
                  m=np.full(Nq, -np.inf))
    for j in range(0, Nq, Bc):
        Kj, Vj = m.load("K", slice(j, j + Bc)), m.load("V", slice(j, j + Bc))
        for i in range(0, Nq, Br):
            rows = slice(i, i + Br)
            Qi, Oi = m.load("Q", rows), m.load("O", rows)
            li, mi = m.load("l", rows), m.load("m", rows)
            S = Qi @ Kj.T
            mt = S.max(axis=1)
            Pt = np.exp(S - mt[:, None])
            lt = Pt.sum(axis=1)
            mnew = np.maximum(mi, mt)
            lnew = np.exp(mi - mnew) * li + np.exp(mt - mnew) * lt
            Onew = ((li * np.exp(mi - mnew))[:, None] * Oi
                    + np.exp(mt - mnew)[:, None] * (Pt @ Vj)) / lnew[:, None]
            m.store("O", rows, Onew)
            m.store("l", rows, lnew)
            m.store("m", rows, mnew)
    return m


std = standard_attention()
print(f"\n3) Attention, N = {Nq}, d = {d} (float64), element accesses to HBM")
print(f"   standard (S, P in HBM): {std.traffic():8d}   extra storage {2 * Nq * Nq} (S and P)")
for Br, Bc in [(64, 64), (64, 128), (64, 256)]:
    t = tiled_attention(Br, Bc)
    err = np.abs(t.data["O"] - std.data["O"]).max()
    formula = 2 * Nq * d + (Nq // Bc) * (3 * Nq * d + 4 * Nq)
    print(f"   tiled Br={Br} Bc={Bc:3d}:   {t.traffic():8d}   formula {formula:8d}   "
          f"ratio {std.traffic() / t.traffic():.2f}   max|diff| < 1e-12: {err < 1e-12}")
print(f"   tiled extra storage {2 * Nq} (row max m and row sum l)")

# Part 4: which neighbours may share a kernel. A simplified reading of TVM's
# four operator categories, applied to a chain of operators.
KIND = {"conv2d": "complex-out-fusable", "bias_add": "injective", "relu": "injective",
        "scale": "injective", "sum": "reduction", "sort": "opaque",
        "exp": "injective", "mul": "injective"}


def fuse_chain(ops):
    groups = []
    for op in ops:
        kind = KIND[op]
        if groups and kind != "opaque":
            head = KIND[groups[-1][0]]
            last = KIND[groups[-1][-1]]
            open_group = last not in ("reduction", "opaque") and head != "opaque"
            if open_group and kind == "injective":
                groups[-1].append(op)
                continue
            if open_group and kind == "reduction" and head == "injective":
                groups[-1].append(op)
                continue
        groups.append([op])
    return groups


chain = ["conv2d", "bias_add", "relu", "scale", "sum", "sort", "exp", "mul"]
groups = fuse_chain(chain)
print(f"\n4) {len(chain)} operators -> {len(groups)} kernels: "
      + " | ".join("+".join(g) for g in groups))
