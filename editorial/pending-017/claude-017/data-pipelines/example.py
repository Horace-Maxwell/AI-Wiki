# A toy data pipeline: schema checks, training-serving skew, idempotent reruns (synthetic data only).
import hashlib
import json

import numpy as np

rng = np.random.default_rng(2019)

SCHEMA = {
    "trip_km": {"type": float, "min": 0.0, "max": 200.0, "presence": 1.0},
    "city": {"type": str, "domain": {"A", "B", "C"}, "presence": 1.0},
    "fare": {"type": float, "min": 0.0, "max": 500.0, "presence": 1.0},
}


def make_batch(n):
    km = rng.gamma(2.0, 4.0, n)
    city = rng.choice(["A", "B", "C"], n, p=[0.5, 0.3, 0.2])
    fare = 3.0 + 1.8 * km + rng.normal(0, 2.0, n)
    return [{"trip_km": float(k), "city": str(c), "fare": float(max(f, 0.5))}
            for k, c, f in zip(km, city, fare)]


def validate(batch):
    anomalies = []
    seen = {key for row in batch for key in row}
    for key in sorted(seen - set(SCHEMA)):
        anomalies.append("new column '%s' not in schema" % key)
    for key, rule in SCHEMA.items():
        values = [row[key] for row in batch if key in row]
        presence = len(values) / len(batch)
        if presence == 0:
            anomalies.append("missing column '%s'" % key)
            continue
        if presence < rule["presence"]:
            anomalies.append("'%s' present in only %.1f%% of rows" % (key, 100 * presence))
        if any(not isinstance(v, rule["type"]) for v in values):
            anomalies.append("'%s' has values of the wrong type" % key)
            continue
        if "domain" in rule:
            bad = sorted({v for v in values if v not in rule["domain"]})
            if bad:
                share = sum(v not in rule["domain"] for v in values) / len(values)
                anomalies.append("'%s' out-of-domain values %s in %.1f%% of rows" % (key, bad, 100 * share))
        else:
            out = sum(not rule["min"] <= v <= rule["max"] for v in values) / len(values)
            if out > 0:
                anomalies.append("'%s' out of range [%g, %g] in %.1f%% of rows (median %.1f)"
                                 % (key, rule["min"], rule["max"], 100 * out, float(np.median(values))))
    return anomalies


print("Part 1: schema validation of three daily batches")
day1 = make_batch(1000)
day2 = make_batch(1000)
for row in day2:
    row["trip_km"] *= 1000.0  # upstream switched to metres without telling anyone
day3 = make_batch(1000)
for i, row in enumerate(day3):
    del row["fare"]  # a refactor stopped emitting the fare column
    if i % 10 == 0:
        row["city"] = row["city"].lower()  # 10% of rows now use lower-case codes
    row["promo"] = 0.0  # and a new column appeared
for name, batch in [("day 1", day1), ("day 2", day2), ("day 3", day3)]:
    found = validate(batch)
    print("%s: %d anomalies" % (name, len(found)))
    for a in found:
        print("   -", a)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def fit_logistic(x, y, steps=50):
    X = np.c_[np.ones_like(x), x]
    w = np.zeros(2)
    for _ in range(steps):  # Newton steps
        p = sigmoid(X @ w)
        g = X.T @ (p - y) / len(y)
        H = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + 1e-6 * np.eye(2)
        w -= np.linalg.solve(H, g)
    return w


def accuracy(w, x, y):
    return float(np.mean((sigmoid(w[0] + w[1] * x) > 0.5) == y))


def bucket_shares(x):
    edges = [-np.inf, 0, 5, 10, 15, 20, np.inf]
    labels = ["<0", "0-5", "5-10", "10-15", "15-20", ">=20"]
    counts = np.histogram(x, bins=edges)[0]
    return dict(zip(labels, counts / len(x)))


def d_inf(p, q):
    culprit = max(p, key=lambda k: abs(p[k] - q[k]))
    return abs(p[culprit] - q[culprit]), culprit


print()
print("Part 2: training-serving skew")
n = 20000
km = rng.gamma(2.0, 4.0, n)
late = (rng.uniform(0, 1, n) < sigmoid(0.4 * (km - 10))).astype(float)
train, test = slice(0, 10000), slice(10000, n)
w = fit_logistic(km[train], late[train])
print("model trained on offline features: weight on km %.3f, intercept %.3f" % (w[1], w[0]))
offline_feature = km[test].copy()
served_feature = km[test].copy()
failed = rng.uniform(0, 1, len(served_feature)) < 0.25
served_feature[failed] = -1.0  # a refactored lookup returns -1 when its call fails
print("test accuracy with offline-computed features: %.3f" % accuracy(w, offline_feature, late[test]))
print("test accuracy with features as served online: %.3f" % accuracy(w, served_feature, late[test]))
print("accuracy on the affected 25%% slice: offline %.3f, served %.3f"
      % (accuracy(w, offline_feature[failed], late[test][failed]),
         accuracy(w, served_feature[failed], late[test][failed])))
mismatch = np.mean(np.abs(offline_feature - served_feature) > 1e-9)
print("key-join of logged serving features with offline recomputation: %.1f%% of keys differ" % (100 * mismatch))
dist, culprit = d_inf(bucket_shares(km[train]), bucket_shares(served_feature))
print("largest change in bucket share, training vs serving: %.3f in bucket '%s'" % (dist, culprit))
dist2, culprit2 = d_inf(bucket_shares(km[train]), bucket_shares(offline_feature))
print("same distance for a healthy serving sample: %.3f (bucket '%s')" % (dist2, culprit2))

print()
print("Part 3: reruns, backfills and lineage")
raw = {}
for day in range(1, 6):
    m = int(rng.integers(80, 121))
    raw[day] = [{"city": str(c), "km": round(float(k), 2), "cancelled": bool(x)}
                for c, k, x in zip(rng.choice(["A", "B", "C"], m), rng.gamma(2.0, 4.0, m),
                                   rng.uniform(0, 1, m) < 0.1)]


def transform(rows, version):
    out = {}
    for r in rows:
        if version >= 2 and r["cancelled"]:
            continue  # v2 fixes a bug: cancelled trips are not real trips
        trips, total = out.get(r["city"], (0, 0.0))
        out[r["city"]] = (trips + 1, round(total + r["km"], 2))
    return out


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:10]


append_table = []
for day in range(1, 6):
    for city, (trips, total) in sorted(transform(raw[day], 1).items()):
        append_table.append((day, city, trips, total))
for city, (trips, total) in sorted(transform(raw[3], 1).items()):
    append_table.append((3, city, trips, total))  # the scheduler retried day 3 after a timeout
true_trips = sum(len(raw[d]) for d in raw)
print("append-only writer after one retry: %d trips in table, %d in raw data"
      % (sum(r[2] for r in append_table), true_trips))

partitions, lineage = {}, {}


def run(day, version):
    partitions[day] = transform(raw[day], version)  # overwrite the whole partition
    lineage[day] = {"input": digest(raw[day]), "code": "v%d" % version, "output": digest(partitions[day])}


for day in range(1, 6):
    run(day, 1)
run(3, 1)  # the same retry
print("partition-overwrite writer after one retry: %d trips in table"
      % sum(t for p in partitions.values() for t, _ in p.values()))
before = dict(lineage)
for day in range(1, 6):
    run(day, 2)  # backfill all partitions with the fixed code
print("after backfill with v2: %d trips (cancelled trips removed: %d)"
      % (sum(t for p in partitions.values() for t, _ in p.values()),
         sum(r["cancelled"] for d in raw for r in raw[d])))
for day in range(1, 6):
    print("  day %d  input %s  v1 output %s -> %s output %s"
          % (day, lineage[day]["input"], before[day]["output"], lineage[day]["code"], lineage[day]["output"]))
again = {day: digest(transform(raw[day], 2)) for day in range(1, 6)}
print("re-running the backfill reproduces every output hash:", all(again[d] == lineage[d]["output"] for d in again))
