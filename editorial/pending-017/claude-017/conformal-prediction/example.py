import numpy as np

rng = np.random.default_rng(2107)


def noise_sd(x):
    return 0.1 + 0.3 * x


def sample(n, shifted=False):
    u = rng.random(n)
    x = 4 * np.sqrt(u) if shifted else 4 * u
    y = 2 * np.sin(x) + noise_sd(x) * rng.standard_normal(n)
    return x, y


def features(x):
    return np.vander(x / 4, 6, increasing=True)


def fit_mean(x, y):
    w, *_ = np.linalg.lstsq(features(x), y, rcond=None)
    return lambda t: features(t) @ w


def fit_quantile(x, y, tau, iters=200):
    a = features(x)
    w, *_ = np.linalg.lstsq(a, y, rcond=None)
    for _ in range(iters):
        r = y - a @ w
        wt = np.where(r > 0, tau, 1 - tau) / np.maximum(np.abs(r), 1e-4)
        w = np.linalg.solve(a.T @ (a * wt[:, None]), a.T @ (wt * y))
    return lambda t: features(t) @ w


def conformal_quantile(scores, alpha):
    n = scores.shape[-1]
    k = int(np.ceil((n + 1) * (1 - alpha)))
    if k > n:
        return np.full(scores.shape[:-1], np.inf)
    return np.sort(scores, axis=-1)[..., k - 1]


x_tr, y_tr = sample(1000)
mu = fit_mean(x_tr, y_tr)
q_lo = fit_quantile(x_tr, y_tr, 0.05)
q_hi = fit_quantile(x_tr, y_tr, 0.95)

print("Part 1: split conformal regression, score |y - mu(x)|")
n, reps, m = 200, 2000, 500
for alpha in (0.2, 0.1, 0.05):
    xc, yc = sample(reps * n)
    s = np.abs(yc - mu(xc)).reshape(reps, n)
    qhat = conformal_quantile(s, alpha)
    xt, yt = sample(reps * m)
    st = np.abs(yt - mu(xt)).reshape(reps, m)
    cov = (st <= qhat[:, None]).mean(axis=1)
    k = int(np.ceil((n + 1) * (1 - alpha)))
    print(f"alpha = {alpha:.2f}: mean coverage {cov.mean():.4f}, exact k/(n+1) = {k / (n + 1):.4f}, "
          f"upper bound 1-alpha+1/(n+1) = {1 - alpha + 1 / (n + 1):.4f}")
    if alpha == 0.1:
        l = int(np.floor((n + 1) * alpha))
        a_, b_ = n + 1 - l, l
        beta_sd = np.sqrt(a_ * b_ / ((a_ + b_) ** 2 * (a_ + b_ + 1)))
        sd_test = np.sqrt(np.mean(cov * (1 - cov)) / m)
        print(f"  spread over calibration sets: sd {cov.std():.4f}; Beta({a_},{b_}) sd {beta_sd:.4f}, "
              f"plus test-set noise -> {np.sqrt(beta_sd ** 2 + sd_test ** 2):.4f}")
        print(f"  share of calibration sets with coverage below 0.88: {(cov < 0.88).mean():.3f}")

print()
print("Part 2: the (n+1) correction with n = 10, alpha = 0.1")
reps2 = 20000
xc, yc = sample(reps2 * 10)
s = np.abs(yc - mu(xc)).reshape(reps2, 10)
xt, yt = sample(reps2)
st = np.abs(yt - mu(xt))
srt = np.sort(s, axis=1)
corrected = (st <= srt[:, 9]).mean()
naive = (st <= srt[:, 8]).mean()
print(f"corrected rank k = 10: coverage {corrected:.4f} (theory 10/11 = {10 / 11:.4f})")
print(f"naive rank k = 9:      coverage {naive:.4f} (theory 9/11 = {9 / 11:.4f})")
print(f"n = 5, alpha = 0.1: k = {int(np.ceil(6 * 0.9))} > 5, so the interval is the whole real line")

print()
print("Part 3: constant width versus CQR, alpha = 0.1, n = 1000 calibration points")
xc, yc = sample(1000)
q_abs = conformal_quantile(np.abs(yc - mu(xc)), 0.1)
q_cqr = conformal_quantile(np.maximum(q_lo(xc) - yc, yc - q_hi(xc)), 0.1)
xt, yt = sample(200000)
xs, ys = sample(200000, shifted=True)


def report(name, x, y):
    lo_c, hi_c = mu(x) - q_abs, mu(x) + q_abs
    lo_q, hi_q = q_lo(x) - q_cqr, q_hi(x) + q_cqr
    cov_c = (y >= lo_c) & (y <= hi_c)
    cov_q = (y >= lo_q) & (y <= hi_q)
    print(f"{name}: constant width {cov_c.mean():.3f} (width {2 * q_abs:.2f}), "
          f"CQR {cov_q.mean():.3f} (mean width {np.mean(hi_q - lo_q):.2f})")
    return cov_c, cov_q, hi_q - lo_q


cov_c, cov_q, wid_q = report("test, same distribution", xt, yt)
print(f"  CQR adjustment qhat = {q_cqr:+.3f}")
for a, b in ((0, 1), (1, 2), (2, 3), (3, 4)):
    sel = (xt >= a) & (xt < b)
    print(f"  x in [{a},{b}): constant width {cov_c[sel].mean():.3f}, CQR {cov_q[sel].mean():.3f} "
          f"(width {wid_q[sel].mean():.2f})")
plug_in = ((yt >= q_lo(xt)) & (yt <= q_hi(xt))).mean()
print(f"  plug-in quantile band without conformal step: {plug_in:.3f}")

print()
print("Part 4: covariate shift, test density x/8 on [0,4] instead of uniform")
report("shifted test", xs, ys)
s_cal = np.abs(yc - mu(xc))
order = np.argsort(s_cal)
cum_w = np.cumsum(xc[order] / 2)
idx = np.searchsorted(cum_w, 0.9 * (cum_w[-1] + xs / 2))
q_w = np.append(s_cal[order], np.inf)[idx]
cov_w = (np.abs(ys - mu(xs)) <= q_w).mean()
print(f"weighted conformal, weights w(x) = x/2: coverage {cov_w:.3f} (mean width {np.mean(2 * q_w):.2f})")

print()
print("Part 5: classification, 4 classes, alpha = 0.1, 30% hard inputs")
K = 4


def class_data(n):
    hard = rng.random(n) < 0.3
    logits = rng.standard_normal((n, K)) * np.where(hard, 0.7, 4.0)[:, None]
    p = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    y = (rng.random(n)[:, None] > p.cumsum(1)).sum(1)
    return p, y, hard, rng.random(n)


def aps_scores(p, u):
    order = np.argsort(-p, axis=1)
    p_sorted = np.take_along_axis(p, order, 1)
    before = p_sorted.cumsum(1) - p_sorted
    s_sorted = before + u[:, None] * p_sorted
    return np.take_along_axis(s_sorted, np.argsort(order, axis=1), 1)


pc, yc_cls, _, uc = class_data(2000)
rows = np.arange(2000)
q_lac = conformal_quantile(1 - pc[rows, yc_cls], 0.1)
q_aps = conformal_quantile(aps_scores(pc, uc)[rows, yc_cls], 0.1)
pt, yt_cls, hard, ut = class_data(100000)
for name, sets in (("LAC, score 1 - p_y", pt >= 1 - q_lac), ("APS, randomized", aps_scores(pt, ut) <= q_aps)):
    covered = sets[np.arange(len(yt_cls)), yt_cls]
    size = sets.sum(1)
    print(f"{name}: coverage {covered.mean():.3f}, mean size {size.mean():.2f}; "
          f"easy {covered[~hard].mean():.3f} (size {size[~hard].mean():.2f}), "
          f"hard {covered[hard].mean():.3f} (size {size[hard].mean():.2f})")
