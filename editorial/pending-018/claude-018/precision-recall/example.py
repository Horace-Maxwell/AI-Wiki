# Precision, recall, F1 and F-beta on synthetic data: the threshold trade-off,
# how beta moves the best threshold, macro, micro and weighted averaging on
# imbalanced classes, and why precision falls with prevalence.
import numpy as np

rng = np.random.default_rng(1979)


def prf(tp, fp, fn, beta=1.0):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    b2 = beta * beta
    f = (1 + b2) * tp / ((1 + b2) * tp + fp + b2 * fn) if tp + fp + fn else 0.0
    return p, r, f


# 1. A scored spam filter: 2000 messages, about 11% spam.
n = 2000
x = rng.normal(0.0, 1.0, n)
prob = 1 / (1 + np.exp(-(2.2 * x - 3.4)))
y = (rng.uniform(0, 1, n) < prob).astype(int)
print(f"1. {n} messages, {y.sum()} spam (prevalence {y.mean():.3f})")
print("   threshold  flagged   TP   FP   FN  precision  recall    F1    F0.5    F2")
best = {0.5: (-1, 0), 1.0: (-1, 0), 2.0: (-1, 0)}
for t in np.round(np.arange(0.1, 0.95, 0.1), 2):
    yhat = prob >= t
    tp = int(np.sum(yhat & (y == 1)))
    fp = int(np.sum(yhat & (y == 0)))
    fn = int(np.sum(~yhat & (y == 1)))
    p, r, f1 = prf(tp, fp, fn)
    f05 = prf(tp, fp, fn, 0.5)[2]
    f2 = prf(tp, fp, fn, 2.0)[2]
    for b, fb in ((0.5, f05), (1.0, f1), (2.0, f2)):
        if fb > best[b][0]:
            best[b] = (fb, t)
    print(f"   {t:9.1f}  {tp + fp:7d}  {tp:3d}  {fp:3d}  {fn:3d}  {p:9.3f}  {r:6.3f}"
          f"  {f1:5.3f}  {f05:5.3f}  {f2:5.3f}")
for b in (0.5, 1.0, 2.0):
    print(f"   best F{b:g} on this grid: {best[b][0]:.3f} at threshold {best[b][1]:.1f}")
print()

# 2. Harmonic versus arithmetic mean, and the effect of beta.
print("2. combining one precision and one recall")
for p, r in ((0.8, 0.5), (1.0, 0.02)):
    fb = [(1 + b * b) * p * r / (b * b * p + r) for b in (0.5, 1.0, 2.0)]
    print(f"   P={p:.2f} R={r:.2f}  arithmetic mean {(p + r) / 2:.3f}"
          f"  F0.5 {fb[0]:.3f}  F1 {fb[1]:.3f}  F2 {fb[2]:.3f}")
print()

# 3. Averaging over three imbalanced classes (rows = true, columns = predicted).
names = ["ok", "late", "lost"]
C = np.array([[880, 15, 5],
              [30, 45, 5],
              [12, 4, 4]])
tp = np.diag(C)
fp = C.sum(axis=0) - tp
fn = C.sum(axis=1) - tp
support = C.sum(axis=1)
P, R, F = (np.array(v) for v in zip(*[prf(tp[k], fp[k], fn[k]) for k in range(3)]))
print("3. per-class scores")
for k in range(3):
    print(f"   {names[k]:5s} support {support[k]:4d}  precision {P[k]:.3f}"
          f"  recall {R[k]:.3f}  F1 {F[k]:.3f}")
mp, mr, mf = prf(tp.sum(), fp.sum(), fn.sum())
w = support / support.sum()
print(f"   macro    precision {P.mean():.3f}  recall {R.mean():.3f}  F1 {F.mean():.3f}")
print(f"   weighted precision {w @ P:.3f}  recall {w @ R:.3f}  F1 {w @ F:.3f}")
print(f"   micro    precision {mp:.3f}  recall {mr:.3f}  F1 {mf:.3f}"
      f"  (accuracy {tp.sum() / C.sum():.3f})")
hm = 2 * P.mean() * R.mean() / (P.mean() + R.mean())
print(f"   harmonic mean of macro precision and macro recall: {hm:.3f}")
print()

# 4. Same classifier, different prevalence: keep recall and FPR fixed.
t = 0.5
yhat = prob >= t
tp1 = int(np.sum(yhat & (y == 1)))
fp1 = int(np.sum(yhat & (y == 0)))
tpr = tp1 / y.sum()
fpr = fp1 / (n - y.sum())
print(f"4. threshold {t}: recall {tpr:.3f}, false positive rate {fpr:.4f}")
print("   prevalence  precision  recall")
for g in (0.5, y.mean(), 0.01, 0.001):
    prec = tpr * g / (tpr * g + fpr * (1 - g))
    print(f"   {g:10.3f}  {prec:9.3f}  {tpr:6.3f}")
