import numpy as np

# Synthetic study of the bootstrap particle filter on the scalar benchmark model
# used by Gordon, Salmond and Smith (1993, eqs. 9-10). Everything is simulated.
Q, R, T = 10.0, 1.0, 50


def f(x, k):
    return 0.5 * x + 25.0 * x / (1.0 + x * x) + 8.0 * np.cos(1.2 * (k - 1))


def h(x):
    return x * x / 20.0


def simulate(seed):
    rng = np.random.default_rng(seed)
    x, xs, ys = 0.1, [], []
    for k in range(1, T + 1):
        x = f(x, k) + rng.normal(0.0, np.sqrt(Q))
        xs.append(x)
        ys.append(h(x) + rng.normal(0.0, np.sqrt(R)))
    return np.array(xs), np.array(ys)


def ess(w):
    return 1.0 / np.sum(w * w)


def systematic(w, u1):
    n = len(w)
    points = u1 + np.arange(n) / n
    idx = np.searchsorted(np.cumsum(w), points)
    return np.minimum(idx, n - 1)


def particle_filter(ys, n, seed, mode):
    rng = np.random.default_rng(seed)
    x = rng.normal(0.0, np.sqrt(2.0), n)
    w = np.full(n, 1.0 / n)
    out = {"mean": [], "lo": [], "hi": [], "ess": [], "distinct": [], "pos": []}
    for k in range(1, T + 1):
        x = f(x, k) + rng.normal(0.0, np.sqrt(Q), n)
        logl = -0.5 * (ys[k - 1] - h(x)) ** 2 / R
        w = w * np.exp(logl - logl.max())
        w = w / w.sum()
        order = np.argsort(x)
        cdf = np.cumsum(w[order])
        out["mean"].append(np.sum(w * x))
        out["lo"].append(x[order][np.searchsorted(cdf, 0.025)])
        out["hi"].append(x[order][min(np.searchsorted(cdf, 0.975), n - 1)])
        out["ess"].append(ess(w))
        out["pos"].append(np.sum(w[x > 0]))
        if mode == "always" or (mode == "adaptive" and ess(w) < n / 2):
            idx = systematic(w, rng.uniform(0.0, 1.0 / n))
            x, w = x[idx], np.full(n, 1.0 / n)
        out["distinct"].append(len(np.unique(x)))
    return {key: np.array(v) for key, v in out.items()}


def ekf(ys):
    m, P = 0.0, 2.0
    means, lo, hi = [], [], []
    for k in range(1, T + 1):
        F = 0.5 + 25.0 * (1.0 - m * m) / (1.0 + m * m) ** 2
        m, P = f(m, k), F * P * F + Q
        H = m / 10.0
        S = H * P * H + R
        K = P * H / S
        m, P = m + K * (ys[k - 1] - h(m)), (1.0 - K * H) * P
        means.append(m)
        lo.append(m - 1.96 * np.sqrt(P))
        hi.append(m + 1.96 * np.sqrt(P))
    return np.array(means), np.array(lo), np.array(hi)


def rmse(a, b):
    return float(np.sqrt(np.mean((a - b) ** 2)))


def cover(xs, lo, hi):
    return float(np.mean((xs >= lo) & (xs <= hi)))


print("1) Hand check: four normalized weights")
w4 = np.array([0.5, 0.3, 0.15, 0.05])
print("   ESS = 1/sum(w^2) = %.4f" % ess(w4))
idx4 = systematic(w4, 0.1)
print("   systematic resampling with u1=0.1: points", np.round(0.1 + np.arange(4) / 4, 3),
      "-> parents", idx4, "-> copies", np.bincount(idx4, minlength=4))

xs, ys = simulate(1)
print("\n2) One synthetic run (seed 1), T=50, N=500")
pf = particle_filter(ys, 500, 11, "always")
sis = particle_filter(ys, 500, 11, "never")
ada = particle_filter(ys, 500, 11, "adaptive")
em, elo, ehi = ekf(ys)
print("   method            RMSE   95%-interval coverage")
for name, r in [("bootstrap (SIR)", pf), ("adaptive ESS<N/2", ada), ("SIS, no resample", sis)]:
    print("   %-17s %6.2f   %.2f" % (name, rmse(r["mean"], xs), cover(xs, r["lo"], r["hi"])))
print("   %-17s %6.2f   %.2f" % ("EKF", rmse(em, xs), cover(xs, elo, ehi)))

print("\n3) Weight degeneracy without resampling (ESS out of N=500)")
for k in [1, 2, 5, 10, 50]:
    print("   k=%2d  SIS ESS %7.2f   bootstrap ESS before resampling %6.1f"
          % (k, sis["ess"][k - 1], pf["ess"][k - 1]))
print("   adaptive filter resampled at %d of %d steps" % (int(np.sum(ada["ess"] < 250)), T))

print("\n4) Sign ambiguity: y = x^2/20 cannot tell x from -x")
k = int(np.argmin(np.abs(pf["pos"] - 0.5) + (np.abs(xs) < 5) * 10)) + 1
print("   step k=%d: true x=%.2f, weight on x>0: %.3f, posterior mean %.2f"
      % (k, xs[k - 1], pf["pos"][k - 1], pf["mean"][k - 1]))
print("   bimodal steps (weight on each sign >= 0.2): %d of %d"
      % (int(np.sum((pf["pos"] > 0.2) & (pf["pos"] < 0.8))), T))

print("\n5) Distinct particle values after resampling (bootstrap, N=500)")
print("   min %d, median %d, max %d" % (pf["distinct"].min(), np.median(pf["distinct"]),
                                       pf["distinct"].max()))

print("\n6) Monte Carlo spread: 20 synthetic data sets x 1 filter run each")
data = [simulate(100 + s) for s in range(20)]
print("   method   mean RMSE  median  max     mean 95%-coverage")
for n in [50, 200, 1000]:
    runs = [particle_filter(y, n, 500 + s, "always") for s, (x, y) in enumerate(data)]
    errs = [rmse(r["mean"], x) for r, (x, y) in zip(runs, data)]
    cov = [cover(x, r["lo"], r["hi"]) for r, (x, y) in zip(runs, data)]
    print("   N=%-5d  %6.2f    %6.2f  %6.2f   %.2f" % (n, np.mean(errs), np.median(errs), np.max(errs), np.mean(cov)))
eruns = [ekf(y) for x, y in data]
eerr = [rmse(r[0], x) for r, (x, y) in zip(eruns, data)]
ecov = [cover(x, r[1], r[2]) for r, (x, y) in zip(eruns, data)]
print("   EKF      %6.2f    %6.2f  %6.2f   %.2f" % (np.mean(eerr), np.median(eerr), np.max(eerr), np.mean(ecov)))
