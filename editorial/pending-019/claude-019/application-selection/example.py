import numpy as np

rng = np.random.default_rng(1903)
N_WEEK, WEEKS_HIST, WEEKS_TEST = 2000, 20, 50
C_REV, C_MISS, C_RUN, K = 40.0, 600.0, 1500.0, 100


def invoices(n):
    log_amt = rng.normal(6.0, 1.0, n)
    new_vendor = (rng.random(n) < 0.10).astype(float)
    manual = (rng.random(n) < 0.30).astype(float)
    lines = rng.poisson(5.0, n) + 1.0
    weekend = (rng.random(n) < 2 / 7).astype(float)
    logit = (-4.9 + 0.60 * (log_amt - 6.0) + 1.7 * new_vendor + 1.1 * manual
             + 0.12 * (lines - 6.0) + 0.6 * weekend + 0.8 * new_vendor * manual)
    y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(float)
    X = np.column_stack([log_amt - 6.0, new_vendor, manual, (lines - 6.0) / 2.4, weekend])
    return X, y


def fit_logistic(X, y, steps=2000, lr=0.5):
    A = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(A.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-A @ w))
        w -= lr * A.T @ (p - y) / len(y)
    return lambda Z: 1 / (1 + np.exp(-np.column_stack([np.ones(len(Z)), Z]) @ w))


def caught(score, y, k):
    if k == 0:
        return 0.0
    top = np.argpartition(-score, k - 1)[:k]
    return y[top].sum()


Xh, yh = invoices(N_WEEK * WEEKS_HIST)
audit = rng.choice(len(yh), 3000, replace=False)
model_audit = fit_logistic(Xh[audit], yh[audit])

reviewed = np.zeros(len(yh), bool)
for w in range(WEEKS_HIST):
    sl = slice(w * N_WEEK, (w + 1) * N_WEEK)
    idx = np.argpartition(-Xh[sl, 0], K - 1)[:K] + w * N_WEEK
    reviewed[idx] = True
y_found = yh * reviewed
model_loop = fit_logistic(Xh, y_found)

print("Synthetic invoice review (all numbers invented)")
print(f"invoices/week {N_WEEK}, review budget {K}, base rate {yh.mean():.3f}")
print(f"history: errors {int(yh.sum())}, found by amount rule {int(y_found.sum())} "
      f"({y_found.sum() / yh.sum():.2f} of all)")

Xt, yt = invoices(N_WEEK * WEEKS_TEST)
weeks = [slice(w * N_WEEK, (w + 1) * N_WEEK) for w in range(WEEKS_TEST)]
scores = {
    "random review": rng.random(len(yt)),
    "amount rule": Xt[:, 0],
    "model (loop labels)": model_loop(Xt),
    "model (audit labels)": model_audit(Xt),
    "oracle": yt + 0.0,
}
run_cost = {"random review": 0.0, "amount rule": 0.0, "model (loop labels)": C_RUN,
            "model (audit labels)": C_RUN, "oracle": 0.0}


def weekly_tp(score, k):
    return np.array([caught(score[s], yt[s], k) for s in weeks])


tp = {name: weekly_tp(s, K) for name, s in scores.items()}
print(f"\nerrors/week {yt.sum() / WEEKS_TEST:.1f}; costs: review {C_REV:.0f}, "
      f"miss {C_MISS:.0f}, model run {C_RUN:.0f} per week")
print(f"{'policy':22s} {'caught/wk':>9s} {'net value/wk':>13s}")
for name in scores:
    v = C_MISS * tp[name].mean() - C_REV * K - run_cost[name]
    print(f"{name:22s} {tp[name].mean():9.2f} {v:13.0f}")

d = tp["model (audit labels)"] - tp["amount rule"]
print(f"\nmodel - rule caught/wk: mean {d.mean():.2f}, sd {d.std(ddof=1):.2f}, "
      f"se over {WEEKS_TEST} wks {d.std(ddof=1) / np.sqrt(WEEKS_TEST):.2f}")
print(f"break-even miss cost for the model: {C_RUN / d.mean():.0f}")

print("\nmiss cost  value(rule)  value(model)  best")
for cm in [100.0, 300.0, 600.0, 1500.0]:
    vr = cm * tp["amount rule"].mean() - C_REV * K
    vm = cm * tp["model (audit labels)"].mean() - C_REV * K - C_RUN
    best = max([("no review", 0.0), ("rule", vr), ("model", vm)], key=lambda t: t[1])[0]
    print(f"{cm:9.0f} {vr:12.0f} {vm:13.0f}  {best}")

print("\nbudget k  rule caught  model caught  model-rule")
for k in [0, 25, 100, 400, N_WEEK]:
    r = weekly_tp(scores["amount rule"], k).mean()
    m = weekly_tp(scores["model (audit labels)"], k).mean()
    print(f"{k:8d} {r:12.2f} {m:13.2f} {m - r:11.2f}")

p_hat = scores["model (audit labels)"]
print(f"\nmean predicted risk {p_hat.mean():.4f} vs actual rate {yt.mean():.4f}")
for cm in [300.0, 600.0, 1500.0]:
    p_star = C_REV / cm
    print(f"miss cost {cm:5.0f}: review if p > {p_star:.3f}; "
          f"such invoices/week {np.mean(p_hat > p_star) * N_WEEK:.0f}")
