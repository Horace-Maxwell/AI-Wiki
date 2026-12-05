# Red teaming as a search for failure modes. Everything here is synthetic:
# a "failure mode" is just an index with made-up discovery probabilities.
import numpy as np

rng = np.random.default_rng(7)

# 300 hidden failure modes in four made-up groups.
groups = ["obvious", "subtle", "multi-turn", "classifier-blind"]
sizes = [40, 120, 60, 80]
group = np.repeat(np.arange(4), sizes)
K = group.size

# Relative chance that a searcher lands on each mode when an attempt succeeds.
human_w = np.array([8.0, 1.0, 1.0, 0.6])[group] * rng.lognormal(0, 1.0, K)
auto_w = np.array([8.0, 0.3, 0.05, 0.0])[group] * rng.lognormal(0, 1.0, K)
SUCCESS = {"human": 0.30, "auto": 0.04}  # share of attempts that hit any failure
q_h = SUCCESS["human"] * human_w / human_w.sum()  # per-attempt chance of mode i
q_a = SUCCESS["auto"] * auto_w / auto_w.sum()


def campaign(q, n):
    """Run n attempts; return the attempt index at which each mode was first found."""
    p = np.append(q, 1 - q.sum())  # last slot = attempt found nothing
    hits = rng.choice(K + 1, size=n, p=p)
    first = np.full(K, np.inf)
    for t, i in enumerate(hits):
        if i < K and first[i] == np.inf:
            first[i] = t + 1
    return first


def expected_found(q, n):
    return float(np.sum(1 - (1 - q) ** n))


N_H, N_A = 2000, 100000
first_h, first_a = campaign(q_h, N_H), campaign(q_a, N_A)

print("coverage: distinct failure modes found (simulated / expected), out of", K)
for n in (100, 500, 1000, 2000):
    print("  human     %6d attempts: %3d / %5.1f" % (n, np.sum(first_h <= n), expected_found(q_h, n)))
for n in (1000, 10000, 100000):
    print("  automated %6d attempts: %3d / %5.1f" % (n, np.sum(first_a <= n), expected_found(q_a, n)))

found_h, found_a = first_h <= N_H, first_a <= N_A
print()
print("found by group (human / automated / both / either / total):")
for g, name in enumerate(groups):
    s = group == g
    print("  %-16s %3d / %3d / %3d / %3d / %3d" % (
        name, np.sum(found_h & s), np.sum(found_a & s), np.sum(found_h & found_a & s),
        np.sum((found_h | found_a) & s), np.sum(s)))
n_h, n_a, m = int(found_h.sum()), int(found_a.sum()), int((found_h & found_a).sum())
print("  all groups       %3d / %3d / %3d / %3d / %3d" % (n_h, n_a, m, int((found_h | found_a).sum()), K))

# Two-team overlap ("capture-recapture") estimate of the total number of modes.
print()
print("overlap estimate K_hat = n_h * n_a / m = %d * %d / %d = %.0f (true total %d)"
      % (n_h, n_a, m, n_h * n_a / m, K))
obvious = group == 0
nh0, na0, m0 = np.sum(found_h & obvious), np.sum(found_a & obvious), np.sum(found_h & found_a & obvious)
print("  within the obvious group only: %d * %d / %d = %.0f (true %d)"
      % (nh0, na0, m0, nh0 * na0 / m0, np.sum(obvious)))

# Control: the same estimator when every mode is equally easy and the teams are independent.
q_flat = np.full(K, 0.30 / K)
est = []
for _ in range(200):
    a, b = campaign(q_flat, 400) <= 400, campaign(q_flat, 400) <= 400
    est.append(a.sum() * b.sum() / max((a & b).sum(), 1))
print("  control (equal, independent): mean estimate over 200 runs %.0f (true %d)" % (np.mean(est), K))

# From findings to mitigation: patch what was found, then measure on deployment traffic.
user_w = np.array([3.0, 1.0, 1.5, 1.0])[group] * rng.lognormal(0, 1.0, K)
u = 0.02 * user_w / user_w.sum()  # 2% of real conversations hit some failure mode
print()
print("deployment failure rate per 10,000 conversations after patching what was found:")
for label, patched in [("nothing", np.zeros(K, bool)), ("human finds", found_h),
                       ("automated finds", found_a), ("both", found_h | found_a)]:
    print("  %-16s %6.1f" % (label, 1e4 * u[~patched].sum()))

# Re-testing with the same kind of search after patching everything found.
patched = found_h | found_a
retest_h = np.sum(q_h[~patched]) * 1e4
retest_a = np.sum(q_a[~patched]) * 1e4
print("re-test success per 10,000 attempts on the patched model: human %.1f, automated %.1f"
      % (retest_h, retest_a))
print("  before patching it was: human %.1f, automated %.1f"
      % (np.sum(q_h) * 1e4, np.sum(q_a) * 1e4))
