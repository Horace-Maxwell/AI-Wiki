# Forecasting a synthetic monthly series: baselines, exponential smoothing,
# a lag-feature regression, a rolling-origin backtest, interval coverage,
# and one global model trained across many short series. All data are synthetic.
import numpy as np

M = 12  # seasonal period (months)


def make_series(rng, n, level=100.0, slope=0.3, amp=12.0, phi=0.5, sd=4.0):
    t = np.arange(n)
    season = amp * np.sin(2 * np.pi * t / M) + 0.4 * amp * np.cos(4 * np.pi * t / M)
    noise = np.zeros(n)
    e = rng.normal(0.0, sd, n)
    for i in range(n):
        noise[i] = (phi * noise[i - 1] if i else 0.0) + e[i]
    return level + slope * t + season + noise


def f_mean(y, h):
    return np.full(h, y.mean())


def f_naive(y, h):
    return np.full(h, y[-1])


def f_snaive(y, h):
    return np.array([y[len(y) - M + (j % M)] for j in range(h)])


def f_drift(y, h):
    return y[-1] + np.arange(1, h + 1) * (y[-1] - y[0]) / (len(y) - 1)


def ses_run(y, a):
    level, sse = y[0], 0.0
    for v in y[1:]:
        sse += (v - level) ** 2
        level = a * v + (1 - a) * level
    return level, sse


def f_ses(y, h):
    best = min((ses_run(y, a)[1], a) for a in np.linspace(0.05, 1.0, 20))
    return np.full(h, ses_run(y, best[1])[0])


def hw_run(y, a, b, g):
    level = y[:M].mean()
    trend = (y[M:2 * M].mean() - y[:M].mean()) / M
    s = list(y[:M] - level)
    sse, res = 0.0, []
    for t in range(M, len(y)):
        fc = level + trend + s[t - M]
        res.append(y[t] - fc)
        sse += res[-1] ** 2
        new_level = a * (y[t] - s[t - M]) + (1 - a) * (level + trend)
        s.append(g * (y[t] - level - trend) + (1 - g) * s[t - M])
        trend = b * (new_level - level) + (1 - b) * trend
        level = new_level
    return level, trend, s, sse, np.array(res)


GRID = [(a, b, g) for a in (0.1, 0.2, 0.4, 0.6) for b in (0.01, 0.05, 0.1)
        for g in (0.05, 0.1, 0.3)]


def f_hw(y, h, return_sd=False):
    best = min(GRID, key=lambda p: hw_run(y, *p)[3])
    level, trend, s, _, res = hw_run(y, *best)
    n = len(y)
    fc = np.array([level + (j + 1) * trend + s[n - M + (j % M)] for j in range(h)])
    return (fc, res.std(ddof=1)) if return_sd else fc


def lag_design(y, start):
    rows = [[1.0, t, y[t - 1], y[t - M]] for t in range(start, len(y))]
    return np.array(rows), y[start:]


def f_lagreg(y, h):
    X, target = lag_design(y, M)
    beta = np.linalg.lstsq(X, target, rcond=None)[0]
    path = list(y)
    for j in range(h):
        t = len(path)
        path.append(beta @ np.array([1.0, t, path[t - 1], path[t - M]]))
    return np.array(path[len(y):])


METHODS = {"mean": f_mean, "naive": f_naive, "drift": f_drift,
           "seasonal naive": f_snaive, "SES": f_ses, "Holt-Winters": f_hw,
           "lag regression": f_lagreg}

rng = np.random.default_rng(2019)
y = make_series(rng, 144)
H = 12
scale = np.mean(np.abs(y[M:96] - y[:96 - M]))  # seasonal-naive in-sample MAE

print("1. Single split: train on months 1-132, test on 133-144")
for name, f in METHODS.items():
    err = y[132:] - f(y[:132], H)
    print(f"   {name:15s} MAE {np.mean(np.abs(err)):6.2f}")
a_ses = min((ses_run(y[:132], a)[1], a) for a in np.linspace(0.05, 1.0, 20))[1]
p_hw = min(GRID, key=lambda p: hw_run(y[:132], *p)[3])
print(f"   fitted SES alpha {a_ses:.2f}; Holt-Winters (alpha, beta, gamma) {p_hw}")

print(f"   MASE scale (seasonal-naive MAE on months 1-96): {scale:.2f}")
print("2. Rolling origin: 13 origins (months 96, 99, ..., 132), horizons 1-12")
origins = list(range(96, 133, 3))
errs = {name: [] for name in METHODS}
for o in origins:
    for name, f in METHODS.items():
        errs[name].append(y[o:o + H] - f(y[:o], H))
for name in METHODS:
    e = np.abs(np.array(errs[name]))
    print(f"   {name:15s} MAE {e.mean():6.2f}  MASE {e.mean() / scale:5.2f}"
          f"  h=1 {e[:, 0].mean():5.2f}  h=12 {e[:, -1].mean():5.2f}")
wins = {name: 0 for name in METHODS}
for i in range(len(origins)):
    best = min(METHODS, key=lambda nm: np.mean(np.abs(errs[nm][i])))
    wins[best] += 1
print("   origins won:", {k: v for k, v in wins.items() if v})

print("3. 80% intervals, empirical coverage over the 13 origins")
z = 1.2816
cover = {"snaive, sd*sqrt(k+1)": [], "HW, flat 1-step sd": []}
for o in origins:
    tr, te = y[:o], y[o:o + H]
    res = tr[M:] - tr[:-M]
    sd = np.sqrt(np.sum(res ** 2) / (len(res) - 1))
    k = np.arange(H) // M
    fc = f_snaive(tr, H)
    cover["snaive, sd*sqrt(k+1)"].append(np.abs(te - fc) <= z * sd * np.sqrt(k + 1))
    fc, sd1 = f_hw(tr, H, return_sd=True)
    cover["HW, flat 1-step sd"].append(np.abs(te - fc) <= z * sd1)
for name, c in cover.items():
    c = np.array(c)
    print(f"   {name:22s} all {c.mean():.3f}  h=1-3 {c[:, :3].mean():.3f}"
          f"  h=10-12 {c[:, 9:].mean():.3f}")

print("4. Local vs global lag regression on 60 short series (36 months each)")
rng2 = np.random.default_rng(7)
local_err, global_err, snaive_err = [], [], []
series = []
for i in range(60):
    s = make_series(rng2, 48, level=rng2.uniform(50, 500), slope=0.0,
                    amp=rng2.uniform(5, 15), sd=rng2.uniform(3, 6))
    series.append(s / s[:36].mean())
Xg, yg = [], []
for s in series:
    X, t = lag_design(s[:36], M)
    Xg.append(X[:, [0, 2, 3]])
    yg.append(t)
beta_g = np.linalg.lstsq(np.vstack(Xg), np.concatenate(yg), rcond=None)[0]
for s in series:
    tr, te = s[:36], s[36:]
    X, t = lag_design(tr, M)
    beta_l = np.linalg.lstsq(X[:, [0, 2, 3]], t, rcond=None)[0]
    for beta, store in ((beta_l, local_err), (beta_g, global_err)):
        path = list(tr)
        for j in range(12):
            n = len(path)
            path.append(beta @ np.array([1.0, path[n - 1], path[n - M]]))
        store.append(np.mean(np.abs(te - np.array(path[36:]))))
    snaive_err.append(np.mean(np.abs(te - f_snaive(tr, 12))))
print(f"   mean MAE (scaled units): local {np.mean(local_err):.4f}"
      f"  global {np.mean(global_err):.4f}  seasonal naive {np.mean(snaive_err):.4f}")
print(f"   global better than local on {np.sum(np.array(global_err) < np.array(local_err))}"
      f" of 60 series; global coefficients {np.round(beta_g, 3)}")
