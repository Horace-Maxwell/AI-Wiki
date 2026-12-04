# Observability for a deployed model: prediction logs, slices, traces and sampling.
# Everything is synthetic; no real service, model or user data is involved.
import hashlib
import itertools
import numpy as np

rng = np.random.default_rng(7)
N = 40000
COUNTRIES, DEVICES, APPS = ["BR", "DE", "IN", "JP", "US"], ["android", "ios", "web"], ["4.1", "4.2"]
country = rng.choice(COUNTRIES, N, p=[0.15, 0.15, 0.25, 0.1, 0.35])
device = rng.choice(DEVICES, N, p=[0.45, 0.35, 0.2])
app = rng.choice(APPS, N, p=[0.95, 0.05])
version = np.where(rng.uniform(0, 1, N) < 0.5, "v7", "v8")
amount = rng.lognormal(3.5, 1.0, N)  # purchase amount in dollars
history = rng.normal(0, 1, N)
y = rng.uniform(0, 1, N) < 1 / (1 + np.exp(-(-1.0 + 0.9 * (np.log(amount) - 3.5) + 1.2 * history)))
bug = (device == "android") & (app == "4.2")  # this client release sends cents instead of dollars
logged_amount = np.where(bug, amount * 100, amount)
score = 1 / (1 + np.exp(-(-1.0 + 0.9 * (np.log(logged_amount) - 3.5) + 1.2 * history)))
score_clean = 1 / (1 + np.exp(-(-1.0 + 0.9 * (np.log(amount) - 3.5) + 1.2 * history)))
pred = score > 0.5
correct = pred == y

print("1. Prediction log: %d rows of model version, context, features and score; labels joined later" % N)
print("   overall accuracy %.3f; the same day without the bug would give %.3f"
      % (correct.mean(), np.mean((score_clean > 0.5) == y)))
for v in ["v7", "v8"]:
    print("   model %s: accuracy %.3f on %d rows" % (v, correct[version == v].mean(), np.sum(version == v)))

cols = {"country": country, "device": device, "app": app, "model": version}
rows = []
for k in [1, 2]:
    for names in itertools.combinations(cols, k):
        for values in itertools.product(*[np.unique(cols[c]) for c in names]):
            mask = np.ones(N, bool)
            for c, v in zip(names, values):
                mask &= cols[c] == v
            n = mask.sum()
            if n < 200:
                continue
            acc, rest = correct[mask].mean(), correct[~mask].mean()
            se = np.sqrt(acc * (1 - acc) / n + rest * (1 - rest) / (N - n))
            rows.append(((rest - acc) / se, " & ".join("%s=%s" % cv for cv in zip(names, values)), n, acc))
rows.sort(reverse=True)
print()
print("2. Slice search over %d slices (single columns and pairs, at least 200 rows)" % len(rows))
for z, name, n, acc in rows[:4]:
    print("   %-28s rows %5d  accuracy %.3f  z = %5.1f" % (name, n, acc, z))
print("   median logged amount: slice %.0f, everyone else %.0f"
      % (np.median(logged_amount[bug]), np.median(logged_amount[~bug])))

print()
print("3. Traces: gateway -> feature store -> model server -> post-processing (times in ms)")
T = 20000
steps = {"gateway": rng.lognormal(np.log(3), 0.2, T),
         "feature store": rng.lognormal(np.log(6), 0.3, T),
         "model server": rng.lognormal(np.log(18), 0.15, T),
         "post-process": rng.lognormal(np.log(2), 0.2, T)}
miss = rng.uniform(0, 1, T) < 0.03  # cache misses send the feature lookup to a slow backing store
steps["feature store"] = steps["feature store"] + miss * rng.lognormal(np.log(120), 0.2, T)
total = sum(steps.values())
slow = total >= np.quantile(total, 0.99)
print("   end-to-end p50 %.1f, p99 %.1f" % (np.median(total), np.quantile(total, 0.99)))
print("   %-14s %10s %14s" % ("span", "mean all", "mean slowest 1%"))
for k, t in steps.items():
    print("   %-14s %10.1f %14.1f" % (k, t.mean(), t[slow].mean()))
print("   cache misses among the slowest 1%%: %.0f%% (overall %.1f%%)" % (100 * miss[slow].mean(), 100 * miss.mean()))

retrieval, ttft, duration, out_tokens = 85.0, 410.0, 2650.0, 141
print("   LLM request: retrieval %.0f ms, time to first token %.0f ms, total %.0f ms, %d output tokens"
      % (retrieval, ttft, duration, out_tokens))
print("   time per output token after the first = %.1f ms" % ((duration - ttft) / (out_tokens - 1)))

print()
print("4. Sampling: how many traces of a rare error survive")
for name, per_day, q in [("busy service", 10_000_000, 1 / 10000), ("quiet service", 20_000, 1 / 10000)]:
    for p in [1.0, 1 / 16, 1 / 1024]:
        lam = per_day * q * p
        print("   %-13s rate 1/%-5d expected error traces per day %8.2f, P(at least one) %.3f"
              % (name, round(1 / p), lam, 1 - (1 - q * p) ** per_day))


def keep(trace_id, p):
    z = int.from_bytes(hashlib.sha256(trace_id).digest()[:8], "big") / 2 ** 64
    return z < p


ids = [rng.bytes(16) for _ in range(20000)]
p, hops = 1 / 16, 4
consistent = np.mean([all(keep(t, p) for _ in range(hops)) for t in ids])
print("   %d services, rate 1/16: complete traces kept %.4f with a shared trace-id hash" % (hops, consistent))
print("   if each service decided alone: %.6f (= (1/16)^%d)" % (p ** hops, hops))
