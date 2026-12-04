import numpy as np

# A deterministic, single-process simulation of FSDP-style training.
# W ranks are simulated in one process; collectives are plain numpy sums.


def flat_layout(numels, F):
    total = sum(numels)
    pad = (-total) % F
    return total, pad, (total + pad) // F


print("1) Flatten, concatenate, pad, chunk")
total, pad, chunk = flat_layout([4 * 3, 3], 16)
print(f"   4x3 weight + 3 bias on F = 16 ranks: {total} elements, "
      f"padding {pad}, {chunk} element(s) per rank")

W = 8
DIMS = [10] + [64] * 7 + [3]
L = len(DIMS) - 1
rng = np.random.default_rng(0)
layer_init = [np.concatenate([(rng.normal(size=(a, b)) / np.sqrt(a)).ravel(),
                              np.zeros(b)]) for a, b in zip(DIMS[:-1], DIMS[1:])]
SIZES = [len(p) for p in layer_init]
PSI = sum(SIZES)
X = rng.normal(size=(W * 8, DIMS[0]))
Y = np.tanh(X @ rng.normal(size=(DIMS[0], DIMS[-1])))
XS, YS = np.split(X, W), np.split(Y, W)
print(f"   MLP with {L} linear layers, {PSI} parameters; per-layer numels "
      f"{SIZES[0]}, {SIZES[1]} (x{L - 2}), {SIZES[-1]}")


def layer(i, flat):
    a, b = DIMS[i], DIMS[i + 1]
    return flat[:a * b].reshape(a, b), flat[a * b:a * b + b]


def forward(i, flat, h):
    Wm, b = layer(i, flat)
    z = h @ Wm + b
    return np.tanh(z) if i < L - 1 else z


def backward(i, flat, h_in, h_out, delta):
    Wm, _ = layer(i, flat)
    if i < L - 1:
        delta = delta * (1 - h_out ** 2)
    grad = np.concatenate([(h_in.T @ delta).ravel(), delta.sum(axis=0)])
    return grad, delta @ Wm.T


def adam(p, m, v, g, t, lr=1e-3, b1=0.9, b2=0.999, eps=1e-8):
    m[:] = b1 * m + (1 - b1) * g
    v[:] = b2 * v + (1 - b2) * g * g
    p -= lr * (m / (1 - b1 ** t)) / (np.sqrt(v / (1 - b2 ** t)) + eps)


def ddp_grad(p):
    grads = [[None] * L for _ in range(W)]
    for r in range(W):
        acts = [XS[r]]
        for i in range(L):
            acts.append(forward(i, p[i], acts[-1]))
        delta = 2 * (acts[-1] - YS[r]) / acts[-1].size
        for i in reversed(range(L)):
            grads[r][i], delta = backward(i, p[i], acts[i], acts[i + 1], delta)
    out = []
    for i in range(L):
        total = np.zeros(SIZES[i])
        for r in range(W):
            total += grads[r][i]
        out.append(total / W)
    return out


def ddp(steps=5):
    p = [x.copy() for x in layer_init]
    m = [np.zeros_like(x) for x in p]
    v = [np.zeros_like(x) for x in p]
    for t in range(1, steps + 1):
        for i, g in enumerate(ddp_grad(p)):
            adam(p[i], m[i], v[i], g, t)
    return np.concatenate(p)


class Tracker:
    def __init__(self, base):
        self.live = self.peak = base

    def alloc(self, n):
        self.live += n
        self.peak = max(self.peak, self.live)

    def free(self, n):
        self.live -= n


def fsdp(units, F=W, reshard=True, prefetch="pre", steps=5):
    R = W // F
    groups = [list(range(k * F, (k + 1) * F)) for k in range(R)]
    lay = [flat_layout([SIZES[i] for i in u], F) for u in units]
    full = [np.concatenate([layer_init[i] for i in u] + [np.zeros(pad)])
            for u, (_, pad, _) in zip(units, lay)]
    shard = [[f[j * c:(j + 1) * c].copy() for j in range(F)]
             for f, (_, _, c) in zip(full, lay)]
    m = [[np.zeros(c) for _ in range(F)] for (_, _, c) in lay]
    v = [[np.zeros(c) for _ in range(F)] for (_, _, c) in lay]
    sharded_numel = sum(c for (_, _, c) in lay)
    sent, calls, cross = 0.0, 0, 0.0
    for t in range(1, steps + 1):
        mem = Tracker(4 * sharded_numel)
        live = {}

        def gather(k):
            nonlocal sent, calls
            if k in live:
                return
            live[k] = np.concatenate(shard[k])
            mem.alloc(len(live[k]))
            sent += (F - 1) / F * len(live[k])
            calls += 1

        def release(k):
            if k in live:
                mem.free(len(live.pop(k)))

        acts = [[XS[r]] for r in range(W)]
        fwd_param_peak = 0
        for k, u in enumerate(units):
            gather(k)
            fwd_param_peak = max(fwd_param_peak, mem.live - 3 * sharded_numel)
            offsets = np.cumsum([0] + [SIZES[i] for i in u])
            for r in range(W):
                for j, i in enumerate(u):
                    acts[r].append(forward(i, live[k][offsets[j]:offsets[j + 1]],
                                           acts[r][-1]))
            if reshard:
                release(k)
        deltas = [2 * (acts[r][-1] - YS[r]) / acts[r][-1].size for r in range(W)]
        for k in reversed(range(len(units))):
            u = units[k]
            gather(k)
            if prefetch == "pre" and k > 0:
                gather(k - 1)
            mem.alloc(len(live[k]))
            offsets = np.cumsum([0] + [SIZES[i] for i in u])
            local = []
            for r in range(W):
                g_parts = [None] * len(u)
                for j in reversed(range(len(u))):
                    i = u[j]
                    g_parts[j], deltas[r] = backward(
                        i, live[k][offsets[j]:offsets[j + 1]],
                        acts[r][i], acts[r][i + 1], deltas[r])
                local.append(np.concatenate(g_parts + [np.zeros(lay[k][1])]))
            if prefetch == "post":
                release(k)
                if k > 0:
                    gather(k - 1)
            c = lay[k][2]
            reduced = []
            for j in range(F):
                total = np.zeros(c)
                for grp in groups:
                    part = np.zeros(c)
                    for r in grp:
                        part += local[r][j * c:(j + 1) * c]
                    total += part
                reduced.append(total / W)
            sent += (F - 1) / F * len(local[0]) + 2 * (R - 1) / R * c
            cross += 2 * (R - 1) / R * c
            calls += 1 + (R > 1)
            mem.free(len(local[0]))
            release(k)
            for j in range(F):
                adam(shard[k][j], m[k][j], v[k][j], reduced[j], t)
    params = np.concatenate([np.concatenate(shard[k])[:lay[k][0]]
                             for k in range(len(units))])
    return params, mem.peak, sent / steps, calls // steps, fwd_param_peak, lay, cross / steps


p_ddp = ddp()
ddp_bytes = 4 * PSI * 8
print(f"\n2) {W} ranks, 8 examples each, 5 Adam steps; float64 states, "
      f"so 4 states x 8 bytes per parameter")
print(f"   DDP: peak {ddp_bytes} bytes/rank (params, grads, 2 Adam states), "
      f"all-reduce sends {2 * (W - 1) / W:.3f} x PSI per rank per step, "
      f"{L} collectives")
per_layer = [[i] for i in range(L)]
configs = [
    ("FULL_SHARD, per-layer, BACKWARD_PRE", per_layer, W, True, "pre"),
    ("FULL_SHARD, per-layer, BACKWARD_POST", per_layer, W, True, "post"),
    ("FULL_SHARD, per-layer, no prefetch", per_layer, W, True, None),
    ("FULL_SHARD, one unit for the model", [list(range(L))], W, True, "pre"),
    ("SHARD_GRAD_OP, per-layer, BACKWARD_PRE", per_layer, W, False, "pre"),
    ("HYBRID_SHARD F=4, per-layer, BACKWARD_PRE", per_layer, 4, True, "pre"),
]
print("   strategy                                    max|p-p_ddp|  peak bytes  "
      "vs DDP  sent/PSI  vs DDP  collectives")
results = {}
for name, units, F, reshard, pf in configs:
    p, peak, sent, calls, fpp, lay, cross = fsdp(units, F, reshard, pf)
    results[name] = (fpp, lay, F, cross)
    print(f"   {name:42s} {np.abs(p - p_ddp).max():12.1e} {peak * 8:11d} "
          f"{peak * 8 / ddp_bytes:7.3f} {sent / PSI:9.3f} "
          f"{sent / (2 * (W - 1) / W * PSI):7.2f} {calls:8d}")

cross = results["HYBRID_SHARD F=4, per-layer, BACKWARD_PRE"][3]
print(f"   HYBRID_SHARD: {cross / PSI:.3f} x PSI of that crosses replication groups "
      f"(all-reduce of gradient shards); the rest stays inside a sharding group")
fpp, lay, F, _ = results["FULL_SHARD, per-layer, BACKWARD_PRE"]
share = sum(c for (_, _, c) in lay)
print(f"\n3) Forward parameter peak, per-layer FULL_SHARD: {fpp} elements; "
      f"sum(psi_i/F) + max(psi_i) = {share} + {max(SIZES)} = {share + max(SIZES)}; "
      f"unsharded model = {PSI}")
print("   padding per unit:", [pad for (_, pad, _) in lay],
      "(at most F - 1 =", F - 1, "each)")

print("\n4) Global-norm gradient clipping when each rank holds a gradient shard")
g = np.concatenate(ddp_grad(layer_init))
max_norm = 0.5 * np.linalg.norm(g)
clipped = g * max_norm / np.linalg.norm(g)
pad = (-PSI) % W
shards = np.split(np.concatenate([g, np.zeros(pad)]), W)
total_sq = sum(float(s @ s) for s in shards)
right = np.concatenate([s * max_norm / np.sqrt(total_sq) for s in shards])[:PSI]
wrong = np.concatenate([s * min(1.0, max_norm / np.linalg.norm(s))
                        for s in shards])[:PSI]
print(f"   full-gradient norm {np.linalg.norm(g):.4f}, max_norm {max_norm:.4f}")
print(f"   norm from summed shard squares: max|diff| vs DDP clip = "
      f"{np.abs(right - clipped).max():.1e}")
print(f"   each shard clipped by its own norm: max|diff| = "
      f"{np.abs(wrong - clipped).max():.1e}, resulting norm "
      f"{np.linalg.norm(wrong):.4f}")
