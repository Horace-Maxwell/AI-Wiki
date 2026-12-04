# Demand forecasting for decisions, on synthetic data: intermittent demand and
# Croston's method, coherent forecasts on a small hierarchy, sales censored by
# stock-outs, and a newsvendor order quantity taken from a forecast quantile.
import math
import numpy as np

rng = np.random.default_rng(42)


def ses_path(x, a, start):
    f, out = start, []
    for v in x:
        out.append(f)
        f = a * v + (1 - a) * f
    return np.array(out), f


def croston(y, a):
    q = a_int = None
    gap, fc = 1, []
    for v in y:
        fc.append(np.nan if q is None else q / a_int)
        if v > 0:
            if q is None:
                q, a_int = v, gap
            else:
                q = a * v + (1 - a) * q
                a_int = a * gap + (1 - a) * a_int
            gap = 1
        else:
            gap += 1
    return np.array(fc), q / a_int


print("1. Intermittent demand: P(sale)=0.25, size 1+Poisson(3), true mean 1.00/day")
a = 0.1
reps, n = 400, 200
ses_last, cro_last, ses_err, cro_err, zero_err = [], [], [], [], []
for r in range(reps):
    occ = rng.random(n + 28) < 0.25
    y = np.where(occ, 1 + rng.poisson(3, n + 28), 0).astype(float)
    tr, te = y[:n], y[n:]
    _, s_f = ses_path(tr, a, tr[:20].mean())
    _, c_f = croston(tr, a)
    ses_last.append(s_f)
    cro_last.append(c_f)
    ses_err.append(np.mean((te - s_f) ** 2))
    cro_err.append(np.mean((te - c_f) ** 2))
    zero_err.append((np.mean(np.abs(te - 0.0)), np.mean(np.abs(te - 1.0))))
print(f"   share of zero days in one series: {np.mean(y == 0):.2f}")
print(f"   mean forecast  SES {np.mean(ses_last):.3f}   Croston {np.mean(cro_last):.3f}")
print(f"   sd of forecast SES {np.std(ses_last):.3f}   Croston {np.std(cro_last):.3f}")
print(f"   test MSE       SES {np.mean(ses_err):.3f}   Croston {np.mean(cro_err):.3f}")
z = np.array(zero_err)
print(f"   test MAE of always-0 {z[:, 0].mean():.3f} vs always-1 (the mean) {z[:, 1].mean():.3f}")

print("2. Hierarchy Total = A + B, A = AA + AB, B = BA + BB (quarterly, 16 years)")
S = np.array([[1, 1, 1, 1], [1, 1, 0, 0], [0, 0, 1, 1],
              [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)
names = ["Total", "A", "B", "AA", "AB", "BA", "BB"]
T, m = 64, 4
t = np.arange(T)
phase = np.array([0.0, 0.3, np.pi, np.pi + 0.3])
base_lvl = np.array([60.0, 40.0, 50.0, 30.0])
amp = np.array([12.0, 8.0, 10.0, 6.0])
bottom = np.zeros((T, 4))
for j in range(4):
    lvl = base_lvl[j] + np.cumsum(rng.normal(0, 1.0, T))
    bottom[:, j] = lvl + amp[j] * np.cos(2 * np.pi * t / m + phase[j]) + rng.normal(0, 6.0, T)
Y = bottom @ S.T


def seasonal_ses(x, h):
    seas = np.array([x[k::m].mean() for k in range(m)]) - x.mean()
    adj = x - seas[np.arange(len(x)) % m]
    best = None
    for a_ in np.linspace(0.05, 0.95, 19):
        fit, last = ses_path(adj, a_, adj[:m].mean())
        sse = np.sum((adj[m:] - fit[m:]) ** 2)
        if best is None or sse < best[0]:
            best = (sse, last, adj - fit)
    fc = best[1] + seas[(len(x) + np.arange(h)) % m]
    return fc, best[2][m:]


def reconcile(yhat, W):
    Wi = np.linalg.inv(W)
    G = np.linalg.solve(S.T @ Wi @ S, S.T @ Wi)
    return S @ G @ yhat


H = 4
methods = ["base", "bottom-up", "top-down", "OLS", "WLS (structural)", "MinT (sample)"]
sq = {k: [] for k in methods}
incoh = []
for o in range(40, T - H + 1):
    base, resid = [], []
    for i in range(7):
        fc, res = seasonal_ses(Y[:o, i], H)
        base.append(fc)
        resid.append(res)
    base = np.array(base)
    R = np.array(resid)
    W1 = R @ R.T / R.shape[1]
    incoh.append(np.mean(np.abs(base[0] - base[3:].sum(0))))
    props = (Y[:o, 3:] / Y[:o, [0]]).mean(0)
    out = {"base": base, "bottom-up": S @ base[3:],
           "top-down": S @ (props[:, None] * base[[0]]),
           "OLS": reconcile(base, np.eye(7)),
           "WLS (structural)": reconcile(base, np.diag(S.sum(1))),
           "MinT (sample)": reconcile(base, W1)}
    actual = Y[o:o + H].T
    for k in methods:
        sq[k].append((actual - out[k]) ** 2)
print(f"   21 origins, horizon 1-4; mean |Total - sum of bottom| in base forecasts {np.mean(incoh):.2f}")
print("   RMSE           Total     A       B     bottom(avg)")
for k in methods:
    e = np.array(sq[k]).mean(axis=(0, 2))
    print(f"   {k:16s} {np.sqrt(e[0]):6.2f} {np.sqrt(e[1]):6.2f} {np.sqrt(e[2]):6.2f}"
          f" {np.sqrt(e[3:]).mean():7.2f}")

print("3. Stock-outs censor sales: daily demand Poisson(30), stock 30 units/day")
lam, stock, days = 30.0, 30, 365
d = rng.poisson(lam, days)
sales = np.minimum(d, stock)
out_days = sales >= stock
print(f"   mean true demand {d.mean():.2f}; mean sales {sales.mean():.2f};"
      f" stock-out days {out_days.mean():.2f}")
print(f"   mean sales on days without a stock-out {sales[~out_days].mean():.2f}")


def pois_logpmf(k, mu):
    return k * math.log(mu) - mu - math.lgamma(k + 1)


def pois_sf(k, mu):
    return 1.0 - sum(math.exp(pois_logpmf(i, mu)) for i in range(k))


grid = np.arange(20.0, 40.0001, 0.01)
ll = []
for mu in grid:
    tail = math.log(pois_sf(stock, mu))
    ll.append(sum(pois_logpmf(int(v), mu) for v in sales[~out_days]) + out_days.sum() * tail)
mu_hat = grid[int(np.argmax(ll))]
print(f"   censored-Poisson estimate of mean demand {mu_hat:.2f}")

print("4. Newsvendor: price 4, unit cost 1, no salvage -> cu=3, co=1, fractile 0.75")
cu, co = 3.0, 1.0
fr = cu / (cu + co)


def pois_quantile(p, mu):
    k, c = 0, math.exp(-mu)
    while c < p:
        k += 1
        c += math.exp(pois_logpmf(k, mu))
    return k


def exp_cost(q, mu):
    ks = np.arange(0, 120)
    pmf = np.exp([pois_logpmf(int(k), mu) for k in ks])
    return float(np.sum(pmf * (co * np.maximum(q - ks, 0) + cu * np.maximum(ks - q, 0))))


def fill(q, mu):
    ks = np.arange(0, 120)
    pmf = np.exp([pois_logpmf(int(k), mu) for k in ks])
    return float(np.sum(pmf * np.minimum(ks, q)) / mu)


choices = {"order the mean (30)": 30,
           "0.75-quantile of true demand": pois_quantile(fr, lam),
           "0.75-quantile from raw sales mean": pois_quantile(fr, sales.mean()),
           "0.75-quantile from censored fit": pois_quantile(fr, mu_hat)}
for k, q in choices.items():
    print(f"   {k:34s} q={q:3d}  expected cost {exp_cost(q, lam):5.3f}  fill rate {fill(q, lam):.3f}")
qs = range(20, 45)
best_q = min(qs, key=lambda q: exp_cost(q, lam))
print(f"   cost-minimising q by search: {best_q}")
