from statistics import NormalDist
import numpy as np

# Synthetic canary and shadow analysis written for teaching. No real service,
# model or traffic is involved; every rate below is an invented round number.

ND = NormalDist()
RATE = 600                  # requests per minute reaching the service
ALPHA, POWER = 0.05, 0.80
ZA, ZB = ND.inv_cdf(1 - ALPHA), ND.inv_cdf(POWER)

print("Part 1. Canary fraction and duration (one-sided test, alpha 0.05)")


def total_requests(p_base, p_canary, f):
    var = p_canary * (1 - p_canary) / f + p_base * (1 - p_base) / (1 - f)
    return (ZA + ZB) ** 2 * var / (p_canary - p_base) ** 2


def power(p_base, p_canary, f, minutes):
    n1, n0 = f * RATE * minutes, (1 - f) * RATE * minutes
    se = np.sqrt(p_canary * (1 - p_canary) / n1 + p_base * (1 - p_base) / n0)
    return ND.cdf((p_canary - p_base) / se - ZA)


for p1 in (0.02, 0.05):
    print(f"  baseline 1% errors, canary {p1:.0%}: power after 10/30/60/120 min, and 80% point")
    print("  fraction   10 min  30 min  60 min 120 min   min to 80%  canary reqs  extra errors")
    for f in (0.01, 0.05, 0.20, 0.50):
        pw = [power(0.01, p1, f, m) for m in (10, 30, 60, 120)]
        n = total_requests(0.01, p1, f)
        print(f"  {f:7.0%} " + "".join(f"{x:8.2f}" for x in pw)
              + f" {n / RATE:12.1f} {f * n:12.0f} {f * n * (p1 - 0.01):13.1f}")

print()
print("Part 2. Peeking: 20% canary, 2% baseline errors, a look every minute for 60 min")
RUNS, LOOKS, F, P0 = 4000, 60, 0.20, 0.02
TAU = 0.01                  # spread of the mSPRT mixing prior on the difference
z_bonf = ND.inv_cdf(1 - ALPHA / LOOKS)


def simulate(p_canary, seed):
    rng = np.random.default_rng(seed)
    n1 = np.arange(1, LOOKS + 1) * F * RATE
    n0 = np.arange(1, LOOKS + 1) * (1 - F) * RATE
    f1 = rng.binomial(int(F * RATE), p_canary, (RUNS, LOOKS)).cumsum(1)
    f0 = rng.binomial(int((1 - F) * RATE), P0, (RUNS, LOOKS)).cumsum(1)
    d = f1 / n1 - f0 / n0
    pool = (f1 + f0) / (n1 + n0)
    v = pool * (1 - pool) * (1 / n1 + 1 / n0)
    v = np.where(v > 0, v, np.inf)
    z = d / np.sqrt(v)
    lam = np.sqrt(v / (v + TAU ** 2)) * np.exp(TAU ** 2 * d ** 2 / (2 * v * (v + TAU ** 2)))
    rules = {
        "fixed horizon, one look at 60 min": np.zeros_like(z, bool),
        "peek every minute, z > 1.645": z > ZA,
        f"alpha split over 60 looks, z > {z_bonf:.2f}": z > z_bonf,
        "mSPRT, likelihood ratio >= 1/alpha": (lam >= 1 / ALPHA) & (d > 0),
    }
    rules["fixed horizon, one look at 60 min"][:, -1] = z[:, -1] > ZA
    out = {}
    for name, hit in rules.items():
        any_hit = hit.any(1)
        first = np.argmax(hit, 1) + 1
        out[name] = (any_hit.mean(), first[any_hit].mean() if any_hit.any() else float("nan"))
    return out


null = simulate(P0, 1)
small = simulate(0.025, 2)
large = simulate(0.04, 4)
print(f"  {'rule':40s} false    canary 2.5%      canary 4%")
print(f"  {'':40s} alarm   power  stop min  power  stop min")
for name in null:
    print(f"  {name:40s} {null[name][0]:5.1%} {small[name][0]:7.1%} {small[name][1]:8.1f} "
          f"{large[name][0]:6.1%} {large[name][1]:8.1f}")

print()
print("Part 3. Shadow mode: v2 scores a copy of each request; users get v1")
rng = np.random.default_rng(3)
N = 20000
x = rng.normal(size=(N, 3))
slice_b = rng.random(N) < 0.05            # 5% of traffic from one client type
true_w, true_b = np.array([1.1, -0.7, 0.6]), -0.2
y = rng.random(N) < 1 / (1 + np.exp(-(x @ true_w + true_b)))
x_v2 = x.copy()
x_v2[slice_b, 2] *= 10                    # v2's new parser misreads units here
s1 = 1 / (1 + np.exp(-(x @ np.array([1.0, -0.8, 0.5]) - 0.2)))
s2 = 1 / (1 + np.exp(-(x_v2 @ np.array([1.08, -0.72, 0.58]) - 0.2)))
d1, d2 = s1 >= 0.5, s2 >= 0.5
dis = d1 != d2
labeled = rng.random(N) < 0.2             # labels arrive later for 20%
print(f"  decision disagreement: all {dis.mean():.2%}, healthy slice {dis[~slice_b].mean():.2%}, "
      f"slice B {dis[slice_b].mean():.2%}")
print(f"  mean |score difference|: healthy {np.abs(s1 - s2)[~slice_b].mean():.3f}, "
      f"slice B {np.abs(s1 - s2)[slice_b].mean():.3f}")
print(f"  positive rate: v1 {d1.mean():.2%}, v2 {d2.mean():.2%}")
for nm, m in (("healthy", ~slice_b & labeled), ("slice B", slice_b & labeled)):
    print(f"  accuracy on delayed labels, {nm:7s} (n={m.sum():4d}): v1 {(d1 == y)[m].mean():.3f}, "
          f"v2 {(d2 == y)[m].mean():.3f}")
for share in (1.0, 0.1):
    k = rng.random(N) < share
    kb = k & slice_b
    p = dis[kb].mean()
    se = np.sqrt(p * (1 - p) / kb.sum())
    print(f"  shadow {share:4.0%} of traffic: inference cost x{1 + share:.2f}, "
          f"slice B rows {kb.sum():4d}, disagreement {p:.1%} +/- {1.96 * se:.1%}")
