# Confusion matrices on synthetic data: a 1% prevalence screening test,
# rates that move with prevalence, a cost-based threshold, a 3-class matrix
# with row and column normalization, and MCC versus F1 and accuracy.
import numpy as np

rng = np.random.default_rng(2018)


def counts(y, yhat):
    tp = int(np.sum((y == 1) & (yhat == 1)))
    fp = int(np.sum((y == 0) & (yhat == 1)))
    fn = int(np.sum((y == 1) & (yhat == 0)))
    tn = int(np.sum((y == 0) & (yhat == 0)))
    return tp, fp, fn, tn


def ratio(a, b):
    return a / b if b else float("nan")


def mcc(tp, fp, fn, tn):
    d = (tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)
    return (tp * tn - fp * fn) / np.sqrt(d) if d else float("nan")


def show(x, digits=3):
    return "undefined" if np.isnan(x) else f"{x:.{digits}f}"


def report(name, tp, fp, fn, tn):
    n = tp + fp + fn + tn
    print(f"{name}")
    print(f"                 predicted +  predicted -")
    print(f"  actual +       {tp:11d}  {fn:11d}")
    print(f"  actual -       {fp:11d}  {tn:11d}")
    print(f"  accuracy {ratio(tp + tn, n):.4f}  sensitivity {ratio(tp, tp + fn):.3f}"
          f"  specificity {ratio(tn, tn + fp):.4f}  FPR {ratio(fp, fp + tn):.4f}")
    print(f"  PPV {show(ratio(tp, tp + fp))}  NPV {ratio(tn, tn + fn):.4f}"
          f"  balanced accuracy {0.5 * (ratio(tp, tp + fn) + ratio(tn, tn + fp)):.3f}"
          f"  MCC {show(mcc(tp, fp, fn, tn))}")


# 1. Screening: 20000 people, exactly 1% have the condition.
n, n_pos = 20000, 200
y = np.zeros(n, dtype=int)
y[:n_pos] = 1
score = np.where(y == 1, rng.normal(2.5, 1.0, n), rng.normal(0.0, 1.0, n))
print("1. screening population: n=20000, positives=200 (prevalence 0.01)")
report("always 'negative'", *counts(y, np.zeros(n, dtype=int)))
yhat = (score >= 1.645).astype(int)
tp, fp, fn, tn = counts(y, yhat)
report("score >= 1.645", tp, fp, fn, tn)
print(f"  of {tp + fp} positive calls, {fp} are false alarms\n")

# 2. Same sensitivity and specificity, different prevalence.
sens, spec = 0.90, 0.95
print("2. sensitivity 0.90 and specificity 0.95 held fixed")
print("   prevalence   accuracy    PPV     NPV")
for pi in (0.5, 0.1, 0.01, 0.001):
    acc = pi * sens + (1 - pi) * spec
    ppv = pi * sens / (pi * sens + (1 - pi) * (1 - spec))
    npv = (1 - pi) * spec / ((1 - pi) * spec + pi * (1 - sens))
    print(f"   {pi:10.3f}   {acc:8.4f}  {ppv:6.3f}  {npv:7.5f}")
print()

# 3. Costs: a missed case costs 200, a false alarm costs 1.
c_fn, c_fp = 200.0, 1.0
logit = np.log(0.01 / 0.99) + 2.5 * score - 3.125  # exact posterior log-odds here
post = 1 / (1 + np.exp(-logit))
p_star = c_fp / (c_fp + c_fn)
print(f"3. costs: false negative {c_fn:.0f}, false positive {c_fp:.0f};"
      f" flag when P(positive | score) >= {p_star:.4f}")
rules = [("always negative", np.zeros(n, dtype=int)),
         ("always positive", np.ones(n, dtype=int)),
         ("score >= 1.645", yhat),
         ("cost rule", (post >= p_star).astype(int))]
for name, pred in rules:
    tp_, fp_, fn_, tn_ = counts(y, pred)
    cost = c_fn * fn_ + c_fp * fp_
    print(f"   {name:16s} TP {tp_:3d} FP {fp_:5d} FN {fn_:3d}  total cost {cost:6.0f}"
          f"  accuracy {(tp_ + tn_) / n:.4f}")
cut = (np.log(p_star / (1 - p_star)) - np.log(0.01 / 0.99) + 3.125) / 2.5
print(f"   the cost rule is the score threshold {cut:.3f}\n")

# 4. Three classes: rows are true classes, columns are predictions.
names = ["billing", "technical", "account"]
true_n = [600, 300, 100]
probs = np.array([[0.90, 0.07, 0.03],
                  [0.10, 0.80, 0.10],
                  [0.25, 0.15, 0.60]])
yt = np.repeat(np.arange(3), true_n)
yp = np.array([rng.choice(3, p=probs[k]) for k in yt])
C = np.zeros((3, 3), dtype=int)
np.add.at(C, (yt, yp), 1)
print("4. three-class matrix (rows = true, columns = predicted)")
print("   " + " " * 9 + "".join(f"{s:>11s}" for s in names))
for k in range(3):
    print(f"   {names[k]:9s}" + "".join(f"{v:11d}" for v in C[k]))
rows = C / C.sum(axis=1, keepdims=True)
cols = C / C.sum(axis=0, keepdims=True)
print("   row-normalized diagonal (recall):    " + "  ".join(f"{v:.3f}" for v in np.diag(rows)))
print("   column-normalized diagonal (precision): " + "  ".join(f"{v:.3f}" for v in np.diag(cols)))
print(f"   account cases predicted as billing: {rows[2, 0]:.3f} of true account rows;"
      f" {cols[2, 0]:.3f} of billing predictions are account cases")
t, p = C.sum(axis=1), C.sum(axis=0)
c, s = np.trace(C), C.sum()
mcc3 = (c * s - p @ t) / np.sqrt((s**2 - p @ p) * (s**2 - t @ t))
print(f"   accuracy {c / s:.3f}  multiclass MCC {mcc3:.3f}\n")

# 5. MCC versus F1 and accuracy on an imbalanced matrix, and class swapping.
def f1(tp, fp, fn, tn):
    return 2 * tp / (2 * tp + fp + fn)


print("5. one matrix, three summaries")
for name, m in [("91 positives, 9 negatives: TP 90 FN 1 TN 0 FP 9", (90, 9, 1, 0)),
                ("same matrix, labels swapped", (0, 1, 9, 90)),
                ("screening rule from part 1", (tp, fp, fn, tn))]:
    a, b, cc, d = m
    print(f"   {name:48s} accuracy {(a + d) / sum(m):.3f}  F1 {f1(*m):.3f}  MCC {mcc(*m):.3f}")
