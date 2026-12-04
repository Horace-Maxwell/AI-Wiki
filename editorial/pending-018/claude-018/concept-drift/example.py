# Concept drift on a synthetic stream: P(x) never changes, P(y|x) does.
# An input test misses it, error-rate detectors (DDM, ADWIN) catch it,
# retraining windows trade speed for noise, and BBSE recovers shifted priors.
import math

import numpy as np

rng = np.random.default_rng(2014)
NOISE = 0.05  # label-flip rate in every concept
CONCEPTS = {"A": (1.0, 1.0), "B": (1.0, -1.0), "C": (-1.0, 1.0)}


def stream(kind, n=4000, t0=2000, span=1000):
    """Return x, y and the true boundary used for each example."""
    x = rng.normal(0, 1, (n, 2))  # same input distribution throughout
    flip = rng.uniform(0, 1, n) < NOISE
    t = np.arange(n)
    a, b = np.array(CONCEPTS["A"]), np.array(CONCEPTS["B"])
    if kind == "none":
        w = np.tile(a, (n, 1))
    elif kind == "sudden":
        w = np.where((t >= t0)[:, None], b, a)
    elif kind == "gradual":  # each example comes from B with rising probability
        pb = np.clip((t - t0) / span, 0, 1)
        w = np.where((rng.uniform(0, 1, n) < pb)[:, None], b, a)
    elif kind == "incremental":  # the boundary itself turns step by step
        ang = np.clip((t - t0) / span, 0, 1) * (-math.pi / 2)
        w = np.column_stack([np.cos(ang) - np.sin(ang), np.sin(ang) + np.cos(ang)])
    elif kind == "recurring":  # B for a while, then A comes back
        w = np.where(((t >= t0) & (t < t0 + 1000))[:, None], b, a)
    y = (np.sum(x * w, axis=1) > 0).astype(float)
    return x, np.where(flip, 1 - y, y)


def fit(X, y, wts=None, steps=20, lam=1e-3):
    X = np.column_stack([np.ones(len(X)), X])
    wts = np.ones(len(y)) if wts is None else wts
    beta = np.zeros(X.shape[1])
    for _ in range(steps):  # Newton steps for weighted logistic regression
        p = 1 / (1 + np.exp(-X @ beta))
        H = X.T @ ((wts * p * (1 - p))[:, None] * X) / wts.sum() + lam * np.eye(3)
        beta -= np.linalg.solve(H, X.T @ (wts * (p - y)) / wts.sum() + lam * beta)
    return beta


def predict(beta, x):
    return (beta[0] + x @ beta[1:] > 0).astype(float)


def ks_pvalue(a, b):
    grid = np.sort(np.concatenate([a, b]))
    d = np.max(np.abs(np.searchsorted(np.sort(a), grid, side="right") / len(a)
                      - np.searchsorted(np.sort(b), grid, side="right") / len(b)))
    ne = len(a) * len(b) / (len(a) + len(b))
    lam = (math.sqrt(ne) + 0.12 + 0.11 / math.sqrt(ne)) * d
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return d, min(max(p, 0.0), 1.0)


class DDM:  # Gama et al. (2004): warn at p+s >= pmin+2smin, drift at +3smin
    def __init__(self):
        self.reset()

    def reset(self):
        self.n, self.err, self.pmin, self.smin, self.warn_at = 0, 0, 1e9, 1e9, None

    def update(self, e, t):
        self.n += 1
        self.err += e
        p = self.err / self.n
        s = math.sqrt(p * (1 - p) / self.n)
        if self.n < 30:
            return "ok"
        if s > 0 and p + s < self.pmin + self.smin:
            self.pmin, self.smin = p, s
        if p + s >= self.pmin + 3 * self.smin:
            self.reset()
            return "drift"
        if p + s >= self.pmin + 2 * self.smin:
            self.warn_at = t if self.warn_at is None else self.warn_at
            return "warning"
        self.warn_at = None
        return "ok"


def adwin_run(err, delta=0.002, clock=16, min_side=16):
    """ADWIN with the Bernstein-style cut of Bifet & Gavalda (eq. 3.1); returns detection times."""
    cs = np.concatenate([[0.0], np.cumsum(err)])
    start, hits = 0, []
    for t in range(len(err)):
        if (t + 1) % clock:
            continue
        while True:
            n = t + 1 - start
            if n < 2 * min_side:
                break
            k = np.arange(start + min_side, t + 2 - min_side)
            n0, n1 = k - start, t + 1 - k
            mu0 = (cs[k] - cs[start]) / n0
            mu1 = (cs[t + 1] - cs[k]) / n1
            mu = (cs[t + 1] - cs[start]) / n
            m = 1 / (1 / n0 + 1 / n1)
            dp = delta / math.log(n)
            cut = np.sqrt(2 / m * mu * (1 - mu) * math.log(2 / dp)) + 2 / (3 * m) * math.log(2 / dp)
            bad = np.nonzero(np.abs(mu0 - mu1) >= cut)[0]
            if len(bad) == 0:
                break
            start = int(k[bad[0]])  # drop the older sub-window
            if not hits or hits[-1] != t:
                hits.append(t)
    return hits


def ddm_run(err):
    det, hits = DDM(), []
    for t, e in enumerate(err):
        if det.update(e, t) == "drift":
            hits.append(t)
    return hits


# 1. P(x) stays put while P(y|x) flips: inputs look identical, errors explode.
base = fit(*stream("none", n=2000))
x, y = stream("sudden")
err = (predict(base, x) != y).astype(float)
print("1) sudden concept drift at t=2000, P(x) unchanged")
for j in range(2):
    d, p = ks_pvalue(x[1000:2000, j], x[2000:3000, j])
    print("   KS test on x%d, before vs after: D=%.3f  p=%.2f" % (j + 1, d, p))
print("   static model error: before %.3f, after %.3f" % (err[:2000].mean(), err[2000:].mean()))

# 2. Error-rate detectors on four drift shapes plus a no-drift stream (20 runs each).
print()
print("2) detectors on the error stream of a static model (20 runs, change starts at t=2000)")
print("   %-11s %-6s %-9s %-11s %s" % ("stream", "det", "detected", "mean delay", "false alarms (t<500)"))
for kind in ["none", "sudden", "gradual", "incremental", "recurring"]:
    res = {"DDM": [], "ADWIN": []}
    for run in range(20):
        x, y = stream(kind)
        e = (predict(base, x) != y).astype(float)
        res["DDM"].append(ddm_run(e))
        res["ADWIN"].append(adwin_run(e))
    for name, runs in res.items():
        end = 4000 if kind == "none" else 2000
        fa = [h for hs in runs for h in hs if h < end]
        alarms = "%d (%d)" % (len(fa), sum(h < 500 for h in fa))
        if kind == "none":
            print("   %-11s %-6s %-9s %-11s %s in 80000 steps" % (kind, name, "-", "-", alarms))
            continue
        late = [min([h for h in hs if h >= 2000], default=None) for hs in runs]
        found = [h - 2000 for h in late if h is not None]
        print("   %-11s %-6s %2d/20     %-11s %s" % (kind, name, len(found),
              "%.0f" % np.mean(found) if found else "-", alarms))

# 3. Adaptation on one long stream: A, sudden B, A recurs, gradual move to C.
T = 6000
x = rng.normal(0, 1, (T, 2))
flip = rng.uniform(0, 1, T) < NOISE
t = np.arange(T)
mixc = rng.uniform(0, 1, T) < np.clip((t - 4500) / 500, 0, 1)
name = np.where(t < 1500, "A", np.where(t < 3000, "B", np.where(mixc, "C", "A")))
W = np.array([CONCEPTS[c] for c in name])
y = np.where(flip, 1 - (np.sum(x * W, 1) > 0), np.sum(x * W, 1) > 0).astype(float)
warm = fit(x[:300], y[:300])


def run_window(win=None, decay=None):
    beta, errs = warm, np.zeros(T)
    for i in range(300, T):
        errs[i] = predict(beta, x[i:i + 1])[0] != y[i]
        if (i + 1) % 100 == 0:
            lo = 0 if win is None else max(0, i + 1 - win)
            wts = None if decay is None else np.exp(-decay * (i - np.arange(lo, i + 1)))
            beta = fit(x[lo:i + 1], y[lo:i + 1], wts)
    return errs


def run_ddm(pool=False):
    beta, errs, det, models = warm, np.zeros(T), DDM(), [warm]
    for i in range(300, T):
        errs[i] = predict(beta, x[i:i + 1])[0] != y[i]
        kw = det.warn_at  # read before update: reset() on drift clears it
        if det.update(errs[i], i) == "drift":
            lo = kw if kw is not None and i - kw >= 30 else i - 30
            recent = slice(lo, i + 1)
            if pool:
                scores = [np.mean(predict(m, x[recent]) != y[recent]) for m in models]
                if min(scores) < 0.2:
                    beta = models[int(np.argmin(scores))]
                    continue
            beta = fit(x[recent], y[recent])
            models.append(beta)
    return errs


segs = [("A 300-1499", 300, 1500), ("B 1500-2999", 1500, 3000), ("A 3000-4499", 3000, 4500),
        ("A->C 4500-5999", 4500, 6000)]
print()
print("3) prequential error by segment (test each example, then learn)")
print("   %-27s %s   all" % ("strategy", "  ".join("%-14s" % s[0] for s in segs)))
plans = [("static (never retrain)", lambda: np.where(t >= 300, predict(warm, x) != y, 0)),
         ("all data, every 100", lambda: run_window()),
         ("window 200, every 100", lambda: run_window(200)),
         ("window 1000, every 100", lambda: run_window(1000)),
         ("decay 0.005, every 100", lambda: run_window(decay=0.005)),
         ("DDM, retrain on alarm", lambda: run_ddm()),
         ("DDM + model pool", lambda: run_ddm(pool=True))]
for label, fn in plans:
    e = np.asarray(fn(), dtype=float)
    print("   %-27s %s   %.3f" % (label, "  ".join("%-14.3f" % e[a:b].mean() for _, a, b in segs),
                                  e[300:].mean()))

# 4. Label shift: P(x|y) fixed, priors move. BBSE estimates q(y) from unlabeled data.
means = np.array([[0.0, 0.0], [2.0, 0.0], [0.0, 2.0]])
p_src, q_tgt = np.array([0.5, 0.3, 0.2]), np.array([0.2, 0.3, 0.5])


def draw(n, prior):
    yy = rng.choice(3, size=n, p=prior)
    return means[yy] + rng.normal(0, 1, (n, 2)), yy


def softmax_fit(X, yy, wts, steps=300, lr=0.5):
    X = np.column_stack([np.ones(len(X)), X])
    B = np.zeros((3, 3))
    Y = np.eye(3)[yy]
    for _ in range(steps):
        Z = X @ B
        P = np.exp(Z - Z.max(1, keepdims=True))
        P /= P.sum(1, keepdims=True)
        B -= lr * X.T @ (wts[:, None] * (P - Y)) / wts.sum()
    return B


def classify(B, X):
    return np.argmax(np.column_stack([np.ones(len(X)), X]) @ B, axis=1)


xs, ys = draw(4000, p_src)  # labelled source data for training f
xh, yh = draw(4000, p_src)  # labelled source holdout for the confusion matrix
xt, yt = draw(4000, q_tgt)  # unlabelled target sample (labels kept only to score)
f = softmax_fit(xs, ys, np.ones(len(ys)))
C = np.zeros((3, 3))
np.add.at(C, (classify(f, xh), yh), 1)
C /= len(yh)  # joint p(f(x)=i, y=j) on the source
mu_hat = np.bincount(classify(f, xt), minlength=3) / len(xt)
w_hat = np.linalg.solve(C, mu_hat)
q_hat = w_hat * np.bincount(yh, minlength=3) / len(yh)
print()
print("4) label shift: source priors %s, target priors %s" % (p_src, q_tgt))
print("   predicted-class shares on target (naive estimate): %s" % np.round(mu_hat, 3))
print("   BBSE weights w = C^-1 mu: %s" % np.round(w_hat, 3))
print("   BBSE prior estimate q:    %s  (abs error %.3f)" % (np.round(q_hat, 3), np.abs(q_hat - q_tgt).sum()))
for label, w in [("unweighted", np.ones(3)), ("BBSE-weighted", np.maximum(w_hat, 0)),
                 ("true-weight", q_tgt / p_src)]:
    g = softmax_fit(xs, ys, w[ys])
    print("   %-14s classifier accuracy on target: %.3f" % (label, np.mean(classify(g, xt) == yt)))
