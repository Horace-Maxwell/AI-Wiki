import numpy as np

# Synthetic, illustrative numbers only; not measurements of real hardware.
T_F, T_B = 1.0, 2.0          # one-device forward and backward time per step (s)
GRAD = 0.03                  # gradient bytes / link bandwidth (s)
LAT = 2e-5                   # per-message latency (s)


def ring_allreduce(k):
    if k == 1:
        return 0.0
    return 2 * (k - 1) / k * GRAD + 2 * (k - 1) * LAT


def step_time(k, overlap):
    comm = ring_allreduce(k)
    if overlap:
        return T_F / k + max(T_B / k, comm)
    return (T_F + T_B) / k + comm


print("1) Synchronous data parallelism: compute vs communication")
print("   K   allreduce  speedup(no overlap) eff   speedup(overlap) eff")
for k in [1, 8, 64, 512]:
    s0 = (T_F + T_B) / step_time(k, False)
    s1 = (T_F + T_B) / step_time(k, True)
    print(f"{k:4d}  {ring_allreduce(k):8.4f}  {s0:9.1f}        {s0 / k:5.2f}"
          f"  {s1:9.1f}        {s1 / k:5.2f}")

print("\n2) Stragglers: a synchronous step waits for the slowest worker")
rng = np.random.default_rng(0)
for k in [8, 64, 512]:
    work = 1.0 + rng.exponential(0.1, size=(2000, k))
    print(f"K={k:3d}: mean worker time {work.mean():.3f}, "
          f"mean synchronous step {work.max(axis=1).mean():.3f}")
work = 1.0 + rng.exponential(0.1, size=(2000, 64))
work[:, 0] *= 1.5
print(f"K= 64 with one worker 1.5x slower: step {work.max(axis=1).mean():.3f}")

print("\n3) Asynchronous updates with stale gradients (least squares)")
rng = np.random.default_rng(1)
n, d = 2000, 20
X = rng.normal(size=(n, d)) * np.linspace(0.3, 1.5, d)
w_true = rng.normal(size=d)
y = X @ w_true + 0.1 * rng.normal(size=n)
w_opt = np.linalg.lstsq(X, y, rcond=None)[0]
f_opt = 0.5 * np.mean((X @ w_opt - y) ** 2)


def run_async(tau, lr=0.02, batch=32, max_updates=20000):
    r = np.random.default_rng(2)
    history = [np.zeros(d)]
    for t in range(max_updates):
        w_old = history[max(0, len(history) - 1 - tau)]
        idx = r.integers(0, n, batch)
        g = X[idx].T @ (X[idx] @ w_old - y[idx]) / batch
        w = history[-1] - lr * g
        history.append(w)
        if len(history) > tau + 1:
            history.pop(0)
        if (t + 1) % 10 == 0:
            gap = 0.5 * np.mean((X @ w - y) ** 2) - f_opt
            if not np.isfinite(gap) or gap > 1e6:
                return None
            if gap < 0.01:
                return t + 1
    return max_updates


for tau in [0, 8, 32, 64, 128]:
    u = run_async(tau)
    lr_safe = 0.02 * min(1.0, 16 / tau) if tau else 0.02
    v = run_async(tau, lr=lr_safe)
    a = "diverged" if u is None else f"{u} updates"
    print(f"staleness {tau:3d}: lr 0.02 -> {a:9s} | lr {lr_safe:.4f} -> {v} updates")

print("\n4) Combining axes: n = p * t * d GPUs, bubble = (p - 1) / m")
n_gpu, t, B, b = 512, 8, 1024, 1
for p in [1, 2, 4, 8, 16, 32, 64]:
    dp = n_gpu // (t * p)
    m = B // (b * dp)
    print(f"p={p:2d} t={t} d={dp:2d}: model share/GPU 1/{t * p:<3d} "
          f"microbatches m={m:4d} bubble={(p - 1) / m:.3f}")
