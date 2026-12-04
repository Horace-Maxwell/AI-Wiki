import numpy as np

# Synthetic discrete-event simulations of request batching on one GPU.
# Service-time models, rates and limits are invented for illustration.


def batch_time_ms(b, rng):
    return (8.0 + 0.25 * b) * rng.lognormal(0.0, 0.05)


def simulate(rate, policy, n=20_000, seed=1):
    rng = np.random.default_rng(seed)
    arrivals = np.cumsum(rng.exponential(1000.0 / rate, n))
    done = np.empty(n)
    head, t = 0, 0.0
    cap = policy.get("max_bs", 1)
    caps, sizes, busy = [], [], 0.0
    while head < n:
        t = max(t, arrivals[head])
        if policy["kind"] == "fixed":
            last = min(head + cap, n) - 1
            t = max(t, arrivals[last])
        elif policy["kind"] == "delay":
            deadline = arrivals[head] + policy["max_delay_ms"]
            full_at = arrivals[min(head + cap, n) - 1]
            if np.searchsorted(arrivals, t, side="right") - head < cap:
                t = max(t, min(deadline, full_at))
        ready = np.searchsorted(arrivals, t, side="right")
        b = int(min(ready - head, cap))
        s = batch_time_ms(b, rng)
        t += s
        busy += s
        done[head:head + b] = t
        head += b
        sizes.append(b)
        if policy["kind"] == "aimd":
            caps.append(cap)
            if s > policy["slo_ms"]:
                cap = max(1, int(cap * 0.9))
            else:
                cap = min(cap + policy["step"], policy["hard_max"])
    lat = done - arrivals
    span = done[-1] - arrivals[0]
    thr = n / span * 1000.0
    extra = ""
    if caps:
        extra = f"  cap {np.mean(caps[len(caps) // 2:]):5.1f}"
    return (f"{thr:7.0f} req/s  p50 {np.percentile(lat, 50):8.1f} ms  "
            f"p99 {np.percentile(lat, 99):8.1f} ms  "
            f"batch {np.mean(sizes):4.1f}  busy {busy / span:4.0%}{extra}")


print("1. One model, batch time = 8 ms + 0.25 ms per request")
print(f"   capacity at batch 1: {1000 / 8.25:.0f} req/s, "
      f"at batch 48: {48 / (8 + 0.25 * 48) * 1000:.0f} req/s")
policies = [
    ("no batching", {"kind": "delay", "max_bs": 1, "max_delay_ms": 0.0}),
    ("wait for 32", {"kind": "fixed", "max_bs": 32}),
    ("max 32, no delay", {"kind": "delay", "max_bs": 32, "max_delay_ms": 0.0}),
    ("max 32, delay 5 ms", {"kind": "delay", "max_bs": 32, "max_delay_ms": 5.0}),
    ("AIMD, SLO 20 ms", {"kind": "aimd", "max_bs": 8, "step": 1,
                         "slo_ms": 20.0, "hard_max": 512}),
]
for rate in [100, 1000, 2000, 3000]:
    print(f"   arrival rate {rate} req/s")
    for name, pol in policies:
        if name == "no batching" and rate > 100:
            print(f"     {name:18s}  overloaded (rate above capacity)")
            continue
        print(f"     {name:18s} {simulate(rate, pol)}")
largest = max(b for b in range(1, 200) if 8.0 + 0.25 * b <= 20.0)
print(f"   largest batch whose noise-free time meets 20 ms: {largest}")


def generate(rate, mode, max_bs=32, n=3_000, seed=2):
    rng = np.random.default_rng(seed)
    arrivals = np.cumsum(rng.exponential(1000.0 / rate, n))
    out_len = rng.integers(1, 129, n)
    done = np.empty(n)
    t, head, steps, useful = 0.0, 0, 0, 0
    running = []
    while head < n or running:
        if not running:
            t = max(t, arrivals[head])
        if mode == "request":
            ready = int(np.searchsorted(arrivals, t, side="right"))
            batch = list(range(head, min(ready, head + max_bs)))
            head += len(batch)
            iters = int(out_len[batch].max())
            t += iters * (6.0 + 0.1 * len(batch))
            done[batch] = t
            steps += iters * len(batch)
            useful += int(out_len[batch].sum())
            continue
        while head < n and arrivals[head] <= t and len(running) < max_bs:
            running.append([head, int(out_len[head])])
            head += 1
        t += 6.0 + 0.1 * len(running)
        steps += len(running)
        useful += len(running)
        for r in running:
            r[1] -= 1
            if r[1] == 0:
                done[r[0]] = t
        running = [r for r in running if r[1] > 0]
    lat = done - arrivals
    thr = n / (done.max() - arrivals[0]) * 1000.0
    per_tok = np.median(lat / out_len)
    return (f"{thr:5.1f} req/s  p50 {np.percentile(lat, 50) / 1000:6.2f} s  "
            f"p99 {np.percentile(lat, 99) / 1000:6.2f} s  "
            f"median {per_tok:5.1f} ms/token  "
            f"wasted slots {1 - useful / steps:4.0%}")


print("2. Text generation, step time = 6 ms + 0.1 ms per running request")
print("   output length uniform on 1..128 tokens, max batch 32")
for rate in [10, 20, 40]:
    print(f"   arrival rate {rate} req/s")
    for mode, name in [("request", "request-level"),
                       ("iteration", "iteration-level")]:
        print(f"     {name:16s} {generate(rate, mode)}")
