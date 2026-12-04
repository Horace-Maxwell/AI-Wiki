import hashlib
import inspect
import json

import numpy as np


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_data(n, seed):
    r = np.random.default_rng(seed)
    t = r.uniform(0, np.pi, n)
    upper = r.random(n) < 0.5
    x = np.where(upper[:, None], np.c_[np.cos(t), np.sin(t)], np.c_[1 - np.cos(t), 0.5 - np.sin(t)])
    x = x + 0.25 * r.normal(size=(n, 2))
    return x, upper.astype(float)


def train(params, seed, x, y, xv, yv):
    r = np.random.default_rng(seed)
    h, lr = params["hidden"], params["lr"]
    w1 = r.normal(size=(2, h)) / np.sqrt(2)
    b1 = np.zeros(h)
    w2 = r.normal(size=h) / np.sqrt(h)
    b2 = 0.0
    for _ in range(params["epochs"]):
        order = r.permutation(len(x))
        for i in range(0, len(x), params["batch"]):
            idx = order[i:i + params["batch"]]
            a = np.tanh(x[idx] @ w1 + b1)
            p = 1 / (1 + np.exp(-(a @ w2 + b2)))
            g = (p - y[idx]) / len(idx)
            ga = np.outer(g, w2) * (1 - a ** 2)
            w2 -= lr * a.T @ g
            b2 -= lr * g.sum()
            w1 -= lr * x[idx].T @ ga
            b1 -= lr * ga.sum(0)
    pv = np.tanh(xv @ w1 + b1) @ w2 + b2 > 0
    return float(np.mean(pv == yv))


class Tracker:
    def __init__(self):
        self.runs = []

    def log(self, params, seed, data_hash, code_hash, metrics):
        record = {"params": params, "seed": seed, "data": data_hash, "code": code_hash}
        record["run_id"] = sha(json.dumps(record, sort_keys=True).encode())[:8]
        record["metrics"] = metrics
        self.runs.append(record)
        return record["run_id"]

    def search(self, **params):
        return [r for r in self.runs if all(r["params"][k] == v for k, v in params.items())]

    def get(self, run_id):
        return next(r for r in self.runs if r["run_id"] == run_id)


x, y = make_data(200, 1709)
xv, yv = make_data(4000, 2019)
data_hash = sha(x.tobytes() + y.tobytes())[:12]
code_hash = sha(inspect.getsource(train).encode())[:12]
A = {"hidden": 8, "lr": 0.5, "epochs": 30, "batch": 20}
B = {"hidden": 16, "lr": 0.5, "epochs": 30, "batch": 20}

tracker = Tracker()
for config in (A, B):
    for seed in range(20):
        acc = train(config, seed, x, y, xv, yv)
        tracker.log(config, seed, data_hash, code_hash, {"val_acc": acc})

print(f"logged runs: {len(tracker.runs)}; data hash {data_hash}, code hash {code_hash}")
acc_a = np.array([r["metrics"]["val_acc"] for r in tracker.search(hidden=8)])
acc_b = np.array([r["metrics"]["val_acc"] for r in tracker.search(hidden=16)])

print()
print("Part 1: one seed each")
print(f"seed 0: A {acc_a[0]:.4f}, B {acc_b[0]:.4f}, difference B - A {acc_b[0] - acc_a[0]:+.4f}")
d = acc_b - acc_a
print(f"over seeds 0-19 the single-seed difference ranges from {d.min():+.4f} to {d.max():+.4f}")
print(f"B ahead by more than 0.01 in {np.sum(d > 0.01)} of 20 seeds, A ahead by more than 0.01 in {np.sum(d < -0.01)}")

print()
print("Part 2: twenty seeds each")
for name, acc in (("A", acc_a), ("B", acc_b)):
    print(f"{name}: mean {acc.mean():.4f}, sd {acc.std(ddof=1):.4f}, se {acc.std(ddof=1) / np.sqrt(20):.4f}, "
          f"min {acc.min():.4f}, max {acc.max():.4f}")
diff = acc_b.mean() - acc_a.mean()
se = np.sqrt(acc_a.var(ddof=1) / 20 + acc_b.var(ddof=1) / 20)
print(f"B - A: {diff:+.4f}, approximate 95% interval [{diff - 1.96 * se:+.4f}, {diff + 1.96 * se:+.4f}]")
print(f"best of 5 seeds for B: {acc_b[:5].max():.4f} versus mean of A: {acc_a.mean():.4f}")

print()
print("Part 3: same configuration, two groups of five seeds")
g1, g2 = acc_a[:5], acc_a[5:10]
print(f"A seeds 0-4 mean {g1.mean():.4f}, seeds 5-9 mean {g2.mean():.4f}, gap {g1.mean() - g2.mean():+.4f}")
gaps = [abs(acc_a[i:i + 5].mean() - acc_a[j:j + 5].mean()) for i, j in ((0, 5), (0, 10), (0, 15), (5, 10), (5, 15), (10, 15))]
print(f"largest gap between disjoint five-seed groups of A: {max(gaps):.4f}")

print()
print("Part 4: reproducing a logged run")
best = max(tracker.runs, key=lambda r: r["metrics"]["val_acc"])
print(f"best run {best['run_id']}: params {best['params']}, seed {best['seed']}, val_acc {best['metrics']['val_acc']:.4f}")
rerun = train(best["params"], best["seed"], x, y, xv, yv)
print(f"rerun with logged params, seed, data and code: {rerun:.4f}, identical: {rerun == best['metrics']['val_acc']}")
other = train(best["params"], 12345, x, y, xv, yv)
print(f"same params, seed not logged (new seed 12345): {other:.4f}")
y_changed = y.copy()
y_changed[:3] = 1 - y_changed[:3]
new_hash = sha(x.tobytes() + y_changed.tobytes())[:12]
print(f"training labels edited (3 of 200 flipped): data hash {new_hash} != logged {best['data']}: {new_hash != best['data']}")
print(f"rerun on edited data: {train(best['params'], best['seed'], x, y_changed, xv, yv):.4f}")
