# A toy sub-grid parameterization on the two-scale Lorenz-96 model (synthetic).
# 36 slow variables X_k, each coupled to 10 fast variables Y_jk (Lorenz two-scale form).
# The forcing F stands in for the climate: a larger F gives a more energetic regime.
import numpy as np

rng = np.random.default_rng(2018)
K, J, H, B, C = 36, 10, 1.0, 10.0, 10.0


def slow_part(x, f):
    return (np.roll(x, -1, -1) - np.roll(x, 2, -1)) * np.roll(x, 1, -1) - x + f


def coupling(y):
    return -(H * C / B) * y.sum(-1)  # effect of the fast scale on each X_k


def fast_part(x, y):
    flat = y.reshape(y.shape[0], -1)
    adv = -C * B * np.roll(flat, -1, -1) * (np.roll(flat, -2, -1) - np.roll(flat, 1, -1))
    return (adv - C * flat).reshape(y.shape) + (H * C / B) * x[..., None]


def two_scale_run(f, runs=8, t_end=10.0, dt=0.005, spin=2.0):
    x = 0.5 * f + rng.normal(0, 1, (runs, K))
    y = 0.1 * rng.normal(0, 1, (runs, K, J))
    xs, us = [], []
    for i in range(int((spin + t_end) / dt)):
        def d(x, y):
            return slow_part(x, f) + coupling(y), fast_part(x, y)
        a1, b1 = d(x, y)
        a2, b2 = d(x + dt / 2 * a1, y + dt / 2 * b1)
        a3, b3 = d(x + dt / 2 * a2, y + dt / 2 * b2)
        a4, b4 = d(x + dt * a3, y + dt * b3)
        x, y = x + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4), y + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        if i * dt >= spin and i % 10 == 0:
            xs.append(x.copy())
            us.append(coupling(y))
    return np.stack(xs), np.stack(us)


REGIMES = (10.0, 14.0, 18.0)
truth = {f: two_scale_run(f) for f in REGIMES}
print("truth (two-scale model):   F   mean X   std X   min X   max X")
for f in REGIMES:
    x = truth[f][0]
    print(f"{'':27}{f:4.0f}{x.mean():9.2f}{x.std():8.2f}{x.min():8.1f}{x.max():8.1f}")


def fit(train_regimes, degree):
    x = np.concatenate([truth[f][0].ravel() for f in train_regimes])
    u = np.concatenate([truth[f][1].ravel() for f in train_regimes])
    return np.polyfit(x, u, degree)  # coupling term as a polynomial in the local X_k


def run_with_parameterization(coef, f, t_end=10.0, dt=0.01):
    x = truth[f][0][0].copy()  # start from 8 true states of that regime

    def d(x):
        return slow_part(x, f) + (np.polyval(coef, x) if coef is not None else 0.0)
    kept = []
    with np.errstate(over="ignore", invalid="ignore"):
        for i in range(int(t_end / dt)):
            k1 = d(x)
            k2 = d(x + dt / 2 * k1)
            k3 = d(x + dt / 2 * k2)
            k4 = d(x + dt * k3)
            x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            if not np.all(np.abs(x) < 1e3):
                return f"blew up at t={(i + 1) * dt:.2f}"
            if i % 10 == 0:
                kept.append(x)
    kept = np.stack(kept)
    return f"mean {kept.mean():5.2f}, std {kept.std():5.2f}"


schemes = {
    "cubic, trained F=10": fit((10.0,), 3),
    "degree 7, trained F=10": fit((10.0,), 7),
    "cubic, trained F=10+18": fit((10.0, 18.0), 3),
}
lo, hi = truth[10.0][0].min(), truth[10.0][0].max()
print("\noffline RMSE of the coupling term (std of the true term in brackets):")
for f in REGIMES:
    x, u = truth[f]
    errs = "  ".join(f"{name}: {np.sqrt(((np.polyval(c, x) - u) ** 2).mean()):.3f}" for name, c in schemes.items())
    outside = np.mean((x < lo) | (x > hi))
    print(f"  F={f:2.0f} [{u.std():.2f}]  {errs}  | X outside F=10 range: {outside:.3f}")

print("\nonline: the slow model alone, with each scheme in place of the fast scale")
for f in REGIMES:
    x = truth[f][0]
    print(f"  F={f:2.0f}  truth: mean {x.mean():5.2f}, std {x.std():5.2f}")
    for name, c in [("no sub-grid term", None)] + list(schemes.items()):
        print(f"        {name:24} {run_with_parameterization(c, f)}")
