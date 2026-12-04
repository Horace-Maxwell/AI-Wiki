# Monitoring a deployed classifier: which signal notices which problem, and when.
# Everything is synthetic: one simulated service, 2000 requests a day.
import numpy as np

N, DELAY, START = 2000, 7, 20  # labels for day t arrive on day t + DELAY; incidents start on day 20
TRUE_W = np.array([-0.5, 2.0, 1.5, 0.0, 0.3, 0.0])  # intercept, then features x1..x5
SIGNALS = ["p99 latency", "error rate", "missing x2", "mean x2", "mean x3", "positive rate", "accuracy"]


def day_traffic(day, event, rng):
    x = rng.normal(0, 1, (N, 5))
    missing = rng.uniform(0, 1, (N, 5)) < 0.01  # 1% of values are normally missing
    w, slow, on = TRUE_W.copy(), 0.0, day >= START
    if on and event == "missing values":  # an upstream join drops x2 for 40% of rows
        missing[:, 1] |= rng.uniform(0, 1, N) < 0.4
    if on and event == "benign drift":  # x3, which the label ignores, drifts slowly
        x[:, 2] += 0.04 * (day - START)
    if on and event == "slow dependency" and day < START + 3:
        slow = 0.05
    if on and event == "relationship change":  # x2 stops mattering for the label
        w[2] = 0.0
    p = 1 / (1 + np.exp(-(w[0] + x @ w[1:])))
    y = (rng.uniform(0, 1, N) < p).astype(float)
    if on and event == "sentinel bug":  # x2 reaches the model as -1, an upstream default, for 40% of rows
        x[:, 1] = np.where(rng.uniform(0, 1, N) < 0.4, -1.0, x[:, 1])
    latency = rng.lognormal(np.log(40), 0.3, N) + 300 * (rng.uniform(0, 1, N) < slow)
    errors = rng.uniform(0, 1, N) < 0.002
    return x, missing, y, latency, errors


def fit(x, y):
    X = np.c_[np.ones(len(x)), x]
    w = np.zeros(X.shape[1])
    for _ in range(25):  # Newton steps for logistic regression
        p = 1 / (1 + np.exp(-X @ w))
        w -= np.linalg.solve(X.T @ ((p * (1 - p))[:, None] * X) + 1e-6 * np.eye(len(w)), X.T @ (p - y))
    return w


def metrics(x, missing, y, latency, errors, w):
    served = np.where(missing, 0.0, x)  # the service imputes missing values with 0
    pred = (np.c_[np.ones(N), served] @ w) > 0
    row = {"p99 latency": np.quantile(latency, 0.99), "error rate": errors.mean()}
    for j in range(5):
        row["missing x%d" % (j + 1)] = missing[:, j].mean()
        row["mean x%d" % (j + 1)] = served[:, j].mean()
    row["positive rate"] = pred.mean()
    row["accuracy"] = np.mean(pred == (y == 1))
    return row


rng = np.random.default_rng(42)
train = [day_traffic(-1, None, rng) for _ in range(5)]
w = fit(np.vstack([t[0] for t in train]), np.concatenate([t[2] for t in train]))
ref = [metrics(*day_traffic(-1, None, rng), w) for _ in range(30)]  # 30 clean days set the bands
names = list(ref[0])
mu = {k: np.mean([r[k] for r in ref]) for k in names}
sd = {k: np.std([r[k] for r in ref], ddof=1) for k in names}
print("Model trained on 10000 clean examples; alarm bands from 30 clean days")
print("  reference accuracy %.3f (daily sd %.4f), positive rate %.3f, p99 latency %.0f ms"
      % (mu["accuracy"], sd["accuracy"], mu["positive rate"], mu["p99 latency"]))


def z(row, k):
    return (row[k] - mu[k]) / sd[k]


print()
print("Days from incident start (day %d) until each signal raises an alarm; '-' = none by day 59" % START)
print("Accuracy needs labels, which arrive %d days late." % DELAY)
print("%-20s %-5s" % ("incident", "|z|>") + "".join("%14s" % s for s in SIGNALS))
for event in ["missing values", "sentinel bug", "benign drift", "slow dependency", "relationship change"]:
    days = [metrics(*day_traffic(t, event, rng), w) for t in range(60)]
    for thr in [3.0, 4.0]:
        cells = []
        for k in SIGNALS:
            lag = DELAY if k == "accuracy" else 0
            seen = [t + lag for t in range(START, 60) if abs(z(days[t], k)) > thr and t + lag < 60]
            cells.append("-" if not seen else str(seen[0] - START))
        print("%-20s %-5.0f" % (event, thr) + "".join("%14s" % c for c in cells))
    after = days[START + 10]
    print("%-20s day %d: accuracy %.3f, positive rate %.3f, missing x2 %.3f, mean x2 %+.3f, mean x3 %+.2f"
          % ("", START + 10, after["accuracy"], after["positive rate"], after["missing x2"],
             after["mean x2"], after["mean x3"]))

print()
print("False alarms on 365 clean days, %d metrics checked each day" % len(names))
clean = [metrics(*day_traffic(-1, None, rng), w) for _ in range(365)]
for thr in [2.0, 3.0, 4.0]:
    per_day = [sum(abs(z(r, k)) > thr for k in names) for r in clean]
    print("  |z| > %.0f: %.2f alarms a day, %3d of 365 days with at least one alarm"
          % (thr, np.mean(per_day), sum(c > 0 for c in per_day)))
counts = {k: sum(abs(z(r, k)) > 3.0 for r in clean) for k in names}
top = sorted(counts.items(), key=lambda kv: -kv[1])[:4]
print("  alarms at |z| > 3 by metric (top 4):", ", ".join("%s %d" % kv for kv in top))
