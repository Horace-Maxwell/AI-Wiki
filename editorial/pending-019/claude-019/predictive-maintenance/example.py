import numpy as np

rng = np.random.default_rng(19)
CAP, HORIZON, WIN = 125, 30, 10  # RUL cap, warning horizon, sensor window (cycles)
GAINS = np.array([1.0, 0.6, -0.8, 0.0])  # sensor 4 carries no wear signal
NOISE = np.array([0.15, 0.12, 0.15, 0.15])


def make_unit():
    w0, rate = rng.uniform(0.0, 0.05), rng.uniform(0.010, 0.022)
    life = int(np.ceil(np.log(1 + (1 - w0) / 0.05) / rate))  # wear reaches 1 at failure
    t = np.arange(1, life + 1)
    wear = w0 + 0.05 * (np.exp(rate * t) - 1) + rng.normal(0, 0.01, life)
    gains = GAINS * rng.uniform(0.85, 1.15, 4)  # unit-to-unit sensor variation
    return wear[:, None] * gains + rng.normal(0, NOISE, (life, 4)), life


def features(s):
    """One row per cycle: window means, their squares and the slope of sensor 1."""
    c = np.cumsum(np.vstack([np.zeros(4), s]), axis=0)
    t = np.arange(1, len(s) + 1)
    lo = np.maximum(t - WIN, 0)
    m = (c[t] - c[lo]) / (t - lo)[:, None]
    slope = np.r_[np.zeros(WIN), (m[WIN:, 0] - m[:-WIN, 0]) / WIN]
    return np.column_stack([np.ones(len(s)), m, m ** 2, slope])


def fleet(n):
    return [make_unit() for _ in range(n)]


def stack(units):
    X = np.vstack([features(s) for s, _ in units])
    rul = np.concatenate([life - np.arange(1, life + 1) for _, life in units])
    return X, rul


def ridge(X, y, lam=1e-2):
    return np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y)


def logistic(X, y, steps=30, lam=1e-2):
    w = np.zeros(X.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-X @ w))
        H = X.T @ ((p * (1 - p))[:, None] * X) + lam * np.eye(len(w))
        w -= np.linalg.solve(H, X.T @ (p - y) + lam * w)
    return w


def phm08(d):
    """PHM08 score; d = predicted RUL - true RUL. Late (d >= 0) costs more."""
    return np.where(d < 0, np.exp(-d / 13.0) - 1, np.exp(d / 10.0) - 1)


train, valid, test = fleet(100), fleet(100), fleet(100)
lives = np.array([life for _, life in train])
print("training fleet: %d units run to failure, life %d to %d cycles (mean %.1f)"
      % (len(train), lives.min(), lives.max(), lives.mean()))
X, rul = stack(train)
w_lin = ridge(X, rul.astype(float))
w_cap = ridge(X, np.minimum(rul, CAP).astype(float))
w_clf = logistic(X, (rul <= HORIZON).astype(float))

print("\none error, two directions (PHM08 score per unit):")
for d in (-10, 10, -30, 30):
    print("  predicted %+d cycles from the truth: score %.2f" % (d, phm08(d)))

# Test snapshots: each test unit is cut off at a random cycle before failure.
cut = [int(rng.integers(int(0.5 * life), life)) for _, life in test]
Xt = np.vstack([features(s)[c - 1] for (s, _), c in zip(test, cut)])
true = np.array([life - c for (_, life), c in zip(test, cut)])
print("\nRUL regression on %d truncated test units (true RUL %d to %d):" % (len(test), true.min(), true.max()))
for name, w in (("linear target", w_lin), ("capped target (125)", w_cap)):
    pred = np.maximum(Xt @ w, 0)
    d = pred - true
    near = true <= CAP
    print("  %-20s RMSE all %.1f, RMSE where true RUL <= %d: %.1f, PHM08 score %.0f, late predictions %d"
          % (name, np.sqrt(np.mean(d ** 2)), CAP, np.sqrt(np.mean(d[near] ** 2)), phm08(d).sum(), int(np.sum(d > 0))))

print("\nwill it fail within %d cycles? (test snapshots)" % HORIZON)
pos = true <= HORIZON
for name, flag in (("logistic classifier, p >= 0.5", 1 / (1 + np.exp(-Xt @ w_clf)) >= 0.5),
                   ("capped regressor, RUL <= 30", Xt @ w_cap <= HORIZON)):
    tp = int(np.sum(flag & pos))
    print("  %-30s flagged %2d, true positives %2d of %d, precision %.2f, recall %.2f"
          % (name, int(flag.sum()), tp, int(pos.sum()), tp / max(flag.sum(), 1), tp / pos.sum()))

# Censoring: watch a new fleet for 200 cycles; units still running are censored.
obs = np.array([life for _, life in fleet(300)])
end = 200
event = obs <= end
time = np.minimum(obs, end)
km, surv = [], 1.0
for t in np.unique(time[event]):
    surv *= 1 - np.sum((time == t) & event) / np.sum(time >= t)
    km.append((t, surv))
km_median = next(t for t, s in km if s <= 0.5)
print("\ncensoring: 300 new units watched for %d cycles, %d failed, %d still running"
      % (end, int(event.sum()), int((~event).sum())))
print("  true mean life %.1f, true median %.0f" % (obs.mean(), np.median(obs)))
print("  mean of failed units only %.1f; censored times counted as failures %.1f"
      % (obs[event].mean(), time.mean()))
print("  Kaplan-Meier median %d" % km_median)

# Maintenance policies on the test fleet: cost per 1000 operating cycles.
C_FAIL, C_PLAN = 10.0, 1.0


def run(units, policy, param):
    cost = cycles = fails = waste = 0
    for s, life in units:
        if policy == "fail":
            stop = life + 1
        elif policy == "fixed":
            stop = param
        else:
            ok = np.nonzero(np.maximum(features(s)[WIN:] @ w_cap, 0) <= param)[0]
            stop = ok[0] + WIN + 1 if len(ok) else life + 1
        if stop <= life:
            cost, cycles, waste = cost + C_PLAN, cycles + stop, waste + life - stop
        else:
            cost, cycles, fails = cost + C_FAIL, cycles + life, fails + 1
    return 1000 * cost / cycles, fails, waste / len(units)


tau = min(range(60, 300), key=lambda k: run(train, "fixed", k)[0])
k_star = min(range(0, 80, 2), key=lambda k: run(valid, "rul", k)[0])
print("\nmaintenance policies on %d test units (failure costs %.0f, planned job %.0f):" % (len(test), C_FAIL, C_PLAN))
for name, pol, par in (("run to failure", "fail", None),
                       ("fixed interval, every %d cycles" % tau, "fixed", tau),
                       ("act when predicted RUL <= %d" % k_star, "rul", k_star)):
    rate, fails, waste = run(test, pol, par)
    print("  %-34s cost per 1000 cycles %.2f, failures %3d, unused life per unit %.1f" % (name, rate, fails, waste))
