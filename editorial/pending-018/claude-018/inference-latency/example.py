from statistics import NormalDist
import numpy as np

# Part 1 is an analytic latency model; part 2 simulates timing pitfalls.
# The model and the accelerator are hypothetical round numbers, not a product.

P = 7e9              # parameters
LAYERS, D = 32, 4096
BYTES = 2            # fp16 weights and cache
FLOPS = 300e12       # peak FLOP/s of the made-up accelerator
BW = 2.0e12          # memory bandwidth, bytes/s
MEM = 80e9           # device memory, bytes
KV = 2 * LAYERS * D * BYTES  # bytes of keys and values per token


def step_s(tokens, cached):
    math_s = 2 * P * tokens / FLOPS
    mem_s = (BYTES * P + KV * (cached + tokens)) / BW
    return max(math_s, mem_s), math_s >= mem_s


print("Part 1. Analytic model: 7B fp16, 300 TFLOP/s, 2.0 TB/s, 80 GB")
print(f"  KV cache per token: {KV / 2**20:.2f} MiB; ridge at {FLOPS / BW:.0f} tokens per step")
print("  prompt  prefill ms  bound")
for n in (128, 512, 2048, 8192):
    s, cb = step_s(n, 0)
    print(f"  {n:6d} {1000 * s:10.1f}  {'compute' if cb else 'memory'}")
print("  decode with 1024-token contexts")
print("  batch  step ms  tokens/s  memory GB  request ms (512 prompt, 256 out)")
for b in (1, 8, 32, 64, 128):
    s, cb = step_s(b, b * 1024)
    mem = BYTES * P + KV * b * (1024 + 1)
    first, _ = step_s(512, 0)
    fits = "" if mem <= MEM else "  does not fit"
    print(f"  {b:5d} {1000 * s:8.2f} {b / s:9.0f} {mem / 1e9:10.1f} {1000 * (first + 255 * s):9.0f}{fits}")

rng = np.random.default_rng(2026)


def service(n):
    base = 7.5 * rng.lognormal(0.0, 0.05, n)
    pause = rng.random(n) < 0.02
    return base + 40.0 * pause


print("\nPart 2. Measurement pitfalls on simulated timings (ms)")
calls = service(50)
calls[0] += 900.0
calls[1:5] += 20.0
print(f"  warm-up: mean of all 50 calls {calls.mean():.2f}, after dropping 10 {calls[10:].mean():.2f},"
      f" median of all {np.median(calls):.2f}")

launch, device = 0.02, service(100)
host = free = 0.0
no_sync = []
for d in device:
    start = host
    host += launch
    free = max(free, start) + d
    no_sync.append(host - start)
print(f"  no synchronisation: per-call timer {np.mean(no_sync):.3f}; synchronise once at the end"
      f" {free / 100:.2f} per call; true mean {device.mean():.2f}")

truth = service(1_000_000)
print("  tail of the true distribution: mean {:.2f}, p50 {:.2f}, p90 {:.2f}, p99 {:.2f}, p99.9 {:.2f}".format(
    truth.mean(), *np.percentile(truth, [50, 90, 99, 99.9])))
for n in (100, 1_000, 10_000, 100_000):
    est = [np.percentile(service(n), 99) for _ in range(200)]
    lo, hi = np.percentile(est, [5, 95])
    print(f"  p99 from {n:6d} samples: 90% of 200 repeats fall in [{lo:.2f}, {hi:.2f}]")
z = NormalDist().inv_cdf(0.005)
for tail in (0.90, 0.95, 0.99):
    margin = (1 - tail) / 20
    need = z * z * tail * (1 - tail) / margin ** 2
    print(f"  MLPerf query count for p{100 * tail:.0f} at 99% confidence: {need:,.0f}")

svc = service(200_000)
rate = 0.9 / svc.mean()
arrive = np.cumsum(rng.exponential(1 / rate, svc.size))
finish = np.empty_like(svc)
t = 0.0
for i, (a, s) in enumerate(zip(arrive, svc)):
    t = max(t, a) + s
    finish[i] = t
open_lat = finish - arrive
print(f"  closed loop (next query after the last returns): {1000 / svc.mean():.0f} q/s,"
      f" p50 {np.percentile(svc, 50):.2f}, p99 {np.percentile(svc, 99):.2f}")
print(f"  open loop (Poisson at 90% of that): {1000 * rate:.0f} q/s,"
      f" p50 {np.percentile(open_lat, 50):.2f}, p99 {np.percentile(open_lat, 99):.2f}")
