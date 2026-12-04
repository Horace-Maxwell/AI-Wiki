# Potential outcomes in three synthetic examples (original toy data, not real data).
import numpy as np

# Part A: an 8-unit science table with both potential outcomes known.
# Y0 = exam score without a workshop, Y1 = score with it (invented numbers).
Y0 = np.array([60, 55, 70, 80, 50, 65, 75, 45])
Y1 = np.array([70, 75, 72, 78, 74, 69, 75, 61])
A = np.array([1, 1, 0, 0, 1, 0, 0, 1])      # who chose to attend
tau = Y1 - Y0

print("A) Science table (both columns known only in a toy)")
print("   unit  Y0  Y1  effect  A  observed Y  missing")
for i in range(8):
    obs = Y1[i] if A[i] == 1 else Y0[i]
    miss = "Y0" if A[i] == 1 else "Y1"
    print(f"   {i + 1:>4} {Y0[i]:>3} {Y1[i]:>3} {tau[i]:>+7d} {A[i]:>2} {obs:>11}  {miss}")
ate = tau.mean()
att = tau[A == 1].mean()
atc = tau[A == 0].mean()
naive = Y1[A == 1].mean() - Y0[A == 0].mean()
sel = Y0[A == 1].mean() - Y0[A == 0].mean()
print(f"   ATE = {ate:.2f}   ATT = {att:.2f}   ATC = {atc:.2f}")
print(f"   effects > 0: {(tau > 0).sum()}, = 0: {(tau == 0).sum()}, < 0: {(tau < 0).sum()}")
print(f"   naive difference of observed means = {Y1[A == 1].mean():.2f} - {Y0[A == 0].mean():.2f} = {naive:+.2f}")
print(f"   selection bias E[Y0|A=1] - E[Y0|A=0] = {Y0[A == 1].mean():.2f} - {Y0[A == 0].mean():.2f} = {sel:+.2f}")
print(f"   check: ATT + selection bias = {att + sel:+.2f}")

# Part B: interference. Outcome depends on own treatment and on housemates' treatment.
rng = np.random.default_rng(2017)
H, size = 50_000, 4
base = rng.normal(50, 10, (H, size))


def outcomes(a, b):
    others = (a.sum(axis=1, keepdims=True) - a) / (size - 1)
    return b + 2.0 * a + 6.0 * others


a_trial = (rng.random((H, size)) < 0.5).astype(float)
y_trial = outcomes(a_trial, base)
dim = y_trial[a_trial == 1].mean() - y_trial[a_trial == 0].mean()
y_all = outcomes(np.ones((H, size)), base)
y_none = outcomes(np.zeros((H, size)), base)
print("\nB) Interference within 4-person households (direct effect 2, spillover 6)")
print(f"   difference in means in a 50% individually randomized trial = {dim:+.4f}  (expected +2.0000)")
print(f"   mean if everyone treated - mean if no one treated = {y_all.mean() - y_none.mean():+.4f}")
for k in (0, 1, 3):
    a_h = np.zeros((1, size))
    a_h[0, :k + 1] = 1
    y_h = outcomes(a_h, base[:1])
    print(f"   unit 1 of household 1, treated, {k} housemate(s) treated: Y = {y_h[0, 0]:.2f}")

# Part C: ATE versus ATT when effects differ by a measured L and L drives treatment.
rng = np.random.default_rng(2018)
N = 200_000
L = (rng.random(N) < 0.3).astype(int)
y0 = 50 - 10 * L + rng.normal(0, 5, N)
t = 4 + 8 * L + rng.normal(0, 2, N)
y1 = y0 + t
pA = np.where(L == 1, 0.7, 0.2)
a = (rng.random(N) < pA).astype(int)
y = np.where(a == 1, y1, y0)
print("\nC) Effects differ by L; L=1 units are treated more often")
print(f"   true (sample) ATE = {t.mean():.4f}  (exact 6.4000)")
print(f"   true (sample) ATT = {t[a == 1].mean():.4f}  (exact 8.8000)")
print(f"   naive difference = {y[a == 1].mean() - y[a == 0].mean():+.4f}  (exact {44 + 8.8 - (50 - 10 * 0.09 / 0.65):+.4f})")
d = [y[(L == l) & (a == 1)].mean() - y[(L == l) & (a == 0)].mean() for l in (0, 1)]
w_all = [np.mean(L == l) for l in (0, 1)]
w_trt = [np.mean(L[a == 1] == l) for l in (0, 1)]
print(f"   stratum differences: L=0 {d[0]:.4f}, L=1 {d[1]:.4f}")
print(f"   standardized with P(L) weights {w_all[1]:.4f} for L=1: {w_all[0] * d[0] + w_all[1] * d[1]:.4f}  (estimates ATE)")
print(f"   standardized with P(L|A=1) weights {w_trt[1]:.4f} for L=1: {w_trt[0] * d[0] + w_trt[1] * d[1]:.4f}  (estimates ATT)")
