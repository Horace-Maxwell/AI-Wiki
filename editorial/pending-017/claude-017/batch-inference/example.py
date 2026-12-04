import hashlib
import math
import os
import tempfile

import numpy as np

# Synthetic batch-inference job. All sizes, timings and prices are invented.
N_SHARDS = 20
ROWS_PER_SHARD = 5_000
N_FEATURES = 16
W = np.random.default_rng(0).normal(size=N_FEATURES)


def load_shard(k):
    rng = np.random.default_rng(1000 + k)
    ids = np.arange(k * ROWS_PER_SHARD, (k + 1) * ROWS_PER_SHARD)
    return ids, rng.normal(size=(ROWS_PER_SHARD, N_FEATURES))


def predict(x, batch_size=500):
    out = []
    for i in range(0, len(x), batch_size):
        out.append(1.0 / (1.0 + np.exp(-x[i:i + batch_size] @ W)))
    return np.concatenate(out)


def shard_text(k):
    ids, x = load_shard(k)
    return "".join(f"{i},{p:.6f}\n" for i, p in zip(ids, predict(x)))


def half_shard(k):
    lines = shard_text(k).splitlines(keepends=True)
    return "".join(lines[:len(lines) // 2])


# 1. Batch size against a memory cap and a per-batch cost model
print("1. Batch size, memory cap and throughput")
T_FIXED_MS, T_ITEM_MS = 20.0, 2.0           # time per batch = fixed + per item
MEM_GB, WEIGHTS_GB, ITEM_GB = 16.0, 6.0, 0.02
PRICE_PER_HOUR = 2.00
b_max = int((MEM_GB - WEIGHTS_GB) / ITEM_GB)
print(f"   largest batch that fits in memory: {b_max}")
for b in [1, 8, 64, 256, 500, 1024]:
    mem = WEIGHTS_GB + b * ITEM_GB
    if b > b_max:
        print(f"   b={b:5d}  memory {mem:6.2f} GB  -> out of memory")
        continue
    t = T_FIXED_MS + T_ITEM_MS * b
    thr = b / t * 1000.0
    cost = PRICE_PER_HOUR / 3600.0 / thr * 1e6
    print(f"   b={b:5d}  memory {mem:6.2f} GB  {thr:8.0f} pred/s  "
          f"${cost:6.3f} per million")
print(f"   ceiling as b grows: {1000.0 / T_ITEM_MS:.0f} pred/s")

# 2. Replica count for a deadline, with start-up time billed
print("2. Replicas, wall time and cost for 10 million predictions")
B = b_max
tb_s = (T_FIXED_MS + T_ITEM_MS * B) / 1000.0
STARTUP_MIN = 5.0


def plan(n_pred, target_min):
    n_batches = math.ceil(n_pred / B)
    reps = math.ceil(n_batches / (target_min * 60.0 / tb_s))
    run_min = n_batches / reps * tb_s / 60.0
    cost = reps * (run_min + STARTUP_MIN) / 60.0 * PRICE_PER_HOUR
    return reps, run_min, cost


print(f"   one batch of {B} takes {tb_s:.2f} s")
for target_min in [10, 30, 120]:
    reps, run_min, cost = plan(10_000_000, target_min)
    print(f"   target {target_min:4d} min -> {reps:3d} replicas, "
          f"run {run_min:6.1f} min, cost ${cost:6.2f}, "
          f"start-up share {STARTUP_MIN / (run_min + STARTUP_MIN):.0%}")

# 3. Crash and resume: naive append versus idempotent per-shard commits
print("3. Crash halfway through shard 7, then rerun")
reference = "".join(shard_text(k) for k in range(N_SHARDS))
ref_hash = hashlib.sha256(reference.encode()).hexdigest()[:12]
CRASH_AT = 7


def count_rows(text):
    ids = [line.split(",")[0] for line in text.splitlines()]
    return len(ids), len(set(ids))


with tempfile.TemporaryDirectory() as tmp:
    naive_path = os.path.join(tmp, "naive.csv")
    for attempt in range(2):
        with open(naive_path, "a") as f:
            for k in range(N_SHARDS):
                if attempt == 0 and k == CRASH_AT:
                    f.write(half_shard(k))
                    break
                f.write(shard_text(k))
    with open(naive_path) as f:
        naive = f.read()
    rows, unique = count_rows(naive)
    print(f"   naive append: {rows} rows, {unique} unique ids, "
          f"{rows - unique} duplicates")

    out_dir = os.path.join(tmp, "out")
    os.makedirs(out_dir)
    computed = []
    for attempt in range(2):
        for k in range(N_SHARDS):
            final = os.path.join(out_dir, f"part-{k:05d}.csv")
            if os.path.exists(final):
                continue
            tmp_file = final + ".tmp"
            with open(tmp_file, "w") as f:
                if attempt == 0 and k == CRASH_AT:
                    f.write(half_shard(k))
                    break
                f.write(shard_text(k))
            os.replace(tmp_file, final)
            computed.append((attempt, k))
        else:
            continue
        print(f"   attempt 1 crashed with {len(computed)} shards committed")
    redone = [k for a, k in computed if a == 1]
    print(f"   attempt 2 computed shards {redone[0]}..{redone[-1]} "
          f"({len(redone)} shards)")
    parts = sorted(p for p in os.listdir(out_dir) if p.endswith(".csv"))
    resumed = ""
    for p in parts:
        with open(os.path.join(out_dir, p)) as f:
            resumed += f.read()
    rows, unique = count_rows(resumed)
    res_hash = hashlib.sha256(resumed.encode()).hexdigest()[:12]
    print(f"   idempotent shards: {rows} rows, {unique} unique ids, "
          f"{rows - unique} duplicates")
    print(f"   hash clean run {ref_hash}  resumed run {res_hash}  "
          f"identical: {ref_hash == res_hash}")

# 4. Precompute every night or serve online?
print("4. Nightly precompute versus an always-on endpoint")
USERS = 100_000_000
reps, run_min, batch_cost = plan(USERS, 120)
print(f"   nightly job for {USERS:,} users: {reps} replicas, "
      f"${batch_cost:.2f} per day")
B_ONLINE, PEAK_FACTOR, TARGET_UTIL = 8, 3.0, 0.6
thr_online = B_ONLINE / (T_FIXED_MS + T_ITEM_MS * B_ONLINE) * 1000.0
print(f"   online replica at batch {B_ONLINE}: {thr_online:.0f} pred/s")
for active in [0.001, 0.01, 0.10, 0.30]:
    per_day = USERS * active
    peak = per_day / 86400.0 * PEAK_FACTOR
    n_rep = max(2, math.ceil(peak / (TARGET_UTIL * thr_online)))
    online_cost = n_rep * 24 * PRICE_PER_HOUR
    better = "online" if online_cost < batch_cost else "batch"
    print(f"   active {active:5.1%}: peak {peak:6.0f} req/s, {n_rep:2d} replicas, "
          f"online ${online_cost:6.2f}/day vs batch ${batch_cost:6.2f}/day "
          f"-> {better} cheaper")
