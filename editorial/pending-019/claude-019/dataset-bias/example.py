# How a dataset comes to misrepresent the people a model serves: one group is
# undersampled, its labels come from a proxy that misses some true positives,
# and one intersectional cell follows a different pattern. Everything is synthetic.
import numpy as np

rng = np.random.default_rng(2019)
CELLS = [(0, 0), (0, 1), (1, 0), (1, 1)]  # (group g, subtype s)
POP_SHARE = np.array([0.45, 0.25, 0.20, 0.10])  # who the model will serve
DEV_SHARE = np.array([0.62, 0.30, 0.07, 0.01])  # who ended up in the dataset
RECORD_RATE = 0.6  # in group 1 only 60% of true positives get a positive record


def people(n, shares):
    cell = rng.choice(4, size=n, p=shares)
    g = np.array([CELLS[c][0] for c in cell])
    s = np.array([CELLS[c][1] for c in cell])
    x = rng.normal(0, 1, (n, 2))
    gs = g * s
    logit = 2.0 * x[:, 0] + (1.0 - 2.5 * gs) * x[:, 1] - 0.3  # cell (1,1) reads x2 the other way
    y = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-logit))).astype(float)
    missed = (g == 1) & (y == 1) & (rng.uniform(0, 1, n) > RECORD_RATE)
    proxy = np.where(missed, 0.0, y)  # the label the dataset actually stores
    return {"cell": cell, "g": g, "s": s, "x": x, "y": y, "proxy": proxy}


def design(d):
    gs = d["g"] * d["s"]
    return np.column_stack([np.ones(len(gs)), d["x"], d["g"], d["s"], gs, d["x"][:, 1] * gs])


def fit(d, label, weight=None, steps=30, lam=0.02):
    X, y = design(d), d[label]
    w_obs = np.ones(len(y)) if weight is None else weight
    w_obs = w_obs / w_obs.mean()
    b = np.zeros(X.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ ((w_obs * p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(len(b))
        b -= np.linalg.solve(H, X.T @ (w_obs * (p - y)) / len(y) + lam * b)
    return b


def report(b, d, label="y"):
    pred = (design(d) @ b > 0).astype(float)
    truth = d[label]
    out = {}
    groups = {"all": np.ones(len(truth), bool), "g=0": d["g"] == 0, "g=1": d["g"] == 1,
              "s=0": d["s"] == 0, "s=1": d["s"] == 1}
    for c, (gg, ss) in enumerate(CELLS):
        groups["g%d,s%d" % (gg, ss)] = d["cell"] == c
    for name, m in groups.items():
        pos = m & (truth == 1)
        out[name] = ((pred[m] == truth[m]).mean(), 1 - pred[pos].mean())
    return out


test = people(200000, POP_SHARE)  # representative population, true outcomes
dev = people(5000, DEV_SHARE)
print("dataset vs population (share of people in each cell):")
for c, (gg, ss) in enumerate(CELLS):
    print("  g%d,s%d  population %.2f  dataset %.3f (%d people)"
          % (gg, ss, POP_SHARE[c], (dev["cell"] == c).mean(), (dev["cell"] == c).sum()))
for gg in (0, 1):
    m = dev["g"] == gg
    print("  group %d: true positive rate %.3f, recorded positive rate %.3f"
          % (gg, dev["y"][m].mean(), dev["proxy"][m].mean()))

extra = people(5000, np.array([0.0, 0.0, 0.5, 0.5]))  # more data from the same process
more = {k: np.concatenate([dev[k], extra[k]]) for k in dev}
weights = (POP_SHARE / np.bincount(dev["cell"], minlength=4) * len(dev["cell"]))[dev["cell"]]
models = [
    ("A baseline (proxy labels)", fit(dev, "proxy")),
    ("B reweighted to population", fit(dev, "proxy", weights)),
    ("C +5000 group-1 rows, proxy", fit(more, "proxy")),
    ("D original rows, true labels", fit(dev, "y")),
    ("E +5000 rows, true labels", fit(more, "y")),
]

print()
print("accuracy on the representative test set, judged against true outcomes:")
cols = ["all", "g=0", "g=1", "s=0", "s=1", "g0,s0", "g0,s1", "g1,s0", "g1,s1"]
print("  %-29s" % "" + "".join("%7s" % c for c in cols))
results = {}
for name, b in models:
    r = report(b, test)
    results[name] = r
    print("  %-29s" % name + "".join("%7.3f" % r[c][0] for c in cols))
print()
print("false negative rate (true positives the model misses):")
for name, b in models:
    r = results[name]
    print("  %-29s" % name + "".join("%7.3f" % r[c][1] for c in cols))

r = results["A baseline (proxy labels)"]
print()
print("baseline gaps: by group %.3f, by subtype %.3f, worst cell vs best cell %.3f"
      % (r["g=0"][0] - r["g=1"][0], r["s=0"][0] - r["s=1"][0],
         max(r[c][0] for c in cols[5:]) - min(r[c][0] for c in cols[5:])))

bench = people(5000, DEV_SHARE)  # a benchmark built the same way as the training data
rb = report(models[0][1], bench, label="proxy")
print("baseline on a benchmark collected like the training data (proxy labels): "
      "all %.3f, g1,s1 %.3f on %d people" % (rb["all"][0], rb["g1,s1"][0], (bench["cell"] == 3).sum()))
