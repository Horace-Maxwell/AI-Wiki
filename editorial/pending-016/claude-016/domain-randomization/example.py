import numpy as np

# Synthetic domain-randomization toy (not a real robot). Scalar plant
#   x[t+1] = 1.2*x[t] + b*u[t-d] + w[t],  w ~ N(0, 0.05^2),  x[0] ~ U(-1, 1)
# Static policy u[t] = -k*x[t]. Episode: 60 steps. Step cost min(x^2 + 0.1*u^2, 25);
# |x| > 5 is a failure and every remaining step costs 25.
# Randomized parameters: actuator gain b and delay d (0 or 1 step).
A = 1.2
T = 60
GAINS = np.round(np.arange(0.0, 1.501, 0.01), 2)


def rollout(gains, b, d, n_ep, seed):
    gains = np.atleast_1d(np.asarray(gains, dtype=float))[:, None]
    rng = np.random.default_rng(seed)
    x0 = rng.uniform(-1.0, 1.0, n_ep)
    w = rng.normal(0.0, 0.05, (T, n_ep))
    x = np.repeat(x0[None, :], gains.shape[0], axis=0)
    u_prev = np.zeros_like(x)
    alive = np.ones_like(x, dtype=bool)
    cost = np.zeros_like(x)
    for t in range(T):
        u = -gains * x
        applied = u if d == 0 else u_prev
        cost += np.where(alive, np.minimum(x ** 2 + 0.1 * u ** 2, 25.0), 25.0)
        x = np.where(alive, A * x + b * applied + w[t], x)
        u_prev = u
        alive &= np.abs(x) <= 5.0
    per_step = cost / T
    return per_step, alive  # shapes (gains, episodes)


def train(b_values, d_values, n_ep=40, seed=11):
    total = np.zeros(GAINS.size)
    for b in b_values:
        for d in d_values:
            total += rollout(GAINS, b, d, n_ep, seed)[0].mean(axis=1)
    total /= len(b_values) * len(d_values)
    i = int(np.argmin(total))
    return GAINS[i], total[i]


def evaluate(k, b, d, n_ep=500, seed=12):
    c, alive = rollout([k], b, d, n_ep, seed)
    return c.mean(), 1.0 - alive.mean()


def stable(k, b, d):
    if d == 0:
        return abs(A - b * k) < 1.0
    return max(abs(np.roots([1.0, -A, b * k]))) < 1.0


REAL = (1.5, 1)  # the deployment plant, unknown to the trainer
rng = np.random.default_rng(99)
test_b = np.exp(rng.uniform(np.log(0.25), np.log(4.0), 2000))
test_d = rng.integers(0, 2, 2000)

print("1) Width sweep: b log-uniform in [1/w, w] (5 grid points), around nominal b = 1")
print("   w     delays   k     nominal cost  real cost  real fail  stable share of test family")
for w in (1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
    b_vals = np.exp(np.linspace(-np.log(w), np.log(w), 5)) if w > 1 else [1.0]
    for d_vals, tag in (((0,), "d=0   "), ((0, 1), "d=0,1 ")):
        k, _ = train(b_vals, d_vals)
        cn = evaluate(k, 1.0, 0)[0]
        cr, fr = evaluate(k, *REAL)
        share = np.mean([stable(k, b, d) for b, d in zip(test_b, test_d)])
        print(f"   {w:<5.1f} {tag}  {k:.2f}  {cn:.4f}        {cr:8.3f}   {fr:.3f}      {share:.3f}")

print("2) Feasibility: with d=1 a static gain is stable only if 0.2/b < k < 1/b")
for lo, hi in ((0.5, 2.0), (0.25, 4.0)):
    print(f"   b in [{lo}, {hi}]: need k > {0.2 / lo:.3f} and k < {1.0 / hi:.3f} -> "
          f"{'feasible' if 0.2 / lo < 1.0 / hi else 'no single static gain'}")

print("3) Automatic domain randomization on b (uniform U(bL, bH)), delays d in {0,1}")
# Boundary sampling: evaluate 20 episodes with b pinned at one bound; widen that bound by
# 0.05 if the success rate >= 0.9, narrow it by 0.05 if <= 0.6. Success: no failure and
# per-step cost < 0.06. After each update the gain is retrained on 3 points of the range.
bL, bH = 1.0, 1.0
k, _ = train([1.0], (0, 1))
rng_adr = np.random.default_rng(5)
log = []
for it in range(300):
    side = rng_adr.integers(0, 2)
    b_test = bL if side == 0 else bH
    d_test = int(rng_adr.integers(0, 2))
    c, alive = rollout([k], b_test, d_test, 20, 1000 + it)
    succ = np.mean(alive[0] & (c[0] < 0.06))
    if succ >= 0.9:
        if side == 0:
            bL = max(0.05, round(bL - 0.05, 2))
        else:
            bH = round(bH + 0.05, 2)
    elif succ <= 0.6:
        if side == 0:
            bL = min(round(bL + 0.05, 2), bH)
        else:
            bH = max(round(bH - 0.05, 2), bL)
    k, _ = train(np.linspace(bL, bH, 3), (0, 1), n_ep=20)
    if (it + 1) % 50 == 0:
        ent = np.log(bH - bL) if bH > bL else float("-inf")
        log.append((it + 1, bL, bH, k, ent))
for it, lo, hi, kk, ent in log:
    print(f"   iter {it:3d}: b range [{lo:.2f}, {hi:.2f}], k = {kk:.2f}, entropy log(bH-bL) = {ent:.3f} nats")
cr, fr = evaluate(k, *REAL)
print(f"   final gain on real plant (b=1.5, d=1): cost = {cr:.3f}, failure = {fr:.3f}, "
      f"real b inside final range: {bL <= 1.5 <= bH}")
