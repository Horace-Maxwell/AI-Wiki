# Collider bias in four synthetic models (original toy simulations, not real data).
import math

import numpy as np

rng = np.random.default_rng(1946)
N = 400_000


def ols(y, *cols):
    X = np.column_stack([np.ones_like(y)] + list(cols))
    return np.linalg.lstsq(X, y, rcond=None)[0][1]


def pop_coef(cov, yi, xi):
    # population coefficient on the first regressor in xi, from a covariance matrix
    S = cov[np.ix_(xi, xi)]
    c = cov[np.ix_(xi, [yi])]
    return float(np.linalg.solve(S, c)[0, 0])


print("Part A. Berkson-type selection: two independent traits, admission if their sum is high")
print("  T1, T2 ~ N(0,1) independent;  selected if T1 + T2 > 1")
T1 = rng.standard_normal(N)
T2 = rng.standard_normal(N)
sel = T1 + T2 > 1.0
# exact values: S = T1 + T2 ~ N(0, 2) is independent of T1 - T2; truncate S at 1
c = 1 / math.sqrt(2)
p_sel = 0.5 * (1 - math.erf(c / math.sqrt(2)))
lam = math.exp(-c * c / 2) / math.sqrt(2 * math.pi) / p_sel
v = 2 * (1 + c * lam - lam * lam)
print(f"  share selected = {sel.mean():.4f}  (exact {p_sel:.4f})")
print(f"  corr(T1, T2), everyone     = {np.corrcoef(T1, T2)[0, 1]:+.4f}  (exact +0.0000)")
print(f"  corr(T1, T2), selected only = {np.corrcoef(T1[sel], T2[sel])[0, 1]:+.4f}  (exact {(v - 2) / (v + 2):+.4f})")
print(f"  slope of T2 on T1, selected only = {ols(T2[sel], T1[sel]):+.4f}  (exact {(v - 2) / (v + 2):+.4f})")
near = np.abs(T1 + T2 - 1.0) < 0.05
print(f"  corr(T1, T2) in a thin slice T1 + T2 ~ 1 = {np.corrcoef(T1[near], T2[near])[0, 1]:+.4f}  (limit -1)")

print("\nPart B. Randomized trial, null effect, dropout depends on treatment and on a hidden risk")
print("  A ~ Bern(0.5) randomized;  U ~ Bern(0.5) hidden;  P(Y=1) = 0.2 + 0.5 U  (A has no effect)")
print("  P(stay in study) = 0.9 - 0.4 A - 0.4 U;  outcome seen only for those who stay")
A = (rng.random(N) < 0.5).astype(int)
U = (rng.random(N) < 0.5).astype(int)
Y = (rng.random(N) < 0.2 + 0.5 * U).astype(int)
stay = rng.random(N) < 0.9 - 0.4 * A - 0.4 * U
d_all = Y[A == 1].mean() - Y[A == 0].mean()
d_stay = Y[stay & (A == 1)].mean() - Y[stay & (A == 0)].mean()
exact_stay = (0.2 + 0.5 * 0.1 / 0.6) - (0.2 + 0.5 * 0.5 / 1.4)
print(f"  difference in everyone (not observable) = {d_all:+.4f}  (exact +0.0000)")
print(f"  difference among stayers                = {d_stay:+.4f}  (exact {exact_stay:+.4f})")
print(f"  P(U=1 | A, stay): A=0 {U[stay & (A == 0)].mean():.4f} (exact {0.5 / 1.4:.4f}), "
      f"A=1 {U[stay & (A == 1)].mean():.4f} (exact {0.1 / 0.6:.4f})")
dstr = [Y[stay & (A == 1) & (U == u)].mean() - Y[stay & (A == 0) & (U == u)].mean() for u in (0, 1)]
print(f"  within strata of U (if U were measured): U=0 {dstr[0]:+.4f}, U=1 {dstr[1]:+.4f}  (exact +0.0000)")

print("\nPart C. M-bias and its butterfly variant (linear, all noises N(0,1))")
print("  M:         U1 -> A, U1 -> Z <- U2, U2 -> Y;  Z := U1 + U2 + e;  A := U1 + e;  Y := 1.0 A + U2 + e")
U1 = rng.standard_normal(N)
U2 = rng.standard_normal(N)
Z = U1 + U2 + rng.standard_normal(N)
A2 = U1 + rng.standard_normal(N)
Y2 = 1.0 * A2 + U2 + rng.standard_normal(N)
# covariance of (A, Y, Z)
cM = np.array([[2.0, 2.0, 1.0], [2.0, 4.0, 2.0], [1.0, 2.0, 3.0]])
print("  true effect = 1.0000")
print(f"  Y on A     : {ols(Y2, A2):.4f}  (exact {pop_coef(cM, 1, [0]):.4f})")
print(f"  Y on A, Z  : {ols(Y2, A2, Z):.4f}  (exact {pop_coef(cM, 1, [0, 2]):.4f})")
print("  butterfly: same, plus Z -> A and Z -> Y;  A := U1 + 0.5 Z + e;  Y := 1.0 A + U2 + 0.5 Z + e")
A3 = U1 + 0.5 * Z + rng.standard_normal(N)
Y3 = 1.0 * A3 + U2 + 0.5 * Z + rng.standard_normal(N)
# exact covariances from the linear model, variables (U1, U2, Z, A, Y) as weights on independent noises
W = np.zeros((5, 5))
W[0, 0] = 1                       # U1
W[1, 1] = 1                       # U2
W[2] = W[0] + W[1]; W[2, 2] = 1   # Z
W[3] = W[0] + 0.5 * W[2]; W[3, 3] = 1          # A
W[4] = 1.0 * W[3] + W[1] + 0.5 * W[2]; W[4, 4] = 1  # Y
C = W @ W.T
cB = C[np.ix_([3, 4, 2], [3, 4, 2])]
print(f"  Y on A     : {ols(Y3, A3):.4f}  (exact {pop_coef(cB, 1, [0]):.4f})")
print(f"  Y on A, Z  : {ols(Y3, A3, Z):.4f}  (exact {pop_coef(cB, 1, [0, 2]):.4f})")
print(f"  Y on A, Z, U1 (U1 not measured in practice): {ols(Y3, A3, Z, U1):.4f}  (exact 1.0000)")

print("\nPart D. Adjusting for a consequence of the outcome")
print("  A ~ N(0,1);  Y := 1.0 A + e;  D := Y + e  (D is caused by Y only)")
A4 = rng.standard_normal(N)
Y4 = 1.0 * A4 + rng.standard_normal(N)
D4 = Y4 + rng.standard_normal(N)
print(f"  Y on A     : {ols(Y4, A4):.4f}  (exact 1.0000)")
print(f"  Y on A, D  : {ols(Y4, A4, D4):.4f}  (exact 0.5000)")
A5 = rng.standard_normal(N)
Y5 = rng.standard_normal(N)
D5 = Y5 + rng.standard_normal(N)
print(f"  same with no effect (Y := e): Y on A, D = {ols(Y5, A5, D5):+.4f}  (exact +0.0000)")
