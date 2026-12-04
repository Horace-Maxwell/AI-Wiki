# Why fairness criteria conflict when base rates differ, and what group-specific
# thresholds cost in accuracy. All data are synthetic.
import numpy as np

rng = np.random.default_rng(1703)
N = 100000  # people per group
p = {"a": rng.beta(3, 7, N), "b": rng.beta(5, 5, N)}  # true chance of Y = 1
y = {g: (rng.random(N) < p[g]).astype(int) for g in p}
s = p  # calibrated score: among people with score v, a share v have Y = 1


def confusion(g, t):
    yhat = s[g] >= t
    tp = np.sum(yhat & (y[g] == 1))
    fp = np.sum(yhat & (y[g] == 0))
    fn = np.sum(~yhat & (y[g] == 1))
    tn = np.sum(~yhat & (y[g] == 0))
    return tp, fp, fn, tn


print("1) One calibrated score, one threshold (0.5)")
for g in ("a", "b"):
    tp, fp, fn, tn = confusion(g, 0.5)
    prev = (tp + fn) / N
    ppv, fnr, fpr = tp / (tp + fp), fn / (tp + fn), fp / (fp + tn)
    implied = prev / (1 - prev) * (1 - ppv) / ppv * (1 - fnr)
    print("  group %s: base rate %.3f  PPV %.3f  FNR %.3f  FPR %.3f  (identity gives FPR %.3f)"
          % (g, prev, ppv, fnr, fpr, implied))

pa, pb = y["a"].mean(), y["b"].mean()
tp, fp, fn, tn = confusion("a", 0.5)
ppv_a, fnr_a, fpr_a = tp / (tp + fp), fn / (tp + fn), fp / (fp + tn)
fpr_b_forced = pb / (1 - pb) * (1 - ppv_a) / ppv_a * (1 - fnr_a)
print("  if group b had group a's PPV and FNR, its FPR would have to be %.3f (group a: %.3f)"
      % (fpr_b_forced, fpr_a))

print("\n2) Kleinberg et al.'s balance conditions for the same score")
for g in ("a", "b"):
    x = s[g][y[g] == 0].mean()  # average score of negatives
    v = s[g][y[g] == 1].mean()  # average score of positives
    base = y[g].mean()
    print("  group %s: mean score of negatives %.3f, of positives %.3f; "
          "(1-base)*x + base*v = %.3f vs base rate %.3f"
          % (g, x, v, (1 - base) * x + base * v, base))


def roc(g):
    ts = np.linspace(0, 1, 1001)
    pos, neg = s[g][y[g] == 1], s[g][y[g] == 0]
    tpr = np.array([(pos >= t).mean() for t in ts])
    fpr = np.array([(neg >= t).mean() for t in ts])
    return ts, tpr, fpr


R = {g: roc(g) for g in ("a", "b")}
base = {"a": pa, "b": pb}


def error(g, tpr, fpr):
    return base[g] * (1 - tpr) + (1 - base[g]) * fpr


def summary(name, pts):
    err = 0.5 * (error("a", *pts["a"]) + error("b", *pts["b"]))
    print("  %-28s accuracy %.4f | a: TPR %.3f FPR %.3f | b: TPR %.3f FPR %.3f"
          % (name, 1 - err, pts["a"][0], pts["a"][1], pts["b"][0], pts["b"][1]))
    return 1 - err


print("\n3) Accuracy under different constraints (both groups equal in size)")
i5 = 500  # index of threshold 0.5
best = summary("one threshold 0.5", {g: (R[g][1][i5], R[g][2][i5]) for g in R})

# Equal opportunity: same TPR in both groups, one deterministic threshold each.
cands = []
for i in range(1001):
    tpr_a, fpr_a = R["a"][1][i], R["a"][2][i]
    j = np.argmin(np.abs(R["b"][1] - tpr_a))
    pts = {"a": (tpr_a, fpr_a), "b": (R["b"][1][j], R["b"][2][j])}
    err = 0.5 * (error("a", *pts["a"]) + error("b", *pts["b"]))
    cands.append((err, i, j, pts))
err, i, j, pts = min(cands, key=lambda c: c[0])
eo = summary("equal opportunity", pts)
print("    thresholds: a %.3f, b %.3f" % (R["a"][0][i], R["b"][0][j]))

# Equalized odds: same TPR and FPR. A group whose ROC curve lies higher at the
# chosen FPR must be pulled down by randomizing (mix its threshold rule with a
# coin flip that accepts a share FPR of everyone, which keeps FPR fixed).
cands = []
for f in np.linspace(0, 1, 1001):
    tops = {g: np.interp(f, R[g][2][::-1], R[g][1][::-1]) for g in R}
    t = min(tops.values())
    pts = {g: (t, f) for g in R}
    err = 0.5 * (error("a", t, f) + error("b", t, f))
    cands.append((err, f, tops, pts))
err, f, tops, pts = min(cands, key=lambda c: c[0])
eod = summary("equalized odds (randomized)", pts)
hi = max(tops, key=tops.get)
q = (pts[hi][0] - f) / (tops[hi] - f)
print("    group %s keeps its threshold rule with probability %.3f, else flips a coin"
      " that accepts with probability %.3f" % (hi, q, f))

# Demographic parity: same selection rate, one threshold each.
cands = []
for i in range(1001):
    sel_a = (s["a"] >= R["a"][0][i]).mean()
    t_b = np.quantile(s["b"], 1 - sel_a)
    j = int(np.clip(np.searchsorted(R["b"][0], t_b), 0, 1000))
    pts = {"a": (R["a"][1][i], R["a"][2][i]), "b": (R["b"][1][j], R["b"][2][j])}
    err = 0.5 * (error("a", *pts["a"]) + error("b", *pts["b"]))
    cands.append((err, i, j, pts))
err, i, j, pts = min(cands, key=lambda c: c[0])
dp = summary("demographic parity", pts)
print("    thresholds: a %.3f, b %.3f; selection rates a %.3f, b %.3f"
      % (R["a"][0][i], R["b"][0][j], (s["a"] >= R["a"][0][i]).mean(),
         (s["b"] >= R["b"][0][j]).mean()))

print("\n  accuracy lost vs one threshold: equal opportunity %.4f, equalized odds %.4f,"
      " demographic parity %.4f" % (best - eo, best - eod, best - dp))
