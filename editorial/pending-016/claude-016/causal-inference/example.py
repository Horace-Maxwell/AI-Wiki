# Synthetic population with known potential outcomes (original toy, not real data).
# L = severity (1 = severe), A = treatment, Y = death (1 = died).
import numpy as np

N = 200_000
rng = np.random.default_rng(16)


def risk(a, l):
    # death risk if treatment were set to a, for severity l
    return 0.2 + 0.5 * l - 0.1 * a


L = (rng.random(N) < 0.4).astype(int)
U = rng.random(N)                      # shared individual frailty
Y0 = (U < risk(0, L)).astype(int)      # potential outcome under a = 0
Y1 = (U < risk(1, L)).astype(int)      # potential outcome under a = 1

print("1) Full table (both potential outcomes known, never available in practice)")
print(f"   Pr[Y^1=1] = {Y1.mean():.4f}   Pr[Y^0=1] = {Y0.mean():.4f}")
print(f"   average causal effect E[Y^1 - Y^0] = {(Y1 - Y0).mean():+.4f}  (exact: -0.1000)")
print(f"   share of individuals with Y^1 != Y^0 = {(Y1 != Y0).mean():.4f}  (exact: 0.1000)")

# Same marginal risks, different coupling: independent noise for each arm.
V = rng.random(N)
Y1_alt = (V < risk(1, L)).astype(int)
print("   alternative world, same marginals, independent noise per arm:")
print(f"   ACE = {(Y1_alt - Y0).mean():+.4f}, share with Y^1 != Y^0 = {(Y1_alt != Y0).mean():.4f}  (exact: 0.3400)")

# Observational study: sicker people are treated more often.
pA = np.where(L == 1, 0.8, 0.2)
A_obs = (rng.random(N) < pA).astype(int)
Y_obs = np.where(A_obs == 1, Y1, Y0)   # consistency: Y = Y^A
rd_obs = Y_obs[A_obs == 1].mean() - Y_obs[A_obs == 0].mean()
print("\n2) Observational data (treatment depends on severity)")
print(f"   Pr[Y=1|A=1] = {Y_obs[A_obs == 1].mean():.4f}   Pr[Y=1|A=0] = {Y_obs[A_obs == 0].mean():.4f}")
print(f"   associational risk difference = {rd_obs:+.4f}")
p_l1_a1 = 0.4 * 0.8 / (0.4 * 0.8 + 0.6 * 0.2)
p_l1_a0 = 0.4 * 0.2 / (0.4 * 0.2 + 0.6 * 0.8)
exact_rd = (0.1 + 0.5 * p_l1_a1) - (0.2 + 0.5 * p_l1_a0)
print(f"   exact population value = {exact_rd:+.4f}")

# Randomized experiment on the same people: a fair coin decides treatment.
A_rct = (rng.random(N) < 0.5).astype(int)
Y_rct = np.where(A_rct == 1, Y1, Y0)
rd_rct = Y_rct[A_rct == 1].mean() - Y_rct[A_rct == 0].mean()
print("\n3) Randomized experiment (coin flip)")
print(f"   associational risk difference = {rd_rct:+.4f}  (target -0.1000)")

# Identification step: if L is the only common cause, standardize over L.
std = 0.0
for l in (0, 1):
    m = L == l
    diff = Y_obs[m & (A_obs == 1)].mean() - Y_obs[m & (A_obs == 0)].mean()
    std += m.mean() * diff
print("\n4) Observational data, standardized over L (assumes L is the only common cause)")
print(f"   standardized risk difference = {std:+.4f}")

# Same answer through the structural (do) view: replace A's equation by a constant.
do1 = (U < risk(1, L)).mean()
do0 = (U < risk(0, L)).mean()
print("\n5) Structural view: E[Y|do(A=1)] - E[Y|do(A=0)] in the mutilated model")
print(f"   = {do1:.4f} - {do0:.4f} = {do1 - do0:+.4f}")
