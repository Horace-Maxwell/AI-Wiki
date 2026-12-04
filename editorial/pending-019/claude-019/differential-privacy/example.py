# Differential privacy on synthetic data: the Laplace mechanism, its error,
# composition, post-processing, and DP-SGD with a moments accountant.
import math
import numpy as np

rng = np.random.default_rng(2016)


def laplace_count(true_count, eps, size):
    return true_count + rng.laplace(0.0, 1.0 / eps, size)  # sensitivity 1


print("1. Laplace mechanism on a counting query (synthetic survey of 1,000 people)")
has_trait = rng.uniform(0, 1, 1000) < 0.3
c = int(has_trait.sum())  # dataset D
c_nb = c - 1              # neighbour D': one person with the trait removed
eps = 0.5
a = laplace_count(c, eps, 1_000_000)
b = laplace_count(c_nb, eps, 1_000_000)
ratios = []
for t in np.arange(c - 8, c + 8.5, 0.5):
    pa, pb = np.mean(a > t), np.mean(b > t)
    ratios.append(max(pa / pb, (1 - pb) / (1 - pa)))
print("  true count in D = %d, in D' = %d, epsilon = %.1f" % (c, c_nb, eps))


def mass(lo, hi, scale):  # Pr[lo < Y <= hi] for Y ~ Laplace(0, scale), no cancellation
    above = 0.5 * (np.exp(-np.maximum(lo, 0) / scale) - np.exp(-np.maximum(hi, 0) / scale))
    below = 0.5 * (np.exp(np.minimum(hi, 0) / scale) - np.exp(np.minimum(lo, 0) / scale))
    return above + below


ts = np.arange(c - 8, c + 8.5, 0.5)
up_a, up_b = mass(ts - c, np.inf, 1 / eps), mass(ts - c_nb, np.inf, 1 / eps)
exact = np.max(np.maximum(up_a / up_b, (1 - up_b) / (1 - up_a)))
print("  largest Pr ratio over 33 events 'output > t': sampled %.3f, exact %.3f (bound e^eps = %.3f)"
      % (max(ratios), exact, math.exp(eps)))
print("  same check after rounding and clamping to 0..1000 (exact):", end=" ")


def rounded_pmf(true_count, eps, js):
    lo = np.where(js == 0, -np.inf, js - 0.5) - true_count     # below 0 is reported as 0
    hi = np.where(js == js[-1], np.inf, js + 0.5) - true_count  # above 1000 as 1000
    return mass(lo, hi, 1.0 / eps)


js = np.arange(0, 1001)
pa, pb = rounded_pmf(c, eps, js), rounded_pmf(c_nb, eps, js)
ok = (pa > 1e-300) & (pb > 1e-300)
print("max ratio %.3f" % np.max(np.maximum(pa[ok] / pb[ok], pb[ok] / pa[ok])))

print("\n2. Error of one noisy count versus epsilon (Laplace scale 1/epsilon)")
print("  epsilon  mean |error|  theory 1/eps  95% bound ln(20)/eps")
for e in [0.1, 0.5, 1.0, 2.0]:
    err = np.abs(laplace_count(c, e, 200_000) - c)
    print("  %5.1f  %10.2f  %12.2f  %12.2f" % (e, err.mean(), 1 / e, math.log(20) / e))

print("\n3. Sequential composition: repeating the same query k times at epsilon 0.5 each")
print("  k  total eps  error of the average  best-test accuracy  bound e^E/(1+e^E)")
for k in [1, 5, 20]:
    ans_d = laplace_count(c, eps, (100_000, k))
    ans_nb = laplace_count(c_nb, eps, (100_000, k))
    err = np.abs(ans_d.mean(axis=1) - c).mean()

    def says_d(ans):  # likelihood-ratio test: is the data D or D'?
        return (np.abs(ans - c_nb) - np.abs(ans - c)).sum(axis=1) > 0

    acc = 0.5 * says_d(ans_d).mean() + 0.5 * (1 - says_d(ans_nb).mean())
    tot = k * eps
    print("  %2d  %8.1f  %18.2f  %17.3f  %16.3f"
          % (k, tot, err, acc, math.exp(tot) / (1 + math.exp(tot))))
print("  splitting a total budget of 1.0 over k queries instead:")
for k in [1, 5, 20]:
    err = np.abs(laplace_count(c, 1.0 / k, 200_000) - c).mean()
    print("    k = %2d -> epsilon %.2f per query, mean |error| per answer %.2f" % (k, 1 / k, err))

print("\n4. Gaussian mechanism (sensitivity 1, delta = 1e-5)")
for e in [0.5, 0.9]:
    sigma = math.sqrt(2 * math.log(1.25 / 1e-5)) / e
    print("  epsilon %.1f -> sigma %.2f (Laplace scale for the same epsilon: %.2f)" % (e, sigma, 1 / e))


def log_moment(q, sigma, lam):
    z = np.linspace(-30 * sigma, 30 * sigma + 1, 120001)
    dz = z[1] - z[0]
    l0 = -z ** 2 / (2 * sigma ** 2)
    l1 = -(z - 1) ** 2 / (2 * sigma ** 2)
    lmix = np.logaddexp(math.log1p(-q) + l0, math.log(q) + l1)
    const = -0.5 * math.log(2 * math.pi * sigma ** 2)

    def log_integral(f):
        m = f.max()
        return m + math.log(np.sum(np.exp(f - m)) * dz)

    e1 = log_integral(const + l0 + lam * (l0 - lmix))
    e2 = log_integral(const + lmix + lam * (lmix - l0))
    return max(e1, e2)


def moments_epsilon(q, sigma, steps, delta):
    if sigma == 0:
        return math.inf
    return min((steps * log_moment(q, sigma, lam) + math.log(1 / delta)) / lam
               for lam in range(1, 33))


print("\n5. Moments accountant check: q = 0.01, sigma = 4, delta = 1e-5")
for epochs in [100, 400]:
    print("  %d epochs (T = %d steps): epsilon = %.2f"
          % (epochs, epochs * 100, moments_epsilon(0.01, 4, epochs * 100, 1e-5)))

print("\n6. DP-SGD logistic regression (synthetic, 20 features, 1,000 training rows)")
d, n = 20, 1000
w_true = rng.normal(0, 1, d) * (np.arange(d) < 10)
w_true *= 2 / np.linalg.norm(w_true)
X = rng.normal(0, 1, (n + 5000, d))
y = (rng.uniform(0, 1, n + 5000) < 1 / (1 + np.exp(-X @ w_true))).astype(float)
Xtr, ytr, Xte, yte = X[:n], y[:n], X[n:], y[n:]
q, steps, clip, lr, delta = 0.02, 500, 1.0, 0.5, 1e-5
print("  lot sampling q = %.2f (expected lot 20), T = %d steps (10 epochs), clip C = %.1f"
      % (q, steps, clip))
print("  noise sigma  epsilon (delta 1e-5)  test accuracy (mean of 5 runs)")
for sigma in [0.0, 0.5, 1.0, 2.0, 4.0, 8.0]:
    accs = []
    for seed in range(5):
        r = np.random.default_rng(100 + seed)
        w = np.zeros(d)
        for t in range(steps):
            lot = np.flatnonzero(r.uniform(0, 1, n) < q)
            p = 1 / (1 + np.exp(-Xtr[lot] @ w))
            g = (p - ytr[lot])[:, None] * Xtr[lot]          # per-example gradients
            norms = np.linalg.norm(g, axis=1)
            g = g / np.maximum(1.0, norms / clip)[:, None]  # clip each one
            noisy = (g.sum(axis=0) + r.normal(0, sigma * clip, d)) / (q * n)
            w -= lr * noisy
        accs.append(np.mean(((Xte @ w) > 0) == (yte == 1)))
    e = moments_epsilon(q, sigma, steps, delta)
    print("  %5.1f  %18s  %18.3f" % (sigma, "inf" if e == math.inf else "%.2f" % e, np.mean(accs)))
bayes = np.mean(((Xte @ w_true) > 0) == (yte == 1))
print("  accuracy of the true model on the same test rows: %.3f" % bayes)
