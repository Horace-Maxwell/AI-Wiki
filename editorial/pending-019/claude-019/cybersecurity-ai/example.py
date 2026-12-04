import math
import numpy as np

# Part 1: the base-rate problem for a detector with fixed TPR and FPR.
EVENTS_PER_DAY = 10_000_000
PREVALENCE = 1e-5          # one attack event in 100,000
TPR = 0.99

def daily_counts(tpr, fpr, prevalence, events):
    attacks = events * prevalence
    benign = events - attacks
    tp = tpr * attacks
    fp = fpr * benign
    return attacks, tp, fp, tp / (tp + fp)

print("Part 1: base rates (10,000,000 events per day, 1 attack in 100,000)")
print("  FPR        true alerts  false alerts   precision")
for fpr in [1e-2, 1e-3, 1e-4, 1e-5, 1e-6]:
    attacks, tp, fp, prec = daily_counts(TPR, fpr, PREVALENCE, EVENTS_PER_DAY)
    print(f"  {fpr:<9.0e}  {tp:11.0f}  {fp:12.0f}   {prec:9.4f}")
print(f"  attacks per day: {EVENTS_PER_DAY * PREVALENCE:.0f}")
_, tp, fp, prec = daily_counts(0.99, 0.01, 1 / 101, 10100)
print(f"  same detector at a 1:100 class ratio: {tp:.0f} true vs {fp:.0f} false alerts, precision {prec:.3f}")

# Part 2: alert triage with a fixed analyst budget.
def phi_upper(x):
    return 0.5 * math.erfc(x / math.sqrt(2))

SEPARATION = 4.0           # attack scores ~ N(4, 1), benign scores ~ N(0, 1)
auc = 1 - phi_upper(SEPARATION / math.sqrt(2))
attacks = EVENTS_PER_DAY * PREVALENCE
benign = EVENTS_PER_DAY - attacks
print()
print(f"Part 2: alert queue with a fixed daily review budget (ROC AUC = {auc:.4f})")
print("  budget   threshold   attacks found   share of attacks   precision of queue")
for budget in [100, 500, 2000, 10000]:
    lo, hi = 0.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        alerts = benign * phi_upper(mid) + attacks * phi_upper(mid - SEPARATION)
        if alerts > budget:
            lo = mid
        else:
            hi = mid
    t = (lo + hi) / 2
    found = attacks * phi_upper(t - SEPARATION)
    print(f"  {budget:6d}   {t:9.3f}   {found:13.1f}   {found / attacks:16.3f}   {found / budget:18.4f}")

# Part 3: random split vs temporal split for a synthetic malware classifier.
rng = np.random.default_rng(2022)
D = 20
MONTHS = 24
PER_MONTH = 1000
MAL_SHARE = 0.10

benign_center = np.zeros(D)
benign_drift = rng.normal(0, 0.04, D)
family_centers = []
family_start = []
for f in range(16):
    family_centers.append(rng.normal(0, 1, D) * 1.2 + 0.45)
    family_start.append(f * 1.5)
family_centers = np.array(family_centers)
family_start = np.array(family_start)

X_list, y_list, m_list = [], [], []
for m in range(MONTHS):
    n_mal = int(PER_MONTH * MAL_SHARE)
    n_ben = PER_MONTH - n_mal
    ben = rng.normal(0, 1, (n_ben, D)) + benign_center + benign_drift * m
    active = np.where((family_start <= m) & (family_start > m - 6))[0]
    fam = rng.choice(active, n_mal)
    mal = rng.normal(0, 1, (n_mal, D)) + family_centers[fam]
    X_list += [ben, mal]
    y_list += [np.zeros(n_ben), np.ones(n_mal)]
    m_list += [np.full(n_ben, m), np.full(n_mal, m)]
X = np.vstack(X_list)
y = np.concatenate(y_list)
month = np.concatenate(m_list)

def fit_logistic(Xtr, ytr, steps=400, lr=0.5, l2=1e-3):
    mu, sd = Xtr.mean(0), Xtr.std(0)
    Z = (Xtr - mu) / sd
    w = np.zeros(Z.shape[1])
    b = 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(Z @ w + b)))
        g = p - ytr
        w -= lr * (Z.T @ g / len(ytr) + l2 * w)
        b -= lr * g.mean()
    return lambda Xn: ((Xn - mu) / sd) @ w + b

def evaluate(score_fn, Xcal, ycal, Xte, yte, target_fpr=0.01):
    s_cal = score_fn(Xcal)
    thr = np.quantile(s_cal[ycal == 0], 1 - target_fpr)
    s = score_fn(Xte)
    flag = s > thr
    tpr = flag[yte == 1].mean()
    fpr = flag[yte == 0].mean()
    prec = flag[yte == 1].sum() / max(flag.sum(), 1)
    return tpr, fpr, prec

print()
print("Part 3: synthetic malware detector, threshold set for 1% FPR on held-out training-period data")
idx = rng.permutation(len(y))
cut = int(0.7 * len(y))
tr, te = idx[:cut], idx[cut:]
cal_mask = rng.random(len(tr)) < 0.2
model = fit_logistic(X[tr[~cal_mask]], y[tr[~cal_mask]])
tpr, fpr, prec = evaluate(model, X[tr[cal_mask]], y[tr[cal_mask]], X[te], y[te])
print(f"  random split (months mixed):        detection rate {tpr:.3f}  FPR {fpr:.3f}  precision {prec:.3f}")

train_t = month < 12
cal_t = train_t & (month >= 10)
fit_t = train_t & (month < 10)
model_t = fit_logistic(X[fit_t], y[fit_t])
test_t = month >= 12
tpr, fpr, prec = evaluate(model_t, X[cal_t], y[cal_t], X[test_t], y[test_t])
print(f"  temporal split (train 0-11, test 12-23): detection rate {tpr:.3f}  FPR {fpr:.3f}  precision {prec:.3f}")
for q0 in range(12, 24, 3):
    qmask = (month >= q0) & (month < q0 + 3)
    tpr, fpr, prec = evaluate(model_t, X[cal_t], y[cal_t], X[qmask], y[qmask])
    print(f"    test months {q0:2d}-{q0 + 2:2d}: detection rate {tpr:.3f}  FPR {fpr:.3f}")
