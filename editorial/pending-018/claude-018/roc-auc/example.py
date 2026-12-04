# ROC curves and AUC from scratch on synthetic scores (numpy + standard library).
from statistics import NormalDist
import numpy as np


def roc_points(scores, labels):
    """ROC points from a threshold sweep; tied scores are passed together."""
    order = np.argsort(-scores, kind="mergesort")
    s, y = scores[order], labels[order]
    last = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]  # last index of each score group
    tp, fp = np.cumsum(y)[last], np.cumsum(1 - y)[last]
    fpr = np.r_[0.0, fp / (1 - labels).sum()]
    tpr = np.r_[0.0, tp / labels.sum()]
    return fpr, tpr, np.r_[np.inf, s[last]]


def trapezoid(x, y):
    return float(np.sum(np.diff(x) * (y[1:] + y[:-1]) / 2))


def pair_auc(pos, neg):
    """Share of (positive, negative) pairs ranked correctly; ties count one half."""
    diff = pos[:, None] - neg[None, :]
    return float(((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size)


def midranks(x):
    _, inverse, counts = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(counts) - (counts - 1) / 2)[inverse]  # tied values share their mean rank


def mann_whitney_auc(pos, neg):
    r = midranks(np.r_[pos, neg])
    u = r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2
    return u, u / (len(pos) * len(neg))


def upper_hull(fpr, tpr):
    hull = []
    for p in zip(fpr, tpr):
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (p[1] - hull[-2][1])
                                  - (hull[-1][1] - hull[-2][1]) * (p[0] - hull[-2][0])) >= 0:
            hull.pop()
        hull.append(p)
    return hull


def labelled(pos, neg):
    return np.r_[pos, neg], np.r_[np.ones(len(pos)), np.zeros(len(neg))]


# 1. Ten scores by hand, with one tie across the classes.
pos = np.array([0.9, 0.8, 0.6, 0.55, 0.3])
neg = np.array([0.7, 0.6, 0.4, 0.35, 0.2])
fpr, tpr, thr = roc_points(*labelled(pos, neg))
print("1. hand example: 5 positives, 5 negatives, one tied pair at 0.6")
for f, t, h in zip(fpr, tpr, thr):
    print("   threshold >= %-4s  FPR %.1f  TPR %.1f" % ("inf" if np.isinf(h) else h, f, t))
print("   trapezoid AUC %.3f | pairwise P(pos > neg) + 0.5 P(tie) %.3f" % (trapezoid(fpr, tpr), pair_auc(pos, neg)))
print("   tie broken in favour of the positive %.3f, against it %.3f"
      % (pair_auc(pos + np.where(pos == 0.6, 1e-9, 0), neg), pair_auc(pos - np.where(pos == 0.6, 1e-9, 0), neg)))

# 2. A larger synthetic test set: binormal scores, 200 positives and 2000 negatives.
rng = np.random.default_rng(61)
pos, neg = rng.normal(1.2, 1.0, 200), rng.normal(0.0, 1.0, 2000)
s, y = labelled(pos, neg)
fpr, tpr, thr = roc_points(s, y)
u, auc_u = mann_whitney_auc(pos, neg)
print()
print("2. 200 positives, 2000 negatives, positives ~ N(1.2, 1), negatives ~ N(0, 1)")
print("   trapezoid AUC %.4f | Mann-Whitney U %.0f / (200 x 2000) = %.4f | binormal value %.4f"
      % (trapezoid(fpr, tpr), u, auc_u, NormalDist().cdf(1.2 / np.sqrt(2))))

# 3. Invariances: a monotone transform and a change in class prevalence.
prob = 1 / (1 + np.exp(-(4 * s - 9)))  # squashed into badly calibrated "probabilities"
f2, t2, _ = roc_points(prob, y)
print()
print("3. monotone transform p = 1 / (1 + exp(-(4s - 9))) keeps the ranking")
print("   AUC on s %.4f, AUC on p %.4f; mean p %.3f vs actual positive share %.3f"
      % (trapezoid(fpr, tpr), trapezoid(f2, t2), prob.mean(), y.mean()))
print("   the same scores with every negative copied k times (threshold s >= 1.5):")
for k in (1, 5, 50):
    sk, yk = labelled(pos, np.tile(neg, k))
    fk, tk, _ = roc_points(sk, yk)
    pred = sk >= 1.5
    print("   k=%-3d prevalence %.4f  AUC %.4f  TPR %.3f  FPR %.3f  precision %.3f"
          % (k, yk.mean(), trapezoid(fk, tk), pred[yk == 1].mean(), pred[yk == 0].mean(), yk[pred].mean()))

# 4. Choosing an operating point: iso-cost lines touch the convex hull.
hull = upper_hull(fpr, tpr)
print()
print("4. operating point by expected cost (ROC has %d points, its convex hull %d)" % (len(fpr), len(hull)))
for label, pi, c_fp, c_fn in [("negatives 10:1, equal costs", 1 / 11, 1, 1),
                              ("balanced, a miss costs 10x", 0.5, 1, 10)]:
    m = c_fp * (1 - pi) / (c_fn * pi)
    cost = pi * c_fn * (1 - tpr) + (1 - pi) * c_fp * fpr
    i = int(np.argmin(cost))
    on_hull = (fpr[i], tpr[i]) in hull
    print("   %-28s slope m = %5.2f  -> threshold %.3f  FPR %.3f  TPR %.3f  cost %.4f  on hull: %s"
          % (label, m, thr[i], fpr[i], tpr[i], cost[i], on_hull))

# 5. Partial AUC: two models with nearly equal AUC that differ at low FPR.
q = (np.arange(4000) + 0.5) / 4000  # evenly spaced quantiles, no sampling noise
z = np.array([NormalDist().inv_cdf(v) for v in q])
neg_q = z
models = {"A: positives N(1.31, 1)  ": 1.31 + z, "B: positives N(2.24, 2.2)": 2.24 + 2.2 * z}
print()
print("5. full and partial AUC (FPR <= 0.1), 4000 quantile scores per class")
for name, pos_q in models.items():
    f, t, _ = roc_points(*labelled(pos_q, neg_q))
    stop = np.searchsorted(f, 0.1, "right")
    fp_ = np.r_[f[:stop], 0.1]
    tp_ = np.r_[t[:stop], np.interp(0.1, f[stop - 1:stop + 1], t[stop - 1:stop + 1])]
    raw = trapezoid(fp_, tp_)
    mcclish = 0.5 * (1 + (raw - 0.5 * 0.1 ** 2) / (0.1 - 0.5 * 0.1 ** 2))
    print("   %s AUC %.3f  partial AUC %.4f (of max 0.1)  standardized %.3f  TPR at FPR 0.1 %.3f"
          % (name, trapezoid(f, t), raw, mcclish, tp_[-1]))

# 6. Uncertainty: Hanley-McNeil standard error and a stratified bootstrap.
def hanley_se(theta, n_pos, n_neg, q1=None, q2=None):
    if q1 is None:  # Hanley and McNeil's shortcut from a negative exponential model
        q1, q2 = theta / (2 - theta), 2 * theta ** 2 / (1 + theta)
    return np.sqrt((theta * (1 - theta) + (n_pos - 1) * (q1 - theta ** 2)
                    + (n_neg - 1) * (q2 - theta ** 2)) / (n_pos * n_neg))


print()
print("6. uncertainty of AUC")
print("   Hanley-McNeil check, theta 0.85: SE %.4f with 40+40 cases, %.4f with 60+60"
      % (hanley_se(0.85, 40, 40), hanley_se(0.85, 60, 60)))
small_pos, small_neg = pos[:50], neg[:500]
auc_small = pair_auc(small_pos, small_neg)
se = hanley_se(auc_small, 50, 500)
above = (small_pos[:, None] > small_neg[None, :]).astype(float)  # no ties in these scores
q1_hat, q2_hat = np.mean(above.mean(0) ** 2), np.mean(above.mean(1) ** 2)
se_data = hanley_se(auc_small, 50, 500, q1_hat, q2_hat)
boot = np.empty(2000)
for b in range(2000):
    boot[b] = pair_auc(rng.choice(small_pos, 50), rng.choice(small_neg, 500))
lo, hi = np.percentile(boot, [2.5, 97.5])
print("   50 positives, 500 negatives: AUC %.3f" % auc_small)
print("   Hanley-McNeil 95%% interval %.3f to %.3f (SE %.4f)" % (auc_small - 1.96 * se, auc_small + 1.96 * se, se))
print("   same formula, Q1 = %.4f and Q2 = %.4f estimated from the data: interval %.3f to %.3f (SE %.4f)"
      % (q1_hat, q2_hat, auc_small - 1.96 * se_data, auc_small + 1.96 * se_data, se_data))
print("   stratified bootstrap, 2000 resamples: 95%% interval %.3f to %.3f (SD %.4f)" % (lo, hi, boot.std()))
