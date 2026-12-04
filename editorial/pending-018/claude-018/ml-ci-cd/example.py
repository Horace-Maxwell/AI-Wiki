import fnmatch
import numpy as np

# Synthetic CI/CD simulator written for teaching. No real repository, CI service
# or model is involved; every rate, delay and catch probability is invented.

# 1. Which stages a trigger starts (path filters in the style of CI services).
ROUTES = [
    ("src/**", ["unit tests", "training smoke test", "build image", "pipeline to staging"]),
    ("serving/**", ["unit tests", "build image", "API test in staging", "load test"]),
    ("docs/**", []),
]
CT_STAGES = ["data validation", "train", "model validation", "register", "canary"]


def stages_for(trigger, paths=()):
    if trigger in ("new data", "schedule", "drift alert"):
        return CT_STAGES
    run = []
    for pattern, stages in ROUTES:
        if any(fnmatch.fnmatch(p, pattern) for p in paths):
            run += [s for s in stages if s not in run]
    return run

events = [("push", ["src/features/encode.py"]), ("push", ["docs/README.md"]),
          ("push", ["serving/api.py"]), ("new data", []), ("schedule", []),
          ("drift alert", [])]
for trig, paths in events:
    label = f"{trig} {paths[0] if paths else ''}".strip()
    print(f"{label:28s} -> {', '.join(stages_for(trig, paths)) or 'nothing (filtered out)'}")

# 2. One simulated year of changes at three maturity levels, repeated many times.
YEARS = 500
CODE_PER_WEEK = 3          # code changes merged per week
P_BAD_CODE = 0.10          # share of code changes that carry a defect
P_BAD_DATA = 0.15          # share of weekly data batches that are broken
CATCH = {                  # chance a stage stops a defect that reaches it
    "code": {"manual check": 0.5, "unit tests": 0.5, "smoke test": 0.3,
             "model validation": 0.5, "staging tests": 0.4, "canary": 0.5},
    "data": {"manual check": 0.5, "data validation": 0.8,
             "model validation": 0.5, "canary": 0.3},
}
LEVELS = {
    "level 0 manual": dict(code=["manual check", "canary"], data=["manual check", "canary"],
                           cycle=182, delay=14),
    "level 1 CT": dict(code=["unit tests", "model validation", "canary"],
                       data=["data validation", "model validation", "canary"],
                       cycle=28, delay=7),
    "level 2 CI/CD + CT": dict(code=["unit tests", "smoke test", "model validation",
                                     "staging tests", "canary"],
                               data=["data validation", "model validation", "canary"],
                               cycle=None, delay=3),
}


def escape(kind, stages):
    return float(np.prod([1 - CATCH[kind][s] for s in stages]))


def simulate(cfg, rng):
    days, bad_code, bad_data, deploys = [], 0, 0, 0
    caught, stale = {}, []
    live, pending = -7.0, []                     # data arrival day in production; queue
    for year in range(YEARS):
        n = rng.poisson(CODE_PER_WEEK * 52)
        for arrive in rng.uniform(0, 364, n):
            bad = rng.random() < P_BAD_CODE
            stop = None
            if bad:
                for s in cfg["code"]:
                    if rng.random() < CATCH["code"][s]:
                        stop = s
                        break
            if stop:
                caught[stop] = caught.get(stop, 0) + 1
                continue
            bad_code += bad
            release = arrive if cfg["cycle"] is None else np.ceil(arrive / cfg["cycle"]) * cfg["cycle"]
            days.append(release + cfg["delay"] - arrive)
        for week in range(52):
            arrive = 364.0 * year + 7.0 * week
            manual = cfg["cycle"] == 182
            if not manual or week % 26 == 0:     # level 0 retrains only at releases
                bad = rng.random() < P_BAD_DATA
                stop = None
                if bad:
                    for s in cfg["data"]:
                        if rng.random() < CATCH["data"][s]:
                            stop = s
                            break
                if stop:
                    caught[stop] = caught.get(stop, 0) + 1
                else:
                    bad_data += bad
                    deploys += 1
                    pending.append((arrive + (cfg["delay"] if manual else 1), arrive))
            for d in range(7):
                while pending and pending[0][0] <= arrive + d:
                    live = pending.pop(0)[1]
                stale.append(arrive + d - live)
    return np.mean(days), bad_code / YEARS, bad_data / YEARS, deploys / YEARS, np.mean(stale), caught

print()
print(f"{YEARS} simulated years per level; {CODE_PER_WEEK} code changes/week, "
      f"{P_BAD_CODE:.0%} defective; weekly data, {P_BAD_DATA:.0%} broken")
print("level                code->prod days  data age days  bad code/yr  bad data/yr  retrain releases/yr")
results = {}
for i, (name, cfg) in enumerate(LEVELS.items()):
    res = simulate(cfg, np.random.default_rng(10 + i))
    results[name] = res
    print(f"{name:20s} {res[0]:15.1f} {res[4]:14.1f} {res[1]:12.2f} {res[2]:12.2f} {res[3]:20.1f}")

print()
print("escape probability prod(1 - c_k) and expected escapes per year")
for name, cfg in LEVELS.items():
    ec, ed = escape("code", cfg["code"]), escape("data", cfg["data"])
    data_runs = 2 if cfg["cycle"] == 182 else 52
    print(f"  {name:20s} code {ec:.4f} -> {CODE_PER_WEEK * 52 * P_BAD_CODE * ec:5.2f}/yr   "
          f"data {ed:.3f} -> {data_runs * P_BAD_DATA * ed:4.2f}/yr")

print()
caught = results["level 2 CI/CD + CT"][5]
total = sum(caught.values())
print("level 2: where defects were stopped (share of all stops)")
for s, c in sorted(caught.items(), key=lambda kv: -kv[1]):
    print(f"  {s:17s} {c / total:6.1%}")

print()
print("level 0 batches changes: chance a 26-week release holds an escaped code defect")
per_change = P_BAD_CODE * escape("code", LEVELS["level 0 manual"]["code"])
print(f"  1 - (1 - {per_change:.3f})^{CODE_PER_WEEK * 26} = {1 - (1 - per_change) ** (CODE_PER_WEEK * 26):.2f}")
