# A toy training pipeline: a DAG of steps with content-hash caching, a data
# validation stop and a baseline gate before push. All data are synthetic.
import hashlib
import json

import numpy as np

COST = {"ingest": 3, "validate": 1, "transform": 2, "train": 10, "evaluate": 2, "gate": 1}
ORDER = list(COST)  # ingest -> validate -> transform -> train -> evaluate -> gate
FLOOR, EPS = 0.70, 0.0  # absolute quality floor, required gain over production


def snapshot(seed, n=3000, drift=0.0, bad_units=False):
    r = np.random.default_rng(seed)
    x = r.normal(0, 1, (n, 3))
    score = 3 * (x[:, 0] + (1 - drift) * x[:, 1] - 0.5 * x[:, 2] + 0.8 * x[:, 0] * x[:, 1])
    y = (r.uniform(0, 1, n) < 1 / (1 + np.exp(-score))).astype(float)
    if bad_units:
        x[:, 2] *= 100  # an upstream job switched units without notice
    return {"x": x, "y": y}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def design(x, kind):
    cols = [np.ones(len(x)), x[:, 0], x[:, 1], x[:, 2]]
    if kind == "interaction":
        cols.append(x[:, 0] * x[:, 1])
    return np.column_stack(cols)


def step_ingest(inp, p):
    return inp["data"]


def step_validate(inp, p):
    x = inp["ingest"]["x"]
    if np.isnan(x).any() or np.abs(x).max() > p["max_abs"]:
        raise ValueError("schema check failed: |x| max %.0f > %d" % (np.abs(x).max(), p["max_abs"]))
    return inp["ingest"]


def step_transform(inp, p):
    d = inp["validate"]
    cut = int(len(d["y"]) * p["train_share"])
    mean, sd = d["x"][:cut].mean(0), d["x"][:cut].std(0)  # statistics from training rows only
    z = (d["x"] - mean) / sd
    return {"train": (z[:cut], d["y"][:cut]), "holdout": (z[cut:], d["y"][cut:]), "stats": (mean, sd)}


def step_train(inp, p):
    x, y = inp["transform"]["train"]
    X = design(x, p["features"])
    w = np.zeros(X.shape[1])
    for _ in range(25):  # Newton steps for L2-regularised logistic regression
        q = 1 / (1 + np.exp(-X @ w))
        H = X.T @ ((q * (1 - q))[:, None] * X) / len(y) + p["lam"] * np.eye(len(w))
        w -= np.linalg.solve(H, X.T @ (q - y) / len(y) + p["lam"] * w)
    return {"w": w, "features": p["features"], "stats": inp["transform"]["stats"]}


def accuracy(model, raw_x, y):
    mean, sd = model["stats"]  # the transform travels with the model
    return np.mean(((design((raw_x - mean) / sd, model["features"]) @ model["w"]) > 0) == (y == 1))


def step_evaluate(inp, p):
    x, y = p["holdout_raw"]
    return {"model": inp["train"], "acc": accuracy(inp["train"], x, y)}


def step_gate(inp, p):
    cand = inp["evaluate"]["acc"]
    base = accuracy(p["production"], *p["holdout_raw"]) if p["production"] else None
    ok = cand >= FLOOR and (base is None or cand >= base + EPS)
    return {"ok": ok, "cand": cand, "base": base}


FUNCS = {"ingest": step_ingest, "validate": step_validate, "transform": step_transform,
         "train": step_train, "evaluate": step_evaluate, "gate": step_gate}
cache, production = {}, {"model": None, "key": None, "label": "none"}


def run(label, data, code, params):
    data_hash = hashlib.sha256(data["x"].tobytes() + data["y"].tobytes()).hexdigest()
    cut = int(len(data["y"]) * params["transform"]["train_share"])
    extra = {"ingest": {"data": data_hash}, "gate": {"production": production["key"]}}
    keys, outs, status, spent = {}, {}, [], 0
    for i, name in enumerate(ORDER):
        parent = ORDER[i - 1] if i else None
        keys[name] = digest({"step": name, "code": code[name], "params": params.get(name, {}),
                             "extra": extra.get(name, {}), "parent": keys.get(parent)})
        if keys[name] in cache:
            outs[name] = cache[keys[name]]
            status.append(name + ":cached")
            continue
        p = dict(params.get(name, {}))
        p.update({"holdout_raw": (data["x"][cut:], data["y"][cut:]), "production": production["model"]})
        inp = {"data": data, parent: outs.get(parent)}
        try:
            outs[name] = FUNCS[name](inp, p)
        except ValueError as err:
            status.append(name + ":FAILED")
            status += [later + ":skipped" for later in ORDER[i + 1:]]
            spent += COST[name]
            print("%-28s %s\n%32s-> %s; nothing pushed, production stays %s; cost %d"
                  % (label, " ".join(status), "", err, production["label"], spent))
            return spent
        cache[keys[name]] = outs[name]
        spent += COST[name]
        status.append(name + ":run")
    g = outs["gate"]
    pushed = g["ok"] and keys["train"] != production["key"]
    if pushed:
        production.update(model=outs["train"], key=keys["train"], label=label.split()[0])
    base = "none" if g["base"] is None else "%.3f" % g["base"]
    verdict = "PUSH" if pushed else ("same model" if g["ok"] else "BLOCKED")
    print("%-28s %s\n%32scandidate %.3f vs production %s -> %s; cost %d"
          % (label, " ".join(status), "", g["cand"], base, verdict, spent))
    return spent


snap1, snap2, snap3 = snapshot(1), snapshot(2, drift=0.6), snapshot(3, bad_units=True)
code = {name: "v1" for name in ORDER}
params = {"validate": {"max_abs": 10}, "transform": {"train_share": 0.7},
          "train": {"features": "linear", "lam": 1e-3}}
plan = [
    ("r1 first run", snap1, code, params),
    ("r2 nothing changed", snap1, code, params),
    ("r3 train code changed", snap1, dict(code, train="v2"),
     dict(params, train={"features": "interaction", "lam": 1e-3})),
    ("r4 new data snapshot", snap2, dict(code, train="v2"),
     dict(params, train={"features": "interaction", "lam": 1e-3})),
    ("r5 bad data snapshot", snap3, dict(code, train="v2"),
     dict(params, train={"features": "interaction", "lam": 1e-3})),
    ("r6 regularisation x1000", snap2, dict(code, train="v2"),
     dict(params, train={"features": "interaction", "lam": 1.0})),
]
total = 0
for label, data, c, prm in plan:
    total += run(label, data, c, prm)
full = len(plan) * sum(COST.values())
print()
print("compute units: %d with caching vs %d if every step always reran" % (total, full))
print("production model comes from:", production["label"])
