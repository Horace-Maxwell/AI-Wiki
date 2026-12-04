# Rolling back a model: why the model, its feature transform and its threshold
# must move together, and what a rollback cannot undo. All data are synthetic.
import numpy as np

rng = np.random.default_rng(1802)
CAPACITY = 0.10  # the review team can check 10% of requests


def world(n, device_up=1.0):
    amount = rng.lognormal(4.0, 1.0, n)  # purchase amount in dollars
    z = rng.normal(0, 1, n)
    device = rng.normal(0, 1, n)  # risk score from an upstream device service
    logit = 1.6 * (np.log(amount) - 4.0) + 1.0 * z + 1.2 * device - 2.6
    y = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-logit))).astype(float)
    up = rng.uniform(0, 1, n) < device_up  # when the service is down it returns -3 ("safe")
    return {"amount": amount, "z": z, "device": np.where(up, device, -3.0), "y": y}


def fit(X, y, steps=25, lam=1e-3):
    X = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(X.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-X @ w))
        H = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(len(w))
        w -= np.linalg.solve(H, X.T @ (p - y) / len(y) + lam * w)
    return w


def score(w, F):
    return 1 / (1 + np.exp(-(w[0] + F[:, :len(w) - 1] @ w[1:])))  # silently drops extra columns


def make_bundle(version, train, valid, transform):
    stats = transform("fit", train)
    w = fit(transform("apply", train, stats), train["y"])
    s = score(w, transform("apply", valid, stats))
    th = float(np.quantile(s, 1 - CAPACITY))  # flag the top 10% on validation
    schema = transform("schema", None)
    return {"version": version, "transform": transform, "stats": stats, "w": w,
            "threshold": th, "schema": schema}


def t_v1(mode, d, stats=None):  # v1: raw dollars, standardized
    if mode == "schema":
        return ("amount_std", "z")
    if mode == "fit":
        return (d["amount"].mean(), d["amount"].std())
    return np.column_stack([(d["amount"] - stats[0]) / stats[1], d["z"]])


def t_v2(mode, d, stats=None):  # v2: log dollars, standardized, plus the device score
    if mode == "schema":
        return ("log_amount_std", "z", "device")
    if mode == "fit":
        return (np.log(d["amount"]).mean(), np.log(d["amount"]).std())
    return np.column_stack([(np.log(d["amount"]) - stats[0]) / stats[1], d["z"], d["device"]])


def evaluate(d, transform, stats, w, th):
    flag = score(w, transform("apply", d, stats)) >= th
    pos = d["y"] == 1
    return flag, {"flag rate": flag.mean(), "recall": flag[pos].mean(),
                  "precision": d["y"][flag].mean() if flag.any() else 0.0}


train, valid = world(20000), world(5000)
v1 = make_bundle("v1", train, valid, t_v1)
v2 = make_bundle("v2", train, valid, t_v2)
print("bundles (trained and thresholded on the same synthetic data):")
for b in (v1, v2):
    _, m = evaluate(valid, b["transform"], b["stats"], b["w"], b["threshold"])
    print("  %s schema=%s threshold=%.3f  validation: flag %.3f recall %.3f precision %.3f"
          % (b["version"], b["schema"], b["threshold"], m["flag rate"], m["recall"], m["precision"]))

# Live traffic: after v2 ships, the device service starts failing for 40% of requests.
live = world(20000, device_up=0.6)
print()
print("live traffic, device service down for 40% of requests:")
combos = [
    ("v2 bundle (serving)", v2["transform"], v2["stats"], v2["w"], v2["threshold"]),
    ("roll back model only", v2["transform"], v2["stats"], v1["w"], v2["threshold"]),
    ("model + transform, v2 threshold", v1["transform"], v1["stats"], v1["w"], v2["threshold"]),
    ("atomic v1 bundle", v1["transform"], v1["stats"], v1["w"], v1["threshold"]),
]
for label, tr, st, w, th in combos:
    _, m = evaluate(live, tr, st, w, th)
    print("  %-32s flag %.3f  recall %.3f  precision %.3f" % (label, m["flag rate"], m["recall"], m["precision"]))
print("  schema check for 'model only': model expects %s, transform gives %s -> %s"
      % (v1["schema"], v2["schema"], "OK" if v1["schema"] == v2["schema"] else "REFUSE TO LOAD"))

# Automated trigger: compare the flag rate in 5-minute buckets with v2's validation band.
PER_MIN, BUCKET, DEPLOY_LAG, RESTORE = 200, 5, 2, 3  # requests/min, minutes, alert->action, rollout
base_rate = CAPACITY
band = 4 * np.sqrt(base_rate * (1 - base_rate) / (PER_MIN * BUCKET))
minute, trigger = 0, None
while trigger is None:
    d = world(PER_MIN * BUCKET, device_up=1.0 if minute < 30 else 0.6)  # outage starts at minute 30
    flag, _ = evaluate(d, v2["transform"], v2["stats"], v2["w"], v2["threshold"])
    minute += BUCKET
    if abs(flag.mean() - base_rate) > band:
        trigger = minute
bad_minutes = trigger - 30 + DEPLOY_LAG + RESTORE
print()
print("trigger: flag rate outside %.3f +/- %.3f in a %d-minute bucket" % (base_rate, band, BUCKET))
print("  outage starts at minute 30, alarm at minute %d, v1 restored at minute %d (%d minutes on bad v2)"
      % (trigger, trigger + DEPLOY_LAG + RESTORE, bad_minutes))

# What the rollback does not undo: decisions already written, and cached answers.
during = world(PER_MIN * bad_minutes, device_up=0.6)
f2, _ = evaluate(during, v2["transform"], v2["stats"], v2["w"], v2["threshold"])
f1, _ = evaluate(during, v1["transform"], v1["stats"], v1["w"], v1["threshold"])
pos = during["y"] == 1
print()
print("decisions written by v2 during those %d minutes: %d rows" % (bad_minutes, len(f2)))
print("  rows where v1 would have decided differently: %d" % int(np.sum(f1 != f2)))
print("  fraud flagged by v1 but passed by v2: %d; flagged by v2 but passed by v1: %d; net missed: %d"
      % (int(np.sum(pos & f1 & ~f2)), int(np.sum(pos & f2 & ~f1)), int(np.sum(pos & f1) - np.sum(pos & f2))))

# Embeddings: an index written by v2 cannot be searched with the v1 encoder.
dim, n_items, n_new = 16, 2000, 150  # the last 150 items arrived while v2 was serving
items = rng.normal(0, 1, (n_items, dim))
enc1 = np.eye(dim)
enc2, _ = np.linalg.qr(rng.normal(0, 1, (dim, dim)))  # v2 maps items into a rotated space


def recall_at_1(query_enc, index_vecs, ids):
    queries = (items + rng.normal(0, 0.6, items.shape)) @ query_enc
    nearest = ids[np.argmax(queries @ index_vecs.T - 0.5 * np.sum(index_vecs ** 2, 1), axis=1)]
    return np.mean(nearest == np.arange(n_items))


old_ids = np.arange(n_items - n_new)
all_ids = np.arange(n_items)
print()
print("embedding search after rolling back the query encoder:")
print("  v2 encoder, v2 index:                recall@1 %.3f" % recall_at_1(enc2, items @ enc2, all_ids))
print("  v1 encoder, index still v2:          recall@1 %.3f" % recall_at_1(enc1, items @ enc2, all_ids))
print("  v1 encoder, old v1 snapshot:         recall@1 %.3f  (%d new items missing)"
      % (recall_at_1(enc1, items[old_ids] @ enc1, old_ids), n_new))
print("  v1 encoder, snapshot + re-embedded:  recall@1 %.3f" % recall_at_1(enc1, items @ enc1, all_ids))

# Rollback versus roll-forward: harm grows with time to mitigate.
excess = np.mean(f1[pos]) - np.mean(f2[pos])  # recall lost while v2 serves
fraud_per_min = PER_MIN * pos.mean()
print()
print("missed fraud per minute on bad v2: %.1f (recall gap %.3f x %.1f fraud cases/min)"
      % (excess * fraud_per_min, excess, fraud_per_min))
for label, fix in [("rollback (alias flip)", DEPLOY_LAG + RESTORE), ("roll forward (fix, retrain, validate)", 240)]:
    total = trigger - 30 + fix
    print("  %-38s %3d minutes of exposure -> about %.0f missed fraud cases"
          % (label, total, excess * fraud_per_min * total))
