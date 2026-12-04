# Detecting data drift with two-sample tests, on synthetic data only.
# KS, chi-square, MMD and PSI are written out by hand with numpy and math.
import math
import numpy as np

rng = np.random.default_rng(2019)


def ks_stat(a, b):
    # largest gap between the two empirical CDFs (continuous data, no ties)
    order = np.argsort(np.concatenate([a, b]))
    steps = np.where(order < len(a), 1 / len(a), -1 / len(b))
    return np.abs(np.cumsum(steps)).max()


def ks_pvalue(d, n, m):
    # asymptotic Kolmogorov distribution with effective sample size n*m/(n+m)
    lam = math.sqrt(n * m / (n + m)) * d
    if lam < 0.2:
        return 1.0
    s = sum((-1) ** (k - 1) * math.exp(-2 * k * k * lam * lam) for k in range(1, 21))
    return min(1.0, max(0.0, 2 * s))


def chi2_sf(x, df):
    # upper tail of the chi-square distribution via the regularized gamma series
    a, h = df / 2, x / 2
    if h <= 0:
        return 1.0
    term = math.exp(-h + a * math.log(h) - math.lgamma(a + 1))
    total, k = term, 0
    while term > 1e-15 * total:
        k += 1
        term *= h / (a + k)
        total += term
    return max(0.0, 1.0 - total)


def chi2_test(ca, cb):
    # homogeneity test on a 2 x C table of category counts
    table = np.array([ca, cb], dtype=float)
    expected = table.sum(1, keepdims=True) * table.sum(0, keepdims=True) / table.sum()
    stat = ((table - expected) ** 2 / expected).sum()
    return chi2_sf(stat, table.shape[1] - 1)


def mmd_pvalue(x, y, perms, rng):
    # unbiased squared MMD, Gaussian kernel with the median heuristic, permutation p-value
    z = np.vstack([x, y])
    d2 = ((z[:, None, :] - z[None, :, :]) ** 2).sum(-1)
    sigma2 = np.median(d2[np.triu_indices(len(z), 1)])
    K = np.exp(-d2 / sigma2)
    np.fill_diagonal(K, 0.0)
    n, m = len(x), len(y)
    labels = np.array([1.0] * n + [0.0] * m)
    s = np.array([labels] + [rng.permutation(labels) for _ in range(perms)]).T
    ks, kt = K @ s, K @ (1 - s)
    stats = ((s * ks).sum(0) / (n * (n - 1)) + ((1 - s) * kt).sum(0) / (m * (m - 1))
             - 2 * (s * kt).sum(0) / (n * m))
    return np.mean(stats[1:] >= stats[0])


def psi(ref, cur, edges):
    # population stability index on bins fixed from the reference sample
    p = np.histogram(ref, edges)[0] / len(ref)
    q = np.histogram(cur, edges)[0] / len(cur)
    p, q = np.maximum(p, 1e-6), np.maximum(q, 1e-6)
    return float(((q - p) * np.log(q / p)).sum())


print("1. KS test power at alpha = 0.05 (300 trials; both samples of size n)")
print("   shift (sd)    n=50  n=200  n=1000  n=5000")
for delta in [0.0, 0.1, 0.2, 0.5]:
    row = []
    for n in [50, 200, 1000, 5000]:
        hits = 0
        for _ in range(300):
            a, b = rng.normal(0, 1, n), rng.normal(delta, 1, n)
            hits += ks_pvalue(ks_stat(a, b), n, n) < 0.05
        row.append(hits / 300)
    print("   %4.1f        " % delta + "  ".join("%5.2f" % r for r in row))

a, b = rng.normal(0, 1, 200000), rng.normal(0.02, 1, 200000)
d = ks_stat(a, b)
print("   tiny shift 0.02 sd, n = 200000: KS = %.4f, p = %.1e" % (d, ks_pvalue(d, 200000, 200000)))

print()
print("2. Chi-square test on a 4-category feature (300 trials)")
p_ref, p_new = [0.4, 0.3, 0.2, 0.1], [0.36, 0.3, 0.22, 0.12]
for n in [200, 1000, 5000]:
    hits = sum(chi2_test(rng.multinomial(n, p_ref), rng.multinomial(n, p_new)) < 0.05 for _ in range(300))
    nulls = sum(chi2_test(rng.multinomial(n, p_ref), rng.multinomial(n, p_ref)) < 0.05 for _ in range(300))
    print("   n = %4d: power %.2f, false-alarm rate %.2f" % (n, hits / 300, nulls / 300))

print()
print("3. Correlation change with unchanged marginals (n = 200, 100 trials)")
for rho in [0.0, 0.6]:
    cov = np.array([[1, rho], [rho, 1]])
    ks_hits = mmd_hits = 0
    for _ in range(100):
        x = rng.normal(0, 1, (200, 2))
        y = rng.multivariate_normal([0, 0], cov, 200)
        pmin = min(ks_pvalue(ks_stat(x[:, j], y[:, j]), 200, 200) for j in range(2))
        ks_hits += pmin < 0.05 / 2  # Bonferroni over the two features
        mmd_hits += mmd_pvalue(x, y, 100, rng) < 0.05
    print("   rho = %.1f: per-feature KS + Bonferroni %.2f, MMD %.2f" % (rho, ks_hits / 100, mmd_hits / 100))

print()
print("4. PSI with 10 decile bins from a reference sample of 5000")
ref = rng.normal(0, 1, 5000)
edges = np.concatenate([[-np.inf], np.quantile(ref, np.linspace(0.1, 0.9, 9)), [np.inf]])
for n in [100, 1000, 100000]:
    vals = [psi(ref, rng.normal(0, 1, n), edges) for _ in range(100)]
    print("   no shift, n = %6d: mean PSI %.3f, 95th percentile %.3f" % (n, np.mean(vals), np.quantile(vals, 0.95)))
for delta in [0.1, 0.25, 0.5]:
    print("   shift %.2f sd, n = 100000: PSI %.3f" % (delta, psi(ref, rng.normal(delta, 1, 100000), edges)))

print()
print("5. Fifty features, KS on each, n = 500 per sample (200 checks)")
for drifted in [0, 5]:
    any_alarm = {"none": 0, "bonferroni": 0, "bh": 0}
    true_hits = {"none": 0, "bonferroni": 0, "bh": 0}
    false_hits = {"none": 0, "bonferroni": 0, "bh": 0}
    for _ in range(200):
        shift = np.zeros(50)
        shift[:drifted] = 0.2
        ps = np.array([ks_pvalue(ks_stat(rng.normal(0, 1, 500), rng.normal(s, 1, 500)), 500, 500) for s in shift])
        order = np.argsort(ps)
        passed = np.nonzero(ps[order] <= 0.05 * np.arange(1, 51) / 50)[0]
        bh = np.zeros(50, bool)
        if len(passed):
            bh[order[: passed.max() + 1]] = True
        for name, rej in [("none", ps < 0.05), ("bonferroni", ps < 0.05 / 50), ("bh", bh)]:
            any_alarm[name] += rej.any()
            true_hits[name] += rej[:drifted].sum()
            false_hits[name] += rej[drifted:].sum()
    print("   %d drifted features:" % drifted)
    for name in ["none", "bonferroni", "bh"]:
        print("     %-10s checks with any alarm %.2f, drifted found %.2f, false alarms per check %.2f"
              % (name, any_alarm[name] / 200, true_hits[name] / 200, false_hits[name] / 200))

print()
print("6. Does drift hurt? Label depends only on x1 (y = 1 roughly when 0 < x1 < 1.5)")


def sample(n, m1, m2):
    x = np.column_stack([rng.normal(m1, 1, n), rng.normal(m2, 1, n)])
    p = 1 / (1 + np.exp(-8 * x[:, 0])) / (1 + np.exp(-8 * (1.5 - x[:, 0])))
    return x, (rng.uniform(0, 1, n) < p).astype(float)


xr, yr = sample(20000, 0.0, 0.0)
X = np.c_[np.ones(len(xr)), xr]
w = np.zeros(3)
for _ in range(25):  # Newton steps for a linear logistic model
    p = 1 / (1 + np.exp(-X @ w))
    w -= np.linalg.solve(X.T @ ((p * (1 - p))[:, None] * X) + 1e-6 * np.eye(3), X.T @ (p - yr))
for name, m1, m2 in [("reference", 0.0, 0.0), ("x2 shifted 2.0 sd", 0.0, 2.0), ("x1 shifted 0.5 sd", 0.5, 0.0)]:
    x, y = sample(20000, m1, m2)
    acc = np.mean(((np.c_[np.ones(len(x)), x] @ w) > 0) == (y == 1))
    print("   %-18s KS(x1) %.3f  KS(x2) %.3f  accuracy %.3f"
          % (name, ks_stat(xr[:, 0], x[:, 0]), ks_stat(xr[:, 1], x[:, 1]), acc))
