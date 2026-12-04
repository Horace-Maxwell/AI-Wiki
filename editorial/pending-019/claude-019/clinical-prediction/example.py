# A risk model developed at one synthetic hospital and validated at another.
# Everything is simulated with numpy; no real patients, hospitals or products.
import numpy as np

rng = np.random.default_rng(7)


def hospital(n, age_shift, base, b_age, b_lab):
    """Two standardised predictors and an outcome drawn from a logistic model."""
    age = rng.normal(age_shift, 1.0, n)
    lab = rng.normal(0.0, 1.0, n)
    p = 1.0 / (1.0 + np.exp(-(base + b_age * age + b_lab * lab)))
    y = (rng.random(n) < p).astype(float)
    return np.column_stack([age, lab]), y


def fit_logistic(x, y, offset=None, iters=25):
    """Newton-Raphson for logistic regression with an intercept."""
    xb = np.hstack([np.ones((len(y), 1)), x])
    off = np.zeros(len(y)) if offset is None else offset
    w = np.zeros(xb.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(xb @ w + off)))
        hess = xb.T @ (xb * (p * (1 - p))[:, None])
        w += np.linalg.solve(hess, xb.T @ (y - p))
    return w


def predict(w, x):
    return 1.0 / (1.0 + np.exp(-(w[0] + x @ w[1:])))


def logit(p):
    return np.log(p / (1 - p))


def auroc(s, y):
    pos, neg = s[y == 1], s[y == 0]
    greater = (pos[:, None] > neg[None, :]).sum()
    ties = (pos[:, None] == neg[None, :]).sum()
    return (greater + 0.5 * ties) / (len(pos) * len(neg))


def calibration(p, y):
    """Calibration intercept (slope fixed at 1) and calibration slope."""
    lp = logit(p)
    intercept = fit_logistic(np.zeros((len(y), 0)), y, offset=lp)[0]
    slope = fit_logistic(lp[:, None], y)[1]
    return intercept, slope


def net_benefit(p, y, t):
    flag = p >= t
    n = len(y)
    tp = np.sum(flag & (y == 1))
    fp = np.sum(flag & (y == 0))
    return tp / n - fp / n * t / (1 - t)


# Development hospital: younger case mix, higher baseline risk
x_dev, y_dev = hospital(4000, 0.0, -2.2, 1.0, 0.8)
x_int, y_int = hospital(4000, 0.0, -2.2, 1.0, 0.8)
# Validation hospital: older patients, lower baseline risk, weaker age effect
x_ext, y_ext = hospital(6000, 0.8, -3.4, 0.7, 0.8)

w = fit_logistic(x_dev, y_dev)
print("fitted model: logit(risk) = %.2f + %.2f*age + %.2f*lab" % tuple(w))
for name, x, y in (("development (apparent)", x_dev, y_dev),
                   ("internal holdout", x_int, y_int),
                   ("external hospital", x_ext, y_ext)):
    p = predict(w, x)
    a, b = calibration(p, y)
    print(f"{name:23s} AUROC {auroc(p, y):.3f}  mean risk {p.mean():.3f}  "
          f"observed {y.mean():.3f}  cal. intercept {a:+.2f}  slope {b:.2f}")

# Recalibrate on half of the external data, judge on the other half
half = len(y_ext) // 2
p_ext = predict(w, x_ext)
lp = logit(p_ext)
r = fit_logistic(lp[:half, None], y_ext[:half])
p_old = p_ext[half:]
p_new = 1.0 / (1.0 + np.exp(-(r[0] + r[1] * lp[half:])))
y_eval = y_ext[half:]
print("recalibration on first half: new logit = %.2f + %.2f * old logit" % tuple(r))
for name, p in (("original model", p_old), ("recalibrated", p_new)):
    a, b = calibration(p, y_eval)
    print(f"  second half, {name:14s} AUROC {auroc(p, y_eval):.3f}  mean risk {p.mean():.3f}  "
          f"observed {y_eval.mean():.3f}  cal. intercept {a:+.2f}  slope {b:.2f}")

# An alert rule at a fixed risk threshold
t_alert = 0.20
for name, p in (("original model", p_old), ("recalibrated", p_new)):
    flag = p >= t_alert
    tp = np.sum(flag & (y_eval == 1))
    print(f"  alert if risk >= {t_alert:.2f}, {name:14s}: flags {flag.mean():.3f} of patients, "
          f"sensitivity {tp / y_eval.sum():.3f}, PPV {tp / flag.sum():.3f}, "
          f"evaluate {flag.sum() / tp:.1f} per true case")

# Decision curve: net benefit against threshold probability
print("decision curve on second half (net benefit)")
print("  threshold  treat-none  treat-all  original  recalibrated")
for t in (0.02, 0.05, 0.10, 0.15, 0.20, 0.30):
    nb_all = net_benefit(np.ones_like(y_eval), y_eval, t)
    print(f"  {t:9.2f}  {0.0:10.4f}  {nb_all:9.4f}  {net_benefit(p_old, y_eval, t):8.4f}  "
          f"{net_benefit(p_new, y_eval, t):12.4f}")
