import math
import numpy as np

# Synthetic rollout simulator written for teaching. No real cluster, model or
# traffic is involved; every rate and delay below is an invented round number.

TICK_S = 10                 # simulation step in seconds
RATE = 1000 / 6             # mean requests per tick (1000 per minute)
REPLICAS = 10               # serving replicas of the live version
READY = 12                  # ticks for a new replica to start (2 minutes)
HORIZON = 360               # ticks observed after the rollout starts (60 min)
P_OLD = 0.01                # failure rate of the live version
Z_ALARM = 4.0               # alarm when v2 failures exceed baseline by 4 s.e.
RUNS = 400


def plan(name):
    """Per tick: share of user traffic on v2, share of traffic dropped,
    whether v2 also sees a mirrored copy of all traffic, and extra replicas."""
    v2, drop, mirror, extra = [], [], [], []
    for t in range(HORIZON):
        if name == "recreate":
            v2.append(0.0 if t < READY else 1.0)
            drop.append(1.0 if t < READY else 0.0)
            mirror.append(False)
            extra.append(0)
        elif name == "rolling":  # batches of 2 replicas, surge 2, none unavailable
            ready = min(REPLICAS, 2 * (t // READY))
            v2.append(ready / REPLICAS)
            drop.append(0.0)
            mirror.append(False)
            extra.append(2 if ready < REPLICAS else 0)
        elif name == "blue-green":
            v2.append(0.0 if t < READY else 1.0)
            drop.append(0.0)
            mirror.append(False)
            extra.append(REPLICAS)
        elif name == "canary":  # 1% -> 5% -> 25% for 10 min each, then 100%
            s = t - READY
            w = 0.0 if s < 0 else 0.01 if s < 60 else 0.05 if s < 120 else 0.25 if s < 180 else 1.0
            v2.append(w)
            drop.append(0.0)
            mirror.append(False)
            extra.append(0 if s >= 180 else max(1, math.ceil(w * REPLICAS)))
        elif name == "shadow":
            v2.append(0.0)
            drop.append(0.0)
            mirror.append(t >= READY)
            extra.append(REPLICAS)
    return v2, drop, mirror, extra


def rollback_ticks(name, share):
    if name == "recreate":
        return READY                   # restart every old replica
    if name == "rolling":
        return READY * math.ceil(share * REPLICAS / 2)  # undo batch by batch
    if name == "shadow":
        return 0                       # users never saw v2
    return 1                           # flip the router weight


def run(name, p_new, rng):
    v2, drop, mirror, extra = plan(name)
    n2 = f2 = 0                        # v2 requests and failures observed
    harm = dropped = 0.0
    for t in range(HORIZON):
        req = rng.poisson(RATE)
        served = rng.binomial(req, v2[t])
        dropped += drop[t] * req
        fails = rng.binomial(served, p_new)
        harm += fails - P_OLD * served          # failures beyond the old rate
        seen = req if mirror[t] else served
        seen_f = rng.binomial(seen, p_new) if mirror[t] else fails
        n2 += seen
        f2 += seen_f
        if n2 >= 50:
            z = (f2 - n2 * P_OLD) / math.sqrt(n2 * P_OLD * (1 - P_OLD))
            if z > Z_ALARM:
                back = rollback_ticks(name, v2[t])
                for u in range(back):  # v2 keeps serving while rolling back
                    left = v2[t] * (1 - u / back) if name == "rolling" else v2[t]
                    r = rng.poisson(RATE)
                    if name == "recreate":
                        dropped += r
                        continue
                    s = rng.binomial(r, left)
                    harm += rng.binomial(s, p_new) - P_OLD * s
                return True, (t + 1) * TICK_S / 60, harm, dropped, back * TICK_S / 60, max(extra)
    return False, None, harm, dropped, 0.0, max(extra)


names = ["recreate", "rolling", "blue-green", "canary", "shadow"]
print("Faulty release: v2 fails 3% of requests, v1 fails 1%; 1000 requests/min")
print(f"{RUNS} runs each; alarm when v2 failures exceed the 1% baseline by z > {Z_ALARM}")
print("strategy     caught  detect min  excess failures  dropped  rollback min  extra replicas")
for i, name in enumerate(names):
    rng = np.random.default_rng(100 + i)
    res = [run(name, 0.03, rng) for _ in range(RUNS)]
    caught = [r for r in res if r[0]]
    det = np.mean([r[1] for r in caught])
    harm = np.mean([r[2] for r in res])
    drop = np.mean([r[3] for r in res])
    back = np.mean([r[4] for r in caught])
    print(f"{name:11s} {len(caught) / RUNS:6.0%} {det:11.1f} {harm:16.1f} {drop:8.0f} "
          f"{back:13.2f} {res[0][5]:9d} ({res[0][5] / REPLICAS:.0%})")

print()
print("Good release (v2 = v1 = 1%): share of runs rolled back by mistake in 60 min")
for i, name in enumerate(names):
    rng = np.random.default_rng(200 + i)
    false = sum(run(name, P_OLD, rng)[0] for _ in range(RUNS))
    print(f"  {name:11s} {false / RUNS:.1%}")

print()
print("A/B test running time relative to a 50/50 split, 1/(4p(1-p))")
for p in (0.5, 0.2, 0.1, 0.05, 0.01):
    print(f"  treatment share {p:4.0%}: x{1 / (4 * p * (1 - p)):.2f}")

print()
print("Kubernetes-style rolling update bounds, 25% surge and 25% unavailable")
for n in (4, 10, 40):
    surge = math.ceil(0.25 * n)
    unavail = math.floor(0.25 * n)
    print(f"  replicas {n:3d}: at least {n - unavail} available, at most {n + surge} pods")
