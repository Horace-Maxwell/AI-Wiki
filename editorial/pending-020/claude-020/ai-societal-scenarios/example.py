# Aggregating synthetic expert forecasts of a milestone year.
# Everything here is invented: 600 synthetic "respondents" with made-up beliefs.
# It is not the data of any real survey and it forecasts nothing.
# It shows how elicitation framing and aggregation choices move the headline number.
import numpy as np

rng = np.random.default_rng(7)
N = 600
Z10 = 1.2815515655446004  # standard normal 90% quantile


def norm_cdf(x):
    # Abramowitz-Stegun 7.1.26 approximation of erf (error < 2e-7)
    z = np.abs(x) / np.sqrt(2.0)
    t = 1.0 / (1.0 + 0.3275911 * z)
    poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741
           + t * (-1.453152027 + t * 1.061405429))))
    erf = 1.0 - poly * np.exp(-z * z)
    return 0.5 * (1.0 + np.sign(x) * erf)


def norm_ppf(p):
    # inverse of norm_cdf by bisection (vectorised, 60 steps)
    lo, hi = np.full_like(p, -8.0), np.full_like(p, 8.0)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        below = norm_cdf(mid) < p
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    return 0.5 * (lo + hi)


# Each respondent privately believes "years until the milestone" is log-normal
# with median m and log-spread s.
true_mu = np.log(25.0) + 0.7 * rng.standard_normal(N)
true_s = rng.uniform(0.4, 1.2, N)

GRID = np.exp(np.linspace(np.log(0.5), np.log(2000.0), 4000))


def cdf_matrix(mu, s):
    return norm_cdf((np.log(GRID)[None, :] - mu[:, None]) / s[:, None])


def quantile(mix_cdf, q):
    return float(np.interp(q, mix_cdf, GRID))


def fit(t, p):
    # fit a log-normal to three (years, probability) pairs:
    # z = a + b*log(t), then s = 1/b, mu = -a/b  (the survey itself fitted gammas)
    x, z = np.log(t), norm_ppf(p)
    xm, zm = x.mean(axis=1, keepdims=True), z.mean(axis=1, keepdims=True)
    sxx = ((x - xm) ** 2).sum(axis=1)
    sxz = ((x - xm) * (z - zm)).sum(axis=1)
    b = np.where(sxx > 0, sxz / np.where(sxx > 0, sxx, 1.0), 5.0)
    b = np.maximum(b, 0.2)
    a = zm[:, 0] - b * xm[:, 0]
    return -a / b, 1.0 / b


def fixed_probabilities(idx):
    # "In how many years is the chance 10%, 50%, 90%?" -> whole years, at least 1
    zs = np.array([-Z10, 0.0, Z10])
    years = np.exp(true_mu[idx, None] + true_s[idx, None] * zs[None, :])
    years = np.maximum(np.round(years), 1.0)
    probs = np.tile([0.1, 0.5, 0.9], (len(idx), 1))
    return fit(years, probs)


def fixed_years(idx, bias=1.0):
    # "What is the chance within 10, 20, 50 years?" -> rounded to 5%, kept in [1%, 99%]
    years = np.tile([10.0, 20.0, 50.0], (len(idx), 1))
    p = norm_cdf((np.log(years) - true_mu[idx, None]) / true_s[idx, None])
    p = p ** bias  # bias > 1 = respondents state lower probabilities (assumed, not measured)
    p = np.clip(np.round(p * 20.0) / 20.0, 0.01, 0.99)
    return fit(years, p)


def summary(label, mix):
    q25, q50, q75 = (quantile(mix, q) for q in (0.25, 0.5, 0.75))
    print(f"  {label:<38} median {q50:6.1f}   25%-75%: {q25:5.1f} to {q75:6.1f}")
    return q50


print("Part 1. The synthetic respondents' own beliefs (no elicitation error)")
F_true = cdf_matrix(true_mu, true_s)
agg_true = summary("mixture of all 600 beliefs", F_true.mean(axis=0))
own_medians = np.exp(true_mu)
print(f"  median of the 600 individual medians: {np.median(own_medians):.1f} years")
near = np.mean(np.abs(own_medians - agg_true) <= 5.0)
print(f"  respondents whose own median is within 5 years of the mixture median: {near:.1%}")
print(f"  individual medians, 10th to 90th percentile: "
      f"{np.percentile(own_medians, 10):.1f} to {np.percentile(own_medians, 90):.1f} years")

print("\nPart 2. Random half per framing; answers rounded as people round them")
perm = rng.permutation(N)
A, B = perm[: N // 2], perm[N // 2:]
FA = cdf_matrix(*fixed_probabilities(A))
FB = cdf_matrix(*fixed_years(B))
mA = summary("fixed-probabilities half", FA.mean(axis=0))
mB = summary("fixed-years half", FB.mean(axis=0))
both = 0.5 * FA.mean(axis=0) + 0.5 * FB.mean(axis=0)
summary("both halves, equal weight", both)

print("\nPart 3. Same, but fixed-years answers carry an assumed bias (p -> p**1.5)")
FB2 = cdf_matrix(*fixed_years(B, bias=1.5))
mB2 = summary("fixed-years half, biased", FB2.mean(axis=0))
both2 = 0.5 * FA.mean(axis=0) + 0.5 * FB2.mean(axis=0)
m_both2 = summary("both halves, equal weight", both2)
print(f"  ratio of half medians (fixed-years / fixed-probabilities): {mB2 / mA:.2f}")

print("\nPart 4. Spread of opinion versus sampling uncertainty (Part 3 data)")
boot = []
for _ in range(300):
    ia = rng.integers(0, len(A), len(A))
    ib = rng.integers(0, len(B), len(B))
    mix = 0.5 * FA[ia].mean(axis=0) + 0.5 * FB2[ib].mean(axis=0)
    boot.append(quantile(mix, 0.5))
lo, hi = np.percentile(boot, [5, 95])
q25, q75 = quantile(both2, 0.25), quantile(both2, 0.75)
print(f"  bootstrap 90% interval of the combined median: {lo:.1f} to {hi:.1f} years "
      f"(width {hi - lo:.1f})")
print(f"  25%-75% range of the combined distribution: {q25:.1f} to {q75:.1f} years "
      f"(width {q75 - q25:.1f})")
