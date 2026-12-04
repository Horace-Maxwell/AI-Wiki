import copy

import numpy as np

# Part 1: a long job hit by random failures (synthetic; times in minutes).
# Work runs in segments of TAU minutes, each followed by a checkpoint that
# blocks training for C minutes. A failure destroys the segment in progress
# (including a checkpoint being written); the job then spends R minutes
# restarting and resumes from the last completed checkpoint.
M, C, R, WORK, RUNS = 180.0, 2.0, 10.0, 20000.0, 40


def simulate(tau, c, seed):
    rng = np.random.default_rng(seed)
    done = wall = lost = saving = 0.0
    while done < WORK:
        seg = min(tau, WORK - done)
        fail_at = rng.exponential(M)
        if fail_at < seg + c:
            wall += fail_at + R
            lost += min(fail_at, seg)
        else:
            wall += seg + c
            done += seg
            saving += c
    return wall, lost, saving


def first_order_waste(tau, c):
    return c / tau + (tau / 2 + R) / M


print("1) Interval sweep: M = 180 min between failures, C = 2 min, R = 10 min")
print("  tau  simulated waste  lost work  saving  first-order waste")
results = {}
for tau in (5, 10, 15, 20, 27, 35, 50, 80, 120):
    runs = [simulate(tau, C, seed) for seed in range(RUNS)]
    wall, lost, saving = np.mean(runs, axis=0)
    results[tau] = 1 - WORK / wall
    print(f"{tau:5d} {100 * results[tau]:12.1f}% {lost / 60:10.1f} h {saving / 60:6.1f} h"
          f" {100 * first_order_waste(tau, C):11.1f}%")
best = min(results, key=results.get)
print(f"best interval in the sweep: {best} min; sqrt(2*C*M) = {np.sqrt(2 * C * M):.1f} min")
print(f"no checkpoints: chance of 20000 failure-free minutes = exp(-WORK/M) = "
      f"{np.exp(-WORK / M):.1e}")

print()
print("2) Cheaper checkpoints (C = 0.2 min, e.g. a fast in-memory snapshot)")
for tau in (8.5, 27):
    runs = [simulate(tau, 0.2, seed) for seed in range(RUNS)]
    wall = np.mean([r[0] for r in runs])
    print(f"tau = {tau:4.1f} min: simulated waste {100 * (1 - WORK / wall):.1f}%, "
          f"first-order {100 * first_order_waste(tau, 0.2):.1f}%")
print(f"sqrt(2*C*M) = {np.sqrt(2 * 0.2 * M):.1f} min")

# Part 2: resuming a small training run from a checkpoint (synthetic data).
# SGD with momentum, a warmup-then-decay learning rate, a fresh shuffle each
# epoch and random input dropout: every piece of state matters.
rng0 = np.random.default_rng(1)
X = rng0.normal(size=(1000, 20))
y = X @ rng0.normal(size=20) + 0.1 * rng0.normal(size=1000)
BATCH, STEPS, CRASH = 32, 400, 230


def lr(step):
    return 0.05 * min(1.0, (step + 1) / 50) * 0.5 * (1 + np.cos(np.pi * step / STEPS))


def fresh_state(seed=0):
    rng = np.random.default_rng(seed)
    return {"w": np.zeros(20), "v": np.zeros(20), "step": 0,
            "perm": rng.permutation(1000), "pos": 0, "rng": rng}


def train(s, n_steps):
    for _ in range(n_steps):
        if s["pos"] + BATCH > 1000:
            s["perm"], s["pos"] = s["rng"].permutation(1000), 0
        idx = s["perm"][s["pos"]:s["pos"] + BATCH]
        s["pos"] += BATCH
        mask = s["rng"].random(20) > 0.1
        xb = X[idx] * mask / 0.9
        g = xb.T @ (xb @ s["w"] - y[idx]) / BATCH
        s["v"] = 0.9 * s["v"] + g
        s["w"] = s["w"] - lr(s["step"]) * s["v"]
        s["step"] += 1
    return s


def loss(w):
    return np.mean((X @ w - y) ** 2)


ref = train(fresh_state(), STEPS)["w"]
ckpt = copy.deepcopy(train(fresh_state(), CRASH))
print()
print(f"3) Crash at step {CRASH} of {STEPS}, then resume from the checkpoint")
print(f"uninterrupted run: final loss {loss(ref):.6f}")
variants = {
    "restore everything": lambda s: s,
    "momentum reset to zero": lambda s: {**s, "v": np.zeros(20)},
    "RNG re-seeded from scratch": lambda s: {**s, "rng": np.random.default_rng(0)},
    "data position lost (epoch restarts)": lambda s: {**s, "pos": 0},
    "step counter lost (schedule restarts)": lambda s: {**s, "step": 0},
}
for name, damage in variants.items():
    w = train(damage(copy.deepcopy(ckpt)), STEPS - CRASH)["w"]
    print(f"{name:38s} bit-identical {str(np.array_equal(w, ref)):5s} "
          f"max |w - ref| {np.abs(w - ref).max():.2e}  final loss {loss(w):.6f}")
