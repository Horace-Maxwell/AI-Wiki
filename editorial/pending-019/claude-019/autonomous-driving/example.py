# Two pieces of evidence about self-driving safety, both computed from scratch.
# Part 1 redoes the arithmetic of Kalra and Paddock (RAND, 2016) on how many
# miles a fleet must drive to show a low failure rate. Part 2 is a synthetic
# perception -> planning toy in which a rare object class drives the failures.
import math
import numpy as np

# ---------------- Part 1: how many miles? ----------------
FATAL, INJURY, CRASH = 1.09e-8, 77e-8, 190e-8  # US human-driver rates per mile, 2013
FLEET_MILES_PER_YEAR = 100 * 24 * 365 * 25  # 100 cars, nonstop, at 25 mph


def z(p):  # standard normal quantile by bisection (stdlib only)
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def miles_zero_failures(rate, conf):  # success-run bound: C = 1 - R^n
    return math.log(1 - conf) / math.log1p(-rate)


def miles_precision(rate, delta, conf=0.95):  # x = (z/delta)^2 failures, n = x / rate
    return (z(1 - (1 - conf) / 2) / delta) ** 2 / rate


def miles_better(rate0, improvement, alpha=0.05, power=None):
    rate1 = (1 - improvement) * rate0
    zsum = z(1 - alpha) + (z(power) if power else 0.0)
    return rate1 * (zsum / (rate0 - rate1)) ** 2


print("fleet of 100 cars driving nonstop at 25 mph: %.1f million miles per year"
      % (FLEET_MILES_PER_YEAR / 1e6))
print()
print("(1) failure-free miles to show the rate is at most the human rate, 95% confidence")
for name, rate in [("fatalities", FATAL), ("reported injuries", INJURY), ("reported crashes", CRASH)]:
    n = miles_zero_failures(rate, 0.95)
    print("  %-18s rate %6.2f per 100M miles: %11.1f million miles (%5.2f fleet-years);"
          " Poisson shortcut %.1f million"
          % (name, rate * 1e8, n / 1e6, n / FLEET_MILES_PER_YEAR, -math.log(0.05) / rate / 1e6))
for conf in (0.50, 0.75, 0.99):
    print("  fatalities at %d%% confidence: %.0f million miles"
          % (conf * 100, miles_zero_failures(FATAL, conf) / 1e6))
print()
print("(2) miles to estimate the fatality rate within +/-20%%, 95%% CI: %.0f fatalities, %.2f billion miles (%.0f fleet-years)"
      % ((1.96 / 0.2) ** 2, miles_precision(FATAL, 0.2) / 1e9, miles_precision(FATAL, 0.2) / FLEET_MILES_PER_YEAR))
print()
print("(3) miles to show a fleet 20% safer than humans on fatalities (one-sided alpha 0.05)")
n3 = miles_better(FATAL, 0.20)
n3p = miles_better(FATAL, 0.20, power=0.80)
n3p5 = miles_better(FATAL, 0.05, power=0.80)
print("  significance only: %.2f billion miles (%.0f fleet-years)" % (n3 / 1e9, n3 / FLEET_MILES_PER_YEAR))
print("  with 80%% power:    %.2f billion miles (%.0f fleet-years)" % (n3p / 1e9, n3p / FLEET_MILES_PER_YEAR))
print("  5%% safer, 80%% power: %.0f billion miles (%.0f fleet-years)" % (n3p5 / 1e9, n3p5 / FLEET_MILES_PER_YEAR))
print()
print("what a clean record proves: chance of zero fatal crashes for a fleet exactly as safe as humans")
for miles in (1e6, 10e6, 100e6, 275e6):
    print("  after %5.0f million miles: %.3f" % (miles / 1e6, math.exp(-FATAL * miles)))

# ---------------- Part 2: the long tail in a toy pipeline ----------------
rng = np.random.default_rng(2016)
CLASSES = ["clutter", "car", "pedestrian", "debris"]
MUST_STOP = np.array([False, False, True, True])  # the planner must stop for these
MEANS = np.array([[0.0, 0.0], [3.0, 0.5], [0.5, 3.4], [1.6, 1.2]])
TRAIN_COUNTS = np.array([4000, 4000, 1500, 12])  # debris is rarely labelled
TEST_SHARE = np.array([0.45, 0.40, 0.145, 0.005])  # debris is rare on the road too


def sample(counts):
    X = np.vstack([rng.normal(MEANS[k], 0.75, (c, 2)) for k, c in enumerate(counts)])
    y = np.concatenate([np.full(c, k) for k, c in enumerate(counts)])
    return X, y


def fit_lda(X, y):  # Gaussian classes with a shared covariance
    mu = np.array([X[y == k].mean(0) for k in range(4)])
    resid = X - mu[y]
    cov = resid.T @ resid / len(y)
    prior = np.bincount(y, minlength=4) / len(y)
    return mu, np.linalg.inv(cov), prior


def classify(model, X, prior=None):
    mu, icov, p = model
    p = p if prior is None else prior
    d = X[:, None, :] - mu[None, :, :]
    score = -0.5 * np.einsum("nki,ij,nkj->nk", d, icov, d) + np.log(p)
    return score.argmax(1)


Xtr, ytr = sample(TRAIN_COUNTS)
model = fit_lda(Xtr, ytr)
Xte, yte = sample((TEST_SHARE * 200000).astype(int))


def report(label, pred):
    stop = MUST_STOP[pred]
    missed = MUST_STOP[yte] & ~stop
    phantom = ~MUST_STOP[yte] & stop
    print("%s: missed stops %d (%.2f%% of objects), phantom stops %d"
          % (label, missed.sum(), 100 * missed.mean(), phantom.sum()))
    for k in range(4):
        m = yte == k
        line = "  %-10s %6.1f%% of objects" % (CLASSES[k], 100 * m.mean())
        if MUST_STOP[k]:
            line += "  recall %.3f  missed %5d  = %5.1f%% of all missed stops" % (
                (pred[m] == k).mean(), missed[m].sum(), 100 * missed[m].sum() / missed.sum())
        print(line)


print()
print("toy pipeline: classify each object, then stop for pedestrians and debris")
print("training labels per class:", dict(zip(CLASSES, TRAIN_COUNTS.tolist())))
report("priors from training counts", classify(model, Xte))
report("equal priors (rebalanced)  ", classify(model, Xte, prior=np.full(4, 0.25)))
Xmore, ymore = sample(np.array([4000, 4000, 1500, 1500]))
report("1500 debris labels, equal priors", classify(fit_lda(Xmore, ymore), Xte, prior=np.full(4, 0.25)))

# Bojarski et al. (2016), equation (1): autonomy from simulated interventions
print()
print("autonomy with 10 interventions in 600 s at 6 s each: %.0f%%" % ((1 - 10 * 6 / 600) * 100))
