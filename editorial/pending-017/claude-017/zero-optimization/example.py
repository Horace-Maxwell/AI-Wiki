import numpy as np

# Part 1: the ZeRO-DP memory formulas (bytes of model states per device).
# Mixed-precision Adam: fp16 params (2 bytes), fp16 grads (2 bytes) and
# K = 12 bytes of fp32 optimizer state (master params, momentum, variance).
K = 12


def per_device_bytes(psi, nd, stage):
    if stage == 0:
        return (2 + 2 + K) * psi
    if stage == 1:
        return 2 * psi + 2 * psi + K * psi / nd
    if stage == 2:
        return 2 * psi + (2 + K) * psi / nd
    return (2 + 2 + K) * psi / nd


print("1) Model-state memory per device (GB = 1e9 bytes)")
print("   7.5B parameters:")
print("     Nd   baseline    P_os  P_os+g  P_os+g+p")
for nd in [1, 4, 16, 64, 256, 1024]:
    row = [per_device_bytes(7.5e9, nd, s) / 1e9 for s in range(4)]
    print(f"   {nd:4d} {row[0]:10.2f} {row[1]:7.2f} {row[2]:7.2f} {row[3]:9.3f}")
for psi, nd in [(128e9, 64), (1e12, 1024)]:
    row = [per_device_bytes(psi, nd, s) / 1e9 for s in range(1, 4)]
    print(f"   {psi / 1e9:6.0f}B on {nd:4d} devices: P_os {row[0]:.1f}, "
          f"P_os+g {row[1]:.1f}, P_os+g+p {row[2]:.1f}")
print(f"   1.5B GPT-2, no partitioning: {per_device_bytes(1.5e9, 1, 0) / 1e9:.0f} GB "
      f"of model states vs {2 * 1.5e9 / 1e9:.0f} GB of fp16 weights")
print("   Largest model whose states fit in 32 GB with Nd = 64:")
for s, name in enumerate(["baseline", "P_os", "P_os+g", "P_os+g+p"]):
    psi_max = 32e9 / per_device_bytes(1.0, 64, s)
    print(f"     {name:9s} {psi_max / 1e9:6.1f}B parameters")

# Part 2: simulate Nd = 4 devices in one process and train a tiny MLP with
# mixed-precision Adam under the baseline and the three ZeRO stages.
N = 4
D_IN, H = 8, 16
PSI = D_IN * H + H + H
rng = np.random.default_rng(0)
X = rng.normal(size=(N * 32, D_IN))
y = np.sin(X[:, :2].sum(axis=1)) + 0.1 * rng.normal(size=N * 32)
X_parts = np.split(X, N)
y_parts = np.split(y, N)
p_init = (0.3 * rng.normal(size=PSI)).astype(np.float32)
SL = [slice(r * PSI // N, (r + 1) * PSI // N) for r in range(N)]


def loss_and_grad(p16, Xr, yr):
    p = p16.astype(np.float32).astype(np.float64)
    W1 = p[:D_IN * H].reshape(D_IN, H)
    b1 = p[D_IN * H:D_IN * H + H]
    w2 = p[D_IN * H + H:]
    h = np.tanh(Xr @ W1 + b1)
    err = h @ w2 - yr
    d_out = 2 * err / len(yr)
    dh = np.outer(d_out, w2) * (1 - h ** 2)
    g = np.concatenate([(Xr.T @ dh).ravel(), dh.sum(axis=0), h.T @ d_out])
    return np.mean(err ** 2), g.astype(np.float16)


def adam(p32, m, v, g16, t, lr=0.01, b1=0.9, b2=0.999, eps=1e-8):
    g = g16.astype(np.float32)
    m[:] = b1 * m + (1 - b1) * g
    v[:] = b2 * v + (1 - b2) * g * g
    p32 -= lr * (m / (1 - b1 ** t)) / (np.sqrt(v / (1 - b2 ** t)) + eps)


class Net:
    def __init__(self):
        self.sent = 0.0

    def reduce_sum(self, bufs):
        total = np.zeros(PSI, np.float32)
        for b in bufs:
            total += b.astype(np.float32)
        return total / N

    def all_reduce_mean(self, bufs):
        self.sent += 2 * (N - 1) / N * PSI
        return self.reduce_sum(bufs)

    def reduce_scatter_mean(self, bufs):
        self.sent += (N - 1) / N * PSI
        mean = self.reduce_sum(bufs)
        return [mean[SL[r]] for r in range(N)]

    def all_gather(self, shards):
        self.sent += (N - 1) / N * PSI
        return np.concatenate(shards)


def train(stage, steps=30):
    net = Net()
    devs = []
    for r in range(N):
        full = stage == 0
        sl = slice(None) if full else SL[r]
        dev = {"p32": p_init[sl].copy(),
               "m": np.zeros(PSI if full else PSI // N, np.float32),
               "v": np.zeros(PSI if full else PSI // N, np.float32)}
        dev["p16"] = p_init.astype(np.float16) if stage < 3 else dev["p32"].astype(np.float16)
        dev["g16"] = np.zeros(PSI if stage < 2 else PSI // N, np.float16)
        devs.append(dev)
    persistent = sum(a.nbytes for a in devs[0].values())
    losses = []
    for t in range(1, steps + 1):
        if stage == 3:
            p_fwd = net.all_gather([d["p16"] for d in devs])
            p_bwd = net.all_gather([d["p16"] for d in devs])
            assert np.array_equal(p_fwd, p_bwd)
        out = []
        for r, d in enumerate(devs):
            p16 = p_bwd if stage == 3 else d["p16"]
            out.append(loss_and_grad(p16, X_parts[r], y_parts[r]))
        losses.append(np.mean([o[0] for o in out]))
        local = [o[1] for o in out]
        if stage == 0:
            g = net.all_reduce_mean(local).astype(np.float16)
            for d in devs:
                d["g16"][:] = g
                adam(d["p32"], d["m"], d["v"], d["g16"], t)
                d["p16"] = d["p32"].astype(np.float16)
            continue
        shards = net.reduce_scatter_mean(local)
        for r, d in enumerate(devs):
            if stage == 1:
                d["g16"][SL[r]] = shards[r]
                adam(d["p32"], d["m"], d["v"], d["g16"][SL[r]], t)
            else:
                d["g16"][:] = shards[r]
                adam(d["p32"], d["m"], d["v"], d["g16"], t)
        if stage < 3:
            full16 = net.all_gather([d["p32"].astype(np.float16) for d in devs])
            for d in devs:
                d["p16"] = full16
        else:
            for d in devs:
                d["p16"] = d["p32"].astype(np.float16)
    if stage == 0:
        final = devs[0]["p32"]
    else:
        final = np.concatenate([d["p32"] for d in devs])
    return final, persistent, net.sent / steps, losses


print(f"\n2) Simulated training: {N} devices, MLP with {PSI} parameters, "
      f"mixed-precision Adam, 30 steps")
base, base_bytes, base_sent, base_loss = train(0)
print(f"   loss {base_loss[0]:.4f} -> {base_loss[-1]:.4f} (baseline data parallelism)")
print("   stage       bytes/device  formula   max|p - p_baseline|  "
      "sent/device/step  ratio")
names = ["baseline", "P_os", "P_os+g", "P_os+g+p"]
for s in range(4):
    p, nbytes, sent, _ = train(s)
    formula = per_device_bytes(PSI, N, s)
    print(f"   {names[s]:9s} {nbytes:10d} {formula:10.0f} {np.abs(p - base).max():17.1e}"
          f" {sent:15.0f} {sent / base_sent:8.2f}")
print(f"   (one ring all-reduce of {PSI} elements sends "
      f"{2 * (N - 1) / N * PSI:.0f} per device)")
