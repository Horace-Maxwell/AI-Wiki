# Precision-recall curves, average precision and PR interpolation on synthetic scores.
from statistics import NormalDist
import numpy as np


def pr_points(scores, labels):
    """Recall and precision after each group of tied scores, from the top score down."""
    order = np.argsort(-scores, kind="mergesort")
    s, y = scores[order], labels[order]
    last = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]
    tp, fp = np.cumsum(y)[last], np.cumsum(1 - y)[last]
    return tp / labels.sum(), tp / (tp + fp), tp, fp


def average_precision(recall, precision):
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))  # step sum, no interpolation


def linear_area(recall, precision):
    r, p = np.r_[0.0, recall], np.r_[precision[0], precision]
    return float(np.sum(np.diff(r) * (p[1:] + p[:-1]) / 2))


def segment_area(r1, p1, r2, p2):
    """Exact area under the PR interpolation that is a straight line in ROC space."""
    if r2 <= r1:
        return 0.0
    a = 1 + (1 - p2) * r2 / (p2 * (r2 - r1)) - (1 - p1) * r1 / (p1 * (r2 - r1))
    b = (1 - p1) * r1 / p1 - (1 - p2) * r1 * r2 / (p2 * (r2 - r1)) + (1 - p1) * r1 ** 2 / (p1 * (r2 - r1))
    if abs(b) < 1e-15:
        return (r2 - r1) / a
    return (a * r2 - b * np.log(a * r2 + b) - a * r1 + b * np.log(a * r1 + b)) / a ** 2


def interpolated_area(recall, precision):
    r, p = np.r_[0.0, recall], np.r_[precision[0], precision]
    return float(sum(segment_area(r[i], p[i], r[i + 1], p[i + 1]) for i in range(len(r) - 1)))


def roc_auc(scores, labels):
    _, inverse, counts = np.unique(scores, return_inverse=True, return_counts=True)
    ranks = (np.cumsum(counts) - (counts - 1) / 2)[inverse]
    n_pos, n_neg = labels.sum(), len(labels) - labels.sum()
    return float((ranks[labels == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def labelled(pos, neg):
    return np.r_[pos, neg], np.r_[np.ones(len(pos)), np.zeros(len(neg))]


def quantile_scores(n, mean=0.0, sd=1.0):
    return np.array([mean + sd * NormalDist().inv_cdf((i + 0.5) / n) for i in range(n)])


# 1. Twelve scores by hand: 4 positives, 8 negatives.
pos = np.array([0.95, 0.80, 0.60, 0.30])
neg = np.array([0.85, 0.70, 0.65, 0.50, 0.40, 0.35, 0.20, 0.10])
s, y = labelled(pos, neg)
r, p, tp, fp = pr_points(s, y)
print("1. hand example: 4 positives, 8 negatives (prevalence 0.333)")
for t, f, rr, pp in zip(tp, fp, r, p):
    print("   TP %d FP %d  recall %.2f  precision %.3f" % (t, f, rr, pp))
print("   AP step sum %.4f | mean precision at each positive %.4f | linear trapezoid %.4f"
      % (average_precision(r, p), np.mean(p[np.diff(np.r_[0, tp]) == 1]), linear_area(r, p)))

# 2. Davis and Goadrich's interpolation example: 20 positives, 2000 negatives.
tp_a, fp_a, tp_b, fp_b, n_pos = 5, 5, 10, 30, 20
skew = (fp_b - fp_a) / (tp_b - tp_a)
print()
print("2. interpolating from A (TP 5, FP 5) to B (TP 10, FP 30); local skew %.0f negatives per positive" % skew)
for x in range(tp_b - tp_a + 1):
    t, f = tp_a + x, fp_a + skew * x
    lin = 0.5 + (0.25 - 0.5) * x / (tp_b - tp_a)
    print("   TP %2d FP %2.0f  recall %.2f  precision %.3f  (straight line in PR space: %.3f)" % (t, f, t / n_pos, t / (t + f), lin))
print("   area from recall 0.25 to 0.50: correct %.4f, straight line %.4f"
      % (segment_area(0.25, 0.5, 0.5, 0.25), 0.25 * (0.5 + 0.25) / 2))

# 3. One point (recall 0.02, precision 1) joined to the end point, 433 positives and 56164 negatives.
end_p = 433 / (433 + 56164)
print()
print("3. a single PR point (0.02, 1.00) with the end point (1.00, %.4f)" % end_p)
print("   area with correct interpolation %.3f, with a straight line %.3f"
      % (0.02 + segment_area(0.02, 1.0, 1.0, end_p), 0.02 + 0.98 * (1 + end_p) / 2))

# 4. Coarse scores create ties, so neighbouring PR points are far apart.
rng = np.random.default_rng(2013)
pos, neg = rng.normal(1.5, 1.0, 100), rng.normal(0.0, 1.0, 1900)
for label, digits in [("raw scores", 6), ("scores rounded to 0.5", None)]:
    sp = np.round(pos, digits) if digits else np.round(pos * 2) / 2
    sn = np.round(neg, digits) if digits else np.round(neg * 2) / 2
    s, y = labelled(sp, sn)
    r, p, _, _ = pr_points(s, y)
    print() if digits else None
    print("4. %-22s %4d PR points  AP %.4f  correct interpolation %.4f  linear trapezoid %.4f  ROC-AUC %.4f"
          % (label, len(r), average_precision(r, p), interpolated_area(r, p), linear_area(r, p), roc_auc(s, y)))

# 5. Same ROC-AUC, different PR-AUC: the model that ranks a few positives very high wins under imbalance.
neg_q = quantile_scores(39600)
models = {"A: positives N(1.31, 1)  ": quantile_scores(400, 1.31, 1.0),
          "B: positives N(2.24, 2.2)": quantile_scores(400, 2.24, 2.2)}
print()
print("5. two models, 400 positives (quantile scores), negatives at 1% and 50% prevalence")
for name, pos_q in models.items():
    out = []
    for neg_set in (neg_q, neg_q[::99]):
        s, y = labelled(pos_q, neg_set)
        r, p, _, _ = pr_points(s, y)
        out.append((roc_auc(s, y), average_precision(r, p)))
    print("   %s ROC-AUC %.3f / %.3f   AP at 1%% %.3f   AP at 50%% %.3f" % (name, out[0][0], out[1][0], out[0][1], out[1][1]))

# 6. The baseline equals the prevalence, so AP from different test sets is not comparable directly.
print()
print("6. random scores (average AP over 200 shuffles) and model A at three prevalences")
pos_a = models["A: positives N(1.31, 1)  "]
for n_neg in (400, 3600, 39600):
    y = np.r_[np.ones(400), np.zeros(n_neg)]
    rand_ap = np.mean([average_precision(*pr_points(rng.permutation(len(y)).astype(float), y)[:2]) for _ in range(200)])
    s = np.r_[pos_a, neg_q[::39600 // n_neg]]
    r, p, tp, fp = pr_points(s, y)
    tpr, fpr = tp / 400, fp / n_neg
    target = 0.05  # precision rebuilt from TPR and FPR at a common prevalence
    p_target = target * tpr / (target * tpr + (1 - target) * fpr)
    print("   prevalence %.3f  random AP %.3f  model A AP %.3f  ROC-AUC %.3f  AP re-weighted to 5%% prevalence %.3f"
          % (400 / (400 + n_neg), rand_ap, average_precision(r, p), roc_auc(s, y), average_precision(r, p_target)))

# 7. Confidence intervals for AP on one sample with 100 positives and 900 negatives.
pos, neg = rng.normal(1.5, 1.0, 100), rng.normal(0.0, 1.0, 900)
s, y = labelled(pos, neg)
ap = average_precision(*pr_points(s, y)[:2])
z = NormalDist().inv_cdf(0.975)
half = z * np.sqrt(ap * (1 - ap) / 100)
eta, tau = np.log(ap / (1 - ap)), 1 / np.sqrt(100 * ap * (1 - ap))
boot = [average_precision(*pr_points(*labelled(rng.choice(pos, 100), rng.choice(neg, 900)))[:2]) for _ in range(1000)]
print()
print("7. one sample, 100 positives and 900 negatives: AP %.3f" % ap)
print("   binomial interval %.3f to %.3f" % (ap - half, ap + half))
print("   logit interval    %.3f to %.3f" % (1 / (1 + np.exp(-(eta - z * tau))), 1 / (1 + np.exp(-(eta + z * tau)))))
print("   stratified bootstrap (1000 resamples, percentiles) %.3f to %.3f" % tuple(np.percentile(boot, [2.5, 97.5])))
