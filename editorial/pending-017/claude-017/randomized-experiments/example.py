# Randomized experiments in four synthetic settings (original toy data, not real data).
import itertools
import math
import numpy as np

# Part A: a 20-unit trial with a fixed science table (both potential outcomes known here).
rng = np.random.default_rng(2017)
n, n1 = 20, 10
X = np.repeat([1, 0], 10)                       # prognostic covariate, 10 units each
Y0 = np.round(40 + 15 * X + rng.normal(0, 6, n))
Y1 = Y0 + np.round(rng.normal(5, 4, n))
tau = Y1 - Y0
z = np.zeros(n, dtype=int)
z[rng.permutation(n)[:n1]] = 1                  # one completely randomized assignment
y = np.where(z == 1, Y1, Y0)                    # what the experiment shows


def diff_means(yy, zz):
    return yy[zz == 1].mean() - yy[zz == 0].mean()


est = diff_means(y, z)
v_hat = y[z == 1].var(ddof=1) / n1 + y[z == 0].var(ddof=1) / (n - n1)
print("A) One completely randomized trial, n = 20 (10 treated)")
print(f"   true finite-population ATE = {tau.mean():.4f}")
print(f"   difference in means = {est:.4f}, Neyman standard error = {math.sqrt(v_hat):.4f}")
print(f"   normal-approximation 95% interval = [{est - 1.96 * math.sqrt(v_hat):.4f}, {est + 1.96 * math.sqrt(v_hat):.4f}]")

idx = np.array(list(itertools.combinations(range(n), n1)))
M = len(idx)
treat_sum = y[idx].sum(axis=1)
t_null = treat_sum / n1 - (y.sum() - treat_sum) / (n - n1)
p_exact = np.mean(np.abs(t_null) >= abs(est) - 1e-12)
print(f"   Fisher randomization test of the sharp null, all {M} assignments:")
print(f"   two-sided p = {p_exact:.4f}; normal approximation p = {math.erfc(abs(est) / math.sqrt(v_hat) / math.sqrt(2)):.4f}")

s1 = Y1[idx].sum(axis=1)
s0 = Y0[idx].sum(axis=1)
est_all = s1 / n1 - (Y0.sum() - s0) / (n - n1)
S1, S0, St = Y1.var(ddof=1), Y0.var(ddof=1), tau.var(ddof=1)
print("   over all assignments, using the (normally hidden) science table:")
print(f"   mean of estimates = {est_all.mean():.4f}, sd = {est_all.std():.4f}")
print(f"   Neyman formula sd = {math.sqrt(S1 / n1 + S0 / (n - n1) - St / n):.4f}; "
      f"sqrt of E[V_hat] = {math.sqrt(S1 / n1 + S0 / (n - n1)):.4f} (conservative)")

# Part B: chance imbalance in small trials, and blocking on X.
k1 = X[idx].sum(axis=1)                         # treated units with X = 1
gap = (k1 - (10 - k1)) / 10                     # difference in share with X = 1
print("\nB) Covariate imbalance under complete randomization")
print(f"   realized assignment: share with X=1 is {X[z == 1].mean():.2f} (treated) vs {X[z == 0].mean():.2f} (control)")
print(f"   share of all assignments with |gap| >= 0.4: {np.mean(np.abs(gap) >= 0.4 - 1e-12):.4f}")
for size in (20, 2000):
    sx2 = size / (size - 1) * 0.25
    print(f"   n = {size:>4}: sd of the gap = {math.sqrt(size / (size / 2) ** 2 * sx2):.4f}")
corr = np.corrcoef(gap, est_all)[0, 1]
print(f"   correlation between gap and estimate across assignments = {corr:.4f}")
c5 = np.array(list(itertools.combinations(range(10), 5)))
top, bot = np.arange(10), np.arange(10, 20)
s1_b = Y1[top][c5].sum(axis=1)[:, None] + Y1[bot][c5].sum(axis=1)[None, :]
s0_b = Y0[top][c5].sum(axis=1)[:, None] + Y0[bot][c5].sum(axis=1)[None, :]
est_b = (s1_b / n1 - (Y0.sum() - s0_b) / (n - n1)).ravel()
print(f"   blocked design (5 of 10 treated within each X level), {est_b.size} assignments:")
print(f"   mean of estimates = {est_b.mean():.4f}, sd = {est_b.std():.4f} vs {est_all.std():.4f} unblocked")

# Part C: an online A/B test on conversion, plus A/A tests.
rng = np.random.default_rng(2018)
m, p0, p1 = 20_000, 0.100, 0.106
c0, c1 = rng.binomial(m, p0), rng.binomial(m, p1)
r0, r1 = c0 / m, c1 / m
se = math.sqrt(r0 * (1 - r0) / m + r1 * (1 - r1) / m)
zst = (r1 - r0) / se
print("\nC) A/B test, 20,000 users per arm, true rates 0.100 vs 0.106")
print(f"   observed {r0:.4f} vs {r1:.4f}, difference {r1 - r0:+.4f}, SE {se:.4f}, z {zst:.3f}, "
      f"p {math.erfc(abs(zst) / math.sqrt(2)):.4f}")
print(f"   95% interval for the difference = [{r1 - r0 - 1.96 * se:+.4f}, {r1 - r0 + 1.96 * se:+.4f}]")
reps = 4000
a0, a1 = rng.binomial(m, p0, reps) / m, rng.binomial(m, p0, reps) / m
za = (a1 - a0) / np.sqrt(a0 * (1 - a0) / m + a1 * (1 - a1) / m)
b0, b1 = rng.binomial(m, p0, reps) / m, rng.binomial(m, p1, reps) / m
zb = (b1 - b0) / np.sqrt(b0 * (1 - b0) / m + b1 * (1 - b1) / m)
print(f"   {reps} A/A tests: share with |z| > 1.96 = {np.mean(np.abs(za) > 1.96):.4f}")
print(f"   {reps} repeats of this A/B test: share with |z| > 1.96 = {np.mean(np.abs(zb) > 1.96):.4f}")
print(f"   rule of thumb 16 sigma^2 / delta^2 per arm: {16 * p0 * (1 - p0) / (p1 - p0) ** 2:.0f}")

# Part D: one-sided noncompliance. Motivated users take the offer; motivation raises Y.
rng = np.random.default_rng(2019)
N = 200_000
zz = (rng.random(N) < 0.5).astype(int)          # random assignment (offer)
mot = (rng.random(N) < 0.6).astype(int)         # would take it if offered
d = zz * mot                                    # treatment actually received
yy = 50 + 10 * mot + 5 * d + rng.normal(0, 8, N)
itt = yy[zz == 1].mean() - yy[zz == 0].mean()
take = d[zz == 1].mean()
print("\nD) Noncompliance: effect 5 for those who take it, 60% take it")
print(f"   intention-to-treat (by assignment) = {itt:.4f}  (exact 3.0000)")
print(f"   as-treated (by treatment received) = {yy[d == 1].mean() - yy[d == 0].mean():.4f}  (exact {65 - 38 / 0.7:.4f})")
print(f"   per-protocol (drop assigned non-takers) = {yy[(zz == 1) & (d == 1)].mean() - yy[zz == 0].mean():.4f}  (exact 9.0000)")
print(f"   share taking it when offered = {take:.4f}; ITT / share = {itt / take:.4f}  (exact 5.0000)")
