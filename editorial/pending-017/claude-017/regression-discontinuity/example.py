# Regression discontinuity on synthetic test scores (original toy data, not real data).
import numpy as np


def m0(x):
    return 1 + 2 * x - 3 * x ** 2               # untreated mean outcome, curved in x


def tau(x):
    return 1.5 + 2 * x - 4 * x ** 2             # effect varies with x; 1.5 at the cutoff


def draw(rng, n):
    x = rng.uniform(-1, 1, n)                   # running variable (centred score), cutoff 0
    a = rng.normal(0, 1, n)                     # ability, never observed directly
    w = a + rng.normal(0, 1, n)                 # baseline covariate measured before the test
    y0 = m0(x) + 0.5 * a + rng.normal(0, 0.5, n)
    return x, a, w, y0


def local_linear(x, y, c, h):
    # Rectangular kernel: separate lines within h on each side, jump at c.
    left = (x >= c - h) & (x < c)
    right = (x >= c) & (x <= c + h)
    fits = []
    for mask in (left, right):
        X = np.column_stack([np.ones(mask.sum()), x[mask] - c])
        b = np.linalg.lstsq(X, y[mask], rcond=None)[0]
        r = y[mask] - X @ b
        xtx = np.linalg.inv(X.T @ X)
        v = xtx @ (X.T * r ** 2) @ X @ xtx    # robust (sandwich) variance
        fits.append((b[0], v[0, 0], mask.sum()))
    (al, vl, nl), (ar, vr, nr) = fits
    return ar - al, np.sqrt(vl + vr), nl + nr


rng = np.random.default_rng(2008)
n = 4000
x, a, w, y0 = draw(rng, n)
d = (x >= 0).astype(int)                        # sharp design: treated iff score >= 0
y = y0 + tau(x) * d
print("A) Sharp RD, n = 4000, true effect at the cutoff = 1.5")
print(f"   naive treated-minus-untreated = {y[d == 1].mean() - y[d == 0].mean():.4f}; "
      f"average effect among the treated = {tau(x[d == 1]).mean():.4f}")
for h in (0.05, 0.1, 0.2, 0.4, 1.0):
    est, se, used = local_linear(x, y, 0.0, h)
    print(f"   h = {h:<4}: estimate = {est:.4f}, robust SE = {se:.4f}, units used = {used}")

print("\nB) 1000 repeated samples: bias, spread and RMSE by bandwidth")
hs = (0.05, 0.1, 0.2, 0.4, 1.0)
sims = {h: [] for h in hs}
for _ in range(1000):
    xs, _, _, y0s = draw(rng, n)
    ys = y0s + tau(xs) * (xs >= 0)
    for h in hs:
        sims[h].append(local_linear(xs, ys, 0.0, h)[0])
for h in hs:
    e = np.array(sims[h])
    print(f"   h = {h:<4}: bias = {e.mean() - 1.5:+.4f}, sd = {e.std():.4f}, "
          f"RMSE = {np.sqrt(np.mean((e - 1.5) ** 2)):.4f}")

print("\nC) Checks on the sample of part A, h = 0.2")
for c in (-0.5, 0.5):
    side = x < 0 if c < 0 else x >= 0           # use only one side, away from the real cutoff
    est, se, _ = local_linear(x[side], y[side], c, 0.2)
    print(f"   placebo cutoff at {c:+.1f}: jump = {est:+.4f} (SE {se:.4f})")
est, se, _ = local_linear(x, w, 0.0, 0.2)
print(f"   jump in baseline covariate w = {est:+.4f} (SE {se:.4f})")
below = np.sum((x >= -0.1) & (x < 0))
above = np.sum((x >= 0) & (x < 0.1))
print(f"   units in [-0.1, 0): {below}; in [0, 0.1): {above}")

print("\nD) Manipulation: units in [-0.1, 0) with ability > 0 push their score up by 0.1")
xm = x.copy()
move = (x >= -0.1) & (x < 0) & (a > 0)
xm[move] += 0.1
dm = (xm >= 0).astype(int)
ym = y0 + tau(x) * dm                            # outcomes follow true x; only the score moved
below = np.sum((xm >= -0.1) & (xm < 0))
above = np.sum((xm >= 0) & (xm < 0.1))
print(f"   units moved = {move.sum()}; in [-0.1, 0): {below}; in [0, 0.1): {above}")
for h in (0.1, 0.2, 0.4):
    est, se, _ = local_linear(xm, ym, 0.0, h)
    jw = local_linear(xm, w, 0.0, h)[0]
    print(f"   h = {h:<4}: estimate = {est:.4f} (SE {se:.4f}), jump in w = {jw:+.4f}")

print("\nE) Fuzzy RD, n = 100000: crossing the cutoff raises take-up from 20% to 70%")
rng = np.random.default_rng(2009)
xf, af, wf, y0f = draw(rng, 100_000)
u = rng.random(100_000)
df = np.where(xf >= 0, u < 0.7, u < 0.2).astype(int)
yf = y0f + tau(xf) * df
jy, _, _ = local_linear(xf, yf, 0.0, 0.2)
jd, _, _ = local_linear(xf, df.astype(float), 0.0, 0.2)
ratio = jy / jd
se_f = local_linear(xf, yf - ratio * df, 0.0, 0.2)[1] / jd   # delta method on the adjusted outcome
print(f"   jump in outcome = {jy:.4f}; jump in take-up = {jd:.4f}; ratio = {ratio:.4f} (SE {se_f:.4f})")
