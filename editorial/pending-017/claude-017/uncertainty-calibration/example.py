# Calibrating predictive uncertainty on synthetic data (numpy only).
from math import erf

import numpy as np

rng = np.random.default_rng(2017)
K = 5


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def make_split(n, noise):
    z = rng.normal(0, 1.2, (n, K))  # true logits
    y = np.array([rng.choice(K, p=p) for p in softmax(z)])
    logits = 2.5 * (z + noise * rng.normal(0, 1, (n, K)))  # model: too sharp
    return logits, y, softmax(z)


def nll(p, y):
    return -np.mean(np.log(p[np.arange(len(y)), y]))


def brier(p, y):
    return np.mean(np.sum((p - np.eye(K)[y]) ** 2, axis=1))


def ece(p, y, bins=15, equal_mass=False):
    conf, correct = p.max(1), (p.argmax(1) == y).astype(float)
    if equal_mass:
        edges = np.quantile(conf, np.linspace(0, 1, bins + 1))
    else:
        edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.searchsorted(edges, conf, side="left") - 1, 0, bins - 1)
    total = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(correct[m].mean() - conf[m].mean())
    return total


def fit_temperature(logits, y):
    lo, hi = np.log(0.05), np.log(20.0)  # golden-section search on log T
    g = (np.sqrt(5) - 1) / 2
    f = lambda s: nll(softmax(logits / np.exp(s)), y)
    for _ in range(80):
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        if f(a) < f(b):
            hi = b
        else:
            lo = a
    return np.exp((lo + hi) / 2)


val_logits, val_y, _ = make_split(3000, 0.3)
test_logits, test_y, test_true = make_split(20000, 0.3)
T = fit_temperature(val_logits, val_y)
p_raw, p_ts = softmax(test_logits), softmax(test_logits / T)
print("Part 1: temperature scaling, K = 5 classes, 3000 validation, 20000 test")
print("fitted temperature T = %.3f" % T)
for name, p in [("raw", p_raw), ("scaled", p_ts), ("oracle", test_true)]:
    acc = np.mean(p.argmax(1) == test_y)
    print("%-6s accuracy %.4f  mean confidence %.4f  NLL %.4f  Brier %.4f  ECE(15) %.4f"
          % (name, acc, p.max(1).mean(), nll(p, test_y), brier(p, test_y), ece(p, test_y)))

print()
print("Part 2: ECE depends on binning and sample size")
for n in [200, 20000]:
    for label, p in [("raw", p_raw[:n]), ("scaled", p_ts[:n]), ("oracle", test_true[:n])]:
        row = " ".join("%.4f" % ece(p, test_y[:n], M) for M in [5, 15, 50, 200])
        print("n = %5d %-6s equal-width M = 5/15/50/200: %s   equal-mass M = 15: %.4f"
              % (n, label, row, ece(p, test_y[:n], 15, equal_mass=True)))
conf = np.r_[np.full(500, 0.95), np.full(500, 0.55)]
label = np.r_[np.zeros(375), np.ones(125), np.zeros(375), np.ones(125)].astype(int)
two = np.c_[conf, 1 - conf]  # class 0 is always predicted; it is right 75% of the time
print("cancellation: two groups at confidence 0.95 and 0.55, both 75%% correct; "
      "ECE with 1 bin %.4f, with 10 bins %.4f" % (ece(two, label, 1), ece(two, label, 10)))

print()
print("Part 3: proper and improper scores for an event with true probability 0.7")
for q in [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
    eb = 0.7 * (1 - q) ** 2 + 0.3 * q ** 2
    el = -(0.7 * np.log(q) + 0.3 * np.log(1 - q)) if q < 1 else np.inf
    ea = 0.7 * (1 - q) + 0.3 * q
    print("report q = %.1f  expected Brier %.3f  expected log loss %.3f  expected |q - y| %.3f"
          % (q, eb, el, ea))

print()
print("Part 4: calibration under shift (T fitted once on unshifted validation data)")
for noise in [0.3, 0.6, 0.9, 1.2]:
    lg, yy, _ = make_split(20000, noise)
    lv, yv, _ = make_split(3000, noise)
    p0, p1 = softmax(lg / T), softmax(lg / fit_temperature(lv, yv))
    print("shift noise %.1f  accuracy %.4f  ECE raw %.4f  ECE with old T %.4f  ECE with refitted T %.4f"
          % (noise, np.mean(p0.argmax(1) == yy), ece(softmax(lg), yy), ece(p0, yy), ece(p1, yy)))

print()
print("Part 5: recalibrating a regression model's quantiles (Kuleshov-style)")


def regression_split(n):
    x = rng.uniform(0, 1, n)
    y = 2 * x + rng.normal(0, 1, n) * (0.2 + 0.8 * x)  # noise grows with x
    return x, y


def ncdf(u):
    return 0.5 * (1 + np.vectorize(erf)(u / np.sqrt(2)))


def nppf(p):
    lo, hi = np.full_like(p, -10.0), np.full_like(p, 10.0)  # bisection
    for _ in range(60):
        mid = (lo + hi) / 2
        below = ncdf(mid) < p
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    return (lo + hi) / 2


sigma = 0.35  # the model's constant predictive sd: too narrow on average
xc, yc = regression_split(2000)
xt, yt = regression_split(20000)
pit = np.sort(ncdf((yc - 2 * xc) / sigma))  # F_t(y_t) on the calibration split


def recal_level(p):
    return np.quantile(pit, p)  # inverse of R(p) = fraction of PIT values <= p


levels = np.linspace(0.1, 0.9, 9)
for name, f in [("raw", lambda p: p), ("recalibrated", recal_level)]:
    emp = np.array([np.mean(ncdf((yt - 2 * xt) / sigma) <= f(p)) for p in levels])
    print("%-12s calibration error sum (p - p_hat)^2 over p = 0.1..0.9: %.4f" % (name, np.sum((levels - emp) ** 2)))
    for cover in [0.5, 0.8, 0.9]:
        a = (1 - cover) / 2
        lo = 2 * xt + sigma * nppf(np.full_like(xt, f(a)))
        hi = 2 * xt + sigma * nppf(np.full_like(xt, f(1 - a)))
        inside = (yt >= lo) & (yt <= hi)
        score = (hi - lo) + (2 / (1 - cover)) * ((lo - yt) * (yt < lo) + (yt - hi) * (yt > hi))
        print("   nominal %.0f%%: coverage %.4f (x < 0.3: %.4f, x > 0.7: %.4f)  width %.3f  interval score %.3f"
              % (100 * cover, inside.mean(), inside[xt < 0.3].mean(), inside[xt > 0.7].mean(),
                 (hi - lo).mean(), score.mean()))
