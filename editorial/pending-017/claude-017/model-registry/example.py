# A toy in-memory model registry: versions with lineage, a promotion gate,
# a champion alias, and a rollback. All data are synthetic.
import hashlib
import json

import numpy as np

rng = np.random.default_rng(1810)
EPS, TAU, FLOOR, DROP = 0.01, 0.02, 0.70, 0.05  # gate margin, slice tolerance, floor, alarm


def world(n, leak_known=True):
    g = (rng.uniform(0, 1, n) < 0.2).astype(float)  # slice B is 20% of traffic
    x = rng.normal(0, 1, (n, 3))
    score = np.where(g == 1, 3 * (x[:, 0] - x[:, 1] + 0.5), 3 * (x[:, 0] + x[:, 1] + x[:, 2]))
    y = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-score))).astype(float)
    # "refund" is logged after the outcome: it copies the label 90% of the time
    leak = np.where(rng.uniform(0, 1, n) < 0.9, y, 1 - y) if leak_known else np.zeros(n)
    return {"x": x, "g": g, "y": y, "leak": leak}


COLUMNS = {
    "x0": lambda d: d["x"][:, 0], "x1": lambda d: d["x"][:, 1], "x2": lambda d: d["x"][:, 2],
    "g": lambda d: d["g"], "g*x1": lambda d: d["g"] * d["x"][:, 1],
    "g*x2": lambda d: d["g"] * d["x"][:, 2], "refund": lambda d: d["leak"],
}
FEATURES = {
    "basic": ["x0", "x1"],
    "slice": ["x0", "x1", "g", "g*x1"],
    "slice+x2": ["x0", "x1", "g", "g*x1", "x2"],
    "full": ["x0", "x1", "g", "g*x1", "x2", "g*x2"],
    "full+refund": ["x0", "x1", "g", "g*x1", "x2", "g*x2", "refund"],
}


def features(d, kind):
    return np.column_stack([np.ones(len(d["y"]))] + [COLUMNS[c](d) for c in FEATURES[kind]])


def fit(X, y, steps=25, lam=1e-3):
    w = np.zeros(X.shape[1])
    for _ in range(steps):  # Newton steps for logistic regression
        p = 1 / (1 + np.exp(-X @ w))
        H = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(len(w))
        w -= np.linalg.solve(H, X.T @ (p - y) / len(y) + lam * w)
    return w


def scores(entry, d):
    hit = ((features(d, entry["features"]) @ entry["w"]) > 0) == (d["y"] == 1)
    return {"all": hit.mean(), "A": hit[d["g"] == 0].mean(), "B": hit[d["g"] == 1].mean()}


class Registry:
    def __init__(self):
        self.versions, self.aliases, self.log = [], {}, []

    def register(self, w, kind, lineage):
        fingerprint = hashlib.sha256(json.dumps(lineage, sort_keys=True).encode()).hexdigest()[:8]
        entry = {"version": len(self.versions) + 1, "w": w, "features": kind,
                 "lineage": lineage, "fingerprint": fingerprint, "tags": {}}
        self.versions.append(entry)
        return entry

    def set_alias(self, alias, version, reason):
        self.log.append((alias, self.aliases.get(alias), version, reason))
        self.aliases[alias] = version

    def get(self, alias):
        return self.versions[self.aliases[alias] - 1]


def gate(cand, champ, holdout):
    c = scores(cand, holdout)
    if champ is None:
        return c["all"] >= FLOOR, c, None, "floor %.2f" % FLOOR
    p = scores(champ, holdout)
    if c["all"] < p["all"] + EPS:
        return False, c, p, "overall gain %+.3f < %.3f" % (c["all"] - p["all"], EPS)
    worst = min(c[s] - p[s] for s in ("A", "B"))
    if worst < -TAU:
        return False, c, p, "a slice drops %.3f > %.2f" % (-worst, TAU)
    return True, c, p, "gain %+.3f, worst slice %+.3f" % (c["all"] - p["all"], worst)


holdout = world(4000)  # one fixed, versioned holdout shared by every comparison
reg = Registry()
plans = [  # (training rows, keep share of slice B, feature set, data snapshot, code commit)
    (300, 1.0, "basic", "snap-01", "a1f3"),
    (4000, 1.0, "basic", "snap-02", "a1f3"),
    (4000, 1.0, "slice", "snap-03", "b7c2"),
    (4000, 0.05, "slice+x2", "snap-04", "c9d4"),
    (4000, 1.0, "full", "snap-05", "c9d4"),
    (4000, 1.0, "full+refund", "snap-06", "d2e8"),
]
print("ver  fingerprint  data     code  rows  features      holdout all/A/B     decision")
for n, keep_b, kind, snap, commit in plans:
    d = world(n)
    keep = (d["g"] == 0) | (rng.uniform(0, 1, n) < keep_b)  # a join bug can drop slice B
    d = {k: v[keep] for k, v in d.items()}
    lineage = {"data": snap, "code": commit, "features": kind, "rows": int(keep.sum())}
    entry = reg.register(fit(features(d, kind), d["y"]), kind, lineage)
    champ = reg.get("champion") if "champion" in reg.aliases else None
    ok, c, p, why = gate(entry, champ, holdout)
    entry["tags"]["validation_status"] = "passed" if ok else "rejected"
    if ok:
        reg.set_alias("champion", entry["version"], "gate: " + why)
    print("v%d   %s     %s  %s  %4d  %-12s  %.3f/%.3f/%.3f   %s (%s)"
          % (entry["version"], entry["fingerprint"], snap, commit, lineage["rows"], kind,
             c["all"], c["A"], c["B"], "PROMOTE" if ok else "reject", why))

print()
print("live traffic: the refund column is not known at prediction time")
reference = {}
for week in range(1, 4):
    champ = reg.get("champion")
    live = scores(champ, world(1000, leak_known=False))["all"]
    ref = reference.setdefault(champ["version"], scores(champ, holdout)["all"])
    alarm = live < ref - DROP
    print("week %d: champion v%d, live accuracy %.3f (holdout %.3f)%s"
          % (week, champ["version"], live, ref, "  ALARM" if alarm else ""))
    if alarm:
        previous = [old for alias, old, new, _ in reg.log if new == champ["version"]][-1]
        champ["tags"]["validation_status"] = "rolled_back"
        reg.set_alias("champion", previous, "rollback: live %.3f < %.3f - %.2f" % (live, ref, DROP))

print()
print("alias history:")
for alias, old, new, reason in reg.log:
    print("  %s: %s -> v%d  (%s)" % (alias, "none" if old is None else "v%d" % old, new, reason))
print("tags:", {"v%d" % e["version"]: e["tags"]["validation_status"] for e in reg.versions})

card = reg.get("champion")
s = scores(card, holdout)
print()
print("model card (short) for v%d:" % card["version"])
print("  lineage: data %(data)s, code %(code)s, features %(features)s, %(rows)d rows" % card["lineage"])
print("  intended use: yes/no scoring for slices A and B; not evaluated for other regions")
print("  holdout accuracy: all %.3f, slice A %.3f, slice B %.3f (n = %d / %d)"
      % (s["all"], s["A"], s["B"], int((holdout["g"] == 0).sum()), int((holdout["g"] == 1).sum())))
