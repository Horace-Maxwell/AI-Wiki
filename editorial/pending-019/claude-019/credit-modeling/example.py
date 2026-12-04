import numpy as np

rng = np.random.default_rng(2019)
N = 60000
NAMES = ["log_income", "debt_ratio", "past_delinquencies", "history_years"]

income = rng.normal(0.0, 1.0, N)
debt = rng.beta(2, 4, N)
delinq = rng.poisson(0.5, N)
history = rng.gamma(2.0, 3.0, N)
hidden = rng.normal(0.0, 1.0, N)
X = np.column_stack([income, debt, delinq, history])

logit = (-2.4 - 0.8 * income + 8.0 * np.maximum(debt - 0.35, 0) + 0.6 * delinq
         - 0.08 * history + 0.8 * hidden)
default = rng.random(N) < 1 / (1 + np.exp(-logit))

old_score = logit + rng.normal(0.0, 0.5, N)
approved = old_score < np.quantile(old_score, 0.55)
random_ok = rng.random(N) < 0.02
approved |= random_ok


def bin_edges(x, bins=5):
    edges = np.unique(np.quantile(x, np.linspace(0, 1, bins + 1)[1:-1]))
    return edges


def woe_table(x, y, edges):
    idx = np.searchsorted(edges, x, side="right")
    bad, good = y.sum(), (~y).sum()
    woe = []
    for b in range(len(edges) + 1):
        nb = y[idx == b].sum() + 0.5
        ng = (~y[idx == b]).sum() + 0.5
        woe.append(np.log((nb / bad) / (ng / good)))
    return np.array(woe)


def to_woe(X, tables):
    cols = []
    for j, (edges, woe) in enumerate(tables):
        cols.append(woe[np.searchsorted(edges, X[:, j], side="right")])
    return np.column_stack(cols)


def fit_logistic(Z, y, steps=25):
    A = np.hstack([np.ones((len(Z), 1)), Z])
    w = np.zeros(A.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-A @ w))
        H = (A * (p * (1 - p))[:, None]).T @ A + 1e-6 * np.eye(len(w))
        w -= np.linalg.solve(H, A.T @ (p - y))
    return w


def predict(w, Z):
    return 1 / (1 + np.exp(-(w[0] + Z @ w[1:])))


def auc(p, y):
    _, inv, cnt = np.unique(p, return_inverse=True, return_counts=True)
    ranks = (np.cumsum(cnt) - (cnt - 1) / 2)[inv]
    n1, n0 = y.sum(), (~y).sum()
    return (ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def ks(p, y):
    order = np.argsort(p)
    cb = np.cumsum(y[order]) / y.sum()
    cg = np.cumsum(~y[order]) / (~y).sum()
    last = np.r_[np.diff(p[order]) > 0, True]
    return np.max(np.abs(cb - cg)[last])


def build(rows):
    tables = []
    for j in range(X.shape[1]):
        edges = np.array([0.5, 1.5, 2.5]) if j == 2 else bin_edges(X[rows, j])
        tables.append((edges, woe_table(X[rows, j], default[rows], edges)))
    w = fit_logistic(to_woe(X[rows], tables), default[rows].astype(float))
    return tables, w


acc = np.flatnonzero(approved & ~random_ok)
rng.shuffle(acc)
train, hold = acc[: int(0.7 * len(acc))], acc[int(0.7 * len(acc)):]
tables, w = build(train)

print("applicants %d, approved %d (%.0f%%), outcomes seen only for approved" % (N, approved.sum(), 100 * approved.mean()))
print("\n1) scorecard: WoE bins for debt_ratio (higher WoE = riskier)")
edges, woe = tables[1]
lo = np.r_[-np.inf, edges]
hi = np.r_[edges, np.inf]
for a, b, v in zip(lo, hi, woe):
    print("  %6.3f to %6.3f  WoE %+.3f" % (a, b, v))
print("  coefficients (intercept, then per feature):", np.round(w, 3))

p_hold = predict(w, to_woe(X[hold], tables))
y_hold = default[hold]
a = auc(p_hold, y_hold)
print("\n2) validation on approved holdout (n=%d)" % len(hold))
print("  AUC %.3f  Gini %.3f  KS %.3f  Brier %.4f" % (a, 2 * a - 1, ks(p_hold, y_hold), np.mean((p_hold - y_hold) ** 2)))
print("  mean predicted PD %.3f vs observed default rate %.3f" % (p_hold.mean(), y_hold.mean()))
order = np.argsort(p_hold)
for q, part in enumerate(np.array_split(order, 5)):
    print("  quintile %d: predicted %.3f observed %.3f" % (q + 1, p_hold[part].mean(), y_hold[part].mean()))

print("\n3) the selection problem (simulation knows every outcome)")
rej = ~approved
print("  default rate: policy-approved %.3f, random-approval sample %.3f, rejected %.3f, everyone %.3f" % (
    default[acc].mean(), default[random_ok].mean(), default[rej].mean(), default.mean()))
p_all = predict(w, to_woe(X, tables))
print("  rejected applicants: model trained on approved predicts %.3f, true rate %.3f" % (p_all[rej].mean(), default[rej].mean()))
print("  AUC on approved holdout %.3f, AUC on all applicants %.3f" % (a, auc(p_all, default)))

bad_rows = np.r_[train, np.flatnonzero(rej)]
saved = default.copy()
default[rej] = True
tables_b, w_b = build(bad_rows)
default[:] = saved
print("  'label all rejects bad' model predicts %.3f for rejected" % predict(w_b, to_woe(X[rej], tables_b)).mean())

rs = np.flatnonzero(random_ok)
s = np.log(p_all[rs] / (1 - p_all[rs]))
v = fit_logistic(s[:, None], default[rs].astype(float))
s_rej = np.log(p_all[rej] / (1 - p_all[rej]))
p_fix = 1 / (1 + np.exp(-(v[0] + v[1] * s_rej)))
print("  recalibrated on the %d random approvals: predicts %.3f for rejected" % (len(rs), p_fix.mean()))
like = p_all >= np.quantile(p_all, 0.55)
p_like_b = predict(w_b, to_woe(X[like], tables_b))
s_like = np.log(p_all[like] / (1 - p_all[like]))
p_like_fix = 1 / (1 + np.exp(-(v[0] + v[1] * s_like)))
print("  riskiest 45%% by the new score: true %.3f, approved-only %.3f, all-bad %.3f, recalibrated %.3f" % (
    default[like].mean(), p_all[like].mean(), p_like_b.mean(), p_like_fix.mean()))

print("\n4) reasons for one declined applicant (risk added versus each feature's safest bin)")
i = np.flatnonzero(rej)[0]
zi = to_woe(X[i:i + 1], tables)[0]
added = [w[j + 1] * (zi[j] - tables[j][1].min()) for j in range(4)]
for j in np.argsort(added)[::-1][:2]:
    print("  %-20s value %.2f  adds %.2f to the log-odds" % (NAMES[j], X[i, j], added[j]))
print("  model PD for this applicant %.3f" % predict(w, zi[None, :])[0])
