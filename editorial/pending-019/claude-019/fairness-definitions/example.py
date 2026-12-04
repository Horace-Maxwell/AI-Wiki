# Checking group fairness criteria on one synthetic score, plus small checks of
# individual and counterfactual fairness. All data are synthetic.
import numpy as np

rng = np.random.default_rng(2016)
N = 50000  # people per group

# Each person has a true chance p of the positive outcome (say, repaying a loan).
# The groups differ in their mix of chances, so their base rates differ.
p = {"a": rng.beta(2, 4, N), "b": rng.beta(3, 3, N)}
y = {g: (rng.random(N) < p[g]).astype(int) for g in p}
score = p  # the score equals the true chance, so it is calibrated in each group


def rates(s, yy, t):
    yhat = s >= t
    sel = yhat.mean()
    tpr = yhat[yy == 1].mean()
    fpr = yhat[yy == 0].mean()
    ppv = yy[yhat].mean()
    return sel, tpr, fpr, ppv


def report(title, thresholds):
    print(title)
    out = {}
    for g in ("a", "b"):
        out[g] = rates(score[g], y[g], thresholds[g])
        sel, tpr, fpr, ppv = out[g]
        print("  group %s  threshold %.3f  selection %.3f  TPR %.3f  FPR %.3f  PPV %.3f"
              % (g, thresholds[g], sel, tpr, fpr, ppv))
    gaps = [abs(out["a"][k] - out["b"][k]) for k in range(4)]
    print("  gaps: selection %.3f  TPR %.3f  FPR %.3f  PPV %.3f" % tuple(gaps))
    return out


print("base rates: group a %.3f, group b %.3f" % (y["a"].mean(), y["b"].mean()))
print()
report("one threshold for everyone (0.5):", {"a": 0.5, "b": 0.5})

print("\ncalibration by group (share positive among people in each score bin):")
edges = np.linspace(0, 1, 6)
for lo, hi in zip(edges[:-1], edges[1:]):
    row = []
    for g in ("a", "b"):
        m = (score[g] >= lo) & (score[g] < hi)
        row.append("%s %.3f (n=%5d)" % (g, y[g][m].mean(), m.sum()))
    print("  score %.1f-%.1f: %s   %s" % (lo, hi, row[0], row[1]))

# Demographic parity: pick group b's threshold so both groups are selected at
# the same rate as group a is at 0.5.
target = (score["a"] >= 0.5).mean()
t_b = np.quantile(score["b"], 1 - target)
print()
report("group thresholds that equalize selection rates:", {"a": 0.5, "b": t_b})

# Individual fairness (Dwork et al.): similar people should get similar
# distributions over decisions. Task metric here: d(x, x') = 5 * |score gap|.
# Look at everyone in group b whose score is within 0.01 of the threshold.
w = score["b"][np.abs(score["b"] - 0.5) < 0.01]
gap = np.abs(w[:, None] - w[None, :])
d = 5 * gap
hard = (w >= 0.5).astype(float)
soft = np.clip((w - 0.4) / 0.2, 0, 1)  # accept with this probability
tv_hard = np.abs(hard[:, None] - hard[None, :])
tv_soft = np.abs(soft[:, None] - soft[None, :])
pairs = len(w) * (len(w) - 1) // 2
print("\nindividual fairness: %d people in group b within 0.01 of the threshold, %d pairs"
      % (len(w), pairs))
print("  hard threshold at 0.5: share of pairs with D_tv > d: %.3f"
      % ((np.sum(tv_hard > d + 1e-12) / 2) / pairs))
print("  randomized rule (accept with prob. clip((s-0.4)/0.2)): share %.3f, largest D_tv/d %.3f"
      % ((np.sum(tv_soft > d + 1e-12) / 2) / pairs, np.max(tv_soft[gap > 0] / d[gap > 0])))

# Counterfactual fairness (Kusner et al.), in outline. Assumed causal model:
# U = latent skill, independent of A; X = U + 1.0 * A (the measurement is
# shifted for group A = 1); Y depends on U only.
M = 40000
A = rng.integers(0, 2, M)
U = rng.normal(0, 1, M)
X = U + 1.0 * A
Y = (U + rng.normal(0, 0.5, M) > 0.5).astype(int)
shift = X[A == 1].mean() - X[A == 0].mean()  # estimated effect of A on X
U_hat = X - shift * A  # abduction under the assumed model
X_cf = U_hat + shift * (1 - A)  # same person, A flipped

unaware = X > 0.5 + 0.5 * shift  # ignores A, uses X directly
unaware_cf = X_cf > 0.5 + 0.5 * shift
resid = U_hat > 0.5  # uses only the part of X not caused by A
resid_cf = (X_cf - shift * (1 - A)) > 0.5
print("\ncounterfactual check (estimated shift of X by A: %.3f):" % shift)
print("  'unaware' rule on X:      decisions that flip when A is flipped %.3f, accuracy %.3f"
      % (np.mean(unaware != unaware_cf), np.mean(unaware == Y)))
print("  rule on residual X - shift*A: flips %.3f, accuracy %.3f"
      % (np.mean(resid != resid_cf), np.mean(resid == Y)))
print("  selection rate by A, unaware: %.3f vs %.3f; residual: %.3f vs %.3f"
      % (unaware[A == 0].mean(), unaware[A == 1].mean(),
         resid[A == 0].mean(), resid[A == 1].mean()))
