import heapq
import numpy as np

# Synthetic discrete-event simulations of a model server, written for teaching.
# No real model or network is involved; every time is invented.

rng = np.random.default_rng(7)


def service_times(n, fixed, jitter):
    return fixed + rng.exponential(jitter, n)


def serve(arrivals, service, ready_at, slow_first=0, slow_extra=0.0):
    # FCFS queue shared by replicas; replica k can start work at ready_at[k].
    free = [(t, k) for k, t in enumerate(ready_at)]
    heapq.heapify(free)
    done_count = [0] * len(ready_at)
    finish = np.empty(len(arrivals))
    for i, (a, s) in enumerate(zip(arrivals, service)):
        t_free, k = heapq.heappop(free)
        start = max(a, t_free)
        if done_count[k] < slow_first:  # replica not warmed up yet
            s += slow_extra
        done_count[k] += 1
        finish[i] = start + s
        heapq.heappush(free, (finish[i], k))
    return finish


def ms(x):
    return 1000.0 * x


print("1) One replica, mean service 10 ms, Poisson arrivals (50,000 requests each)")
print("   load  p50 ms  p99 ms  mean W ms   L sampled  lambda*W")
mean_s = 0.010
for rho in [0.3, 0.5, 0.7, 0.8, 0.9, 0.95]:
    lam = rho / mean_s
    n = 50_000
    arr = np.cumsum(rng.exponential(1 / lam, n))
    svc = service_times(n, 0.008, 0.002)
    fin = serve(arr, svc, [0.0])
    w = fin - arr
    grid = np.arange(arr[0], fin[-1], 0.001)
    in_sys = np.searchsorted(arr, grid, "right") - np.searchsorted(np.sort(fin), grid, "right")
    lam_hat = n / (fin[-1] - arr[0])
    print(f"   {rho:4.2f}  {ms(np.percentile(w, 50)):6.1f}  {ms(np.percentile(w, 99)):6.1f}"
          f"  {ms(w.mean()):9.1f}  {in_sys.mean():10.2f}  {lam_hat * w.mean():8.2f}")

print("\n2) Traffic doubles at t = 60 s; each replica serves about 50 requests/s")


def arrivals_step():
    t, out = 0.0, []
    while t < 180.0:
        t += rng.exponential(1 / (120.0 if t < 60.0 else 240.0))
        out.append(t)
    return np.array(out[:-1])


arr = arrivals_step()
svc = service_times(len(arr), 0.015, 0.005)
window = arr >= 60.0
scenarios = [
    ("8 replicas all the time", [0.0] * 8, 0, 0.0, 8 * 180),
    ("4 + 4 added, ready 5 s after decision", [0.0] * 4 + [75.0] * 4, 0, 0.0, 4 * 180 + 4 * 110),
    ("4 + 4 added, cold start 60 s", [0.0] * 4 + [130.0] * 4, 0, 0.0, 4 * 180 + 4 * 110),
    ("4 + 4 added, ready 5 s, no warmup", [0.0] * 4 + [75.0] * 4, 20, 0.5, 4 * 180 + 4 * 110),
]
print("   scenario                                 p50 ms   p99 ms  max wait s  replica-s")
for name, ready, k, extra, cost in scenarios:
    w = serve(arr, svc, ready, k, extra) - arr
    print(f"   {name:39s} {ms(np.percentile(w[window], 50)):7.1f} {ms(np.percentile(w[window], 99)):8.1f}"
          f" {w.max():10.2f} {cost:10d}")
print("   (decision at t = 70 s: 10 s to notice the overload)")

print("\n3) Fan-out: a request waits for its slowest of n servers")
for p, n in [(0.01, 1), (0.01, 100), (0.0001, 2000)]:
    formula = 1 - (1 - p) ** n
    sim = (rng.random((20_000, n)) < p).any(axis=1).mean()
    print(f"   p = {p:<6} n = {n:4d}: P(request slow) formula {formula:.3f}, simulated {sim:.3f}")

print("\n4) Rolling out v2, which fails on 3% of requests (v1 fails on 1%)")


def z_score(e1, n1, e2, n2):
    p = (e1 + e2) / (n1 + n2)
    se = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return 0.0 if se == 0 else (e2 / n2 - e1 / n1) / se


def rollout(share, shadow, total=200_000, check_every=500):
    e1 = n1 = e2 = n2 = served_bad = 0
    for start in range(0, total, check_every):
        to_v2 = rng.random(check_every) < share
        fail_v1 = rng.random(check_every) < 0.01
        fail_v2 = rng.random(check_every) < 0.03
        if shadow:  # v2 sees a copy of every request; users only get v1
            n1 += check_every; e1 += fail_v1.sum()
            n2 += check_every; e2 += fail_v2.sum()
        else:
            n1 += (~to_v2).sum(); e1 += fail_v1[~to_v2].sum()
            n2 += to_v2.sum(); e2 += fail_v2[to_v2].sum()
            served_bad += fail_v2[to_v2].sum()
        if n2 >= 200 and z_score(e1, n1, e2, n2) > 3.0:
            return start + check_every, n2, served_bad
    return total, n2, served_bad


caught = {}
for name, share, shadow in [("canary 5%", 0.05, False), ("canary 1%", 0.01, False),
                            ("shadow (mirror all)", 1.0, True)]:
    reqs, n2, bad = rollout(share, shadow)
    caught[name] = reqs
    print(f"   {name:20s} caught after {reqs:6d} requests, v2 saw {n2:6d},"
          f" failed v2 answers sent to users {bad:4d}")
r = caught["canary 5%"]
print(f"   switching everyone to v2 for those {r} requests: about {0.03 * r:.0f} failures"
      f" instead of {0.01 * r:.0f}")
