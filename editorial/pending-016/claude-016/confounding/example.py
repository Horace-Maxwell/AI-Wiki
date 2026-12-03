# Confounding in three synthetic models (original toy simulations, not real data).
import numpy as np

rng = np.random.default_rng(2016)
N = 400_000

print("Part A. A measured binary confounder L")
print("  L ~ Bern(0.5);  P(A=1|L) = 0.2 or 0.8;  P(Y=1|A,L) = 0.2 + 0.1*A + 0.4*L")
L = (rng.random(N) < 0.5).astype(int)
A = (rng.random(N) < np.where(L == 1, 0.8, 0.2)).astype(int)
Y = (rng.random(N) < 0.2 + 0.1 * A + 0.4 * L).astype(int)
naive = Y[A == 1].mean() - Y[A == 0].mean()
strata = [Y[(A == 1) & (L == l)].mean() - Y[(A == 0) & (L == l)].mean() for l in (0, 1)]
pl = [np.mean(L == l) for l in (0, 1)]
adjusted = sum(d * p for d, p in zip(strata, pl))
print("  true average causal effect E[Y|do(A=1)] - E[Y|do(A=0)] = +0.1000")
print(f"  naive difference E[Y|A=1] - E[Y|A=0] = {naive:+.4f}  (exact +0.3400)")
print(f"  stratum differences: L=0 {strata[0]:+.4f}, L=1 {strata[1]:+.4f}  (exact +0.1000 each)")
print(f"  back-door adjusted (standardized over P(L)) = {adjusted:+.4f}  (exact +0.1000)")
A_r = (rng.random(N) < 0.5).astype(int)
Y_r = (rng.random(N) < 0.2 + 0.1 * A_r + 0.4 * L).astype(int)
print(f"  randomized A (coin flip, same L and outcome rule): difference = "
      f"{Y_r[A_r == 1].mean() - Y_r[A_r == 0].mean():+.4f}  (exact +0.1000)")
print(f"  share with L=1: treated {L[A == 1].mean():.4f}, untreated {L[A == 0].mean():.4f} (observational); "
      f"treated {L[A_r == 1].mean():.4f}, untreated {L[A_r == 0].mean():.4f} (randomized)")


def ols_slope(y, *cols):
    X = np.column_stack([np.ones_like(y)] + list(cols))
    return np.linalg.lstsq(X, y, rcond=None)[0][1]


def pop_slope(cov, yi, xi):
    # population coefficient on the first regressor in xi, from a covariance matrix
    S = cov[np.ix_(xi, xi)]
    c = cov[np.ix_(xi, [yi])]
    return float(np.linalg.solve(S, c)[0, 0])


print("\nPart B. An unmeasured confounder U and a noisy proxy W = U + noise")
print("  U ~ N(0,1);  A := 0.8 U + e_A;  Y := 1.0 A + 1.0 U + e_Y;  W := U + s * e_W  (all e ~ N(0,1))")
U = rng.standard_normal(N)
A2 = 0.8 * U + rng.standard_normal(N)
Y2 = 1.0 * A2 + 1.0 * U + rng.standard_normal(N)
print("  true effect of A on Y = 1.0000")
print(f"  regress Y on A          : {ols_slope(Y2, A2):.4f}  (exact {1 + 0.8 / 1.64:.4f})")
print(f"  regress Y on A and U    : {ols_slope(Y2, A2, U):.4f}  (exact 1.0000; impossible if U is unmeasured)")
for s in (1.0, 0.3):
    W = U + s * rng.standard_normal(N)
    # covariance of (U, A, Y, W) under the model
    cov = np.array([
        [1.0, 0.8, 1.8, 1.0],
        [0.8, 1.64, 2.44, 0.8],
        [1.8, 2.44, 5.24, 1.8],
        [1.0, 0.8, 1.8, 1.0 + s * s],
    ])
    exact = pop_slope(cov, 2, [1, 3])
    print(f"  regress Y on A and W, s = {s:.1f} (proxy reliability {1 / (1 + s * s):.3f}): "
          f"{ols_slope(Y2, A2, W):.4f}  (exact {exact:.4f})")

print("\nPart C. Sensitivity analysis: how strong must an unmeasured confounder be?")
print("  Null world: true effect of A on Y is zero; a binary U drives both.")
print("  U ~ Bern(0.5);  P(A=1|U) = 0.25 or 0.75;  P(Y=1|U) = 0.10 or 0.40 (A has no effect)")
U3 = (rng.random(N) < 0.5).astype(int)
A3 = (rng.random(N) < np.where(U3 == 1, 0.75, 0.25)).astype(int)
Y3 = (rng.random(N) < np.where(U3 == 1, 0.40, 0.10)).astype(int)
rr_obs = Y3[A3 == 1].mean() / Y3[A3 == 0].mean()
pu1 = U3[A3 == 1].mean()
pu0 = U3[A3 == 0].mean()
rr_eu = max(pu1 / pu0, (1 - pu1) / (1 - pu0))
# RR_UD uses the unexposed stratum; under this null model the exposed stratum gives the same ratio
py = [Y3[(A3 == 0) & (U3 == k)].mean() for k in (0, 1)]
rr_ud = max(py) / min(py)
bf = rr_eu * rr_ud / (rr_eu + rr_ud - 1)
print(f"  observed risk ratio RR_obs = {rr_obs:.4f}  (exact {0.325 / 0.175:.4f}); true RR = 1")
print(f"  RR_EU = {rr_eu:.4f} (exact 3.0000), RR_UD = {rr_ud:.4f} (exact 4.0000)")
print(f"  bounding factor RR_EU*RR_UD/(RR_EU+RR_UD-1) = {bf:.4f}  (exact 2.0000) >= RR_obs: {bf >= rr_obs}")


def e_value(rr):
    return rr + np.sqrt(rr * (rr - 1))


print(f"  threshold both strengths must reach to explain RR_obs away: {e_value(rr_obs):.4f}  "
      f"(exact {e_value(0.325 / 0.175):.4f}); here max(RR_EU, RR_UD) = 4")
print("  For a hypothetical observed RR = 2.0:")
for eu, ud in [(1.5, 1.5), (2.0, 2.0), (3.0, 3.0), (2.0, 6.0)]:
    b = eu * ud / (eu + ud - 1)
    print(f"    confounder strengths ({eu:.1f}, {ud:.1f}): bounding factor {b:.4f}, "
          f"true RR could be as low as {2.0 / b:.4f}")
print(f"    equal strengths needed to explain RR = 2.0 away completely: {e_value(2.0):.4f}")
