# Difference-in-differences in four synthetic settings (original toy data, not real data).
import numpy as np


def did_2x2(y_pre, y_post, treated):
    d = y_post - y_pre                              # each unit's change over time
    est = d[treated].mean() - d[~treated].mean()
    se = np.sqrt(d[treated].var(ddof=1) / treated.sum() + d[~treated].var(ddof=1) / (~treated).sum())
    return est, se


def twfe(Y, D):
    # two-way fixed effects slope: demean outcome and treatment by unit and by period
    def dd(M):
        return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
    y, d = dd(Y), dd(D)
    return (y * d).sum() / (d * d).sum()


# Part A: two groups, two periods; the treated group starts higher (selection on levels).
rng = np.random.default_rng(2017)
n = 400
treated = np.repeat([True, False], n)
alpha = np.where(treated, 12.0, 10.0) + rng.normal(0, 2, 2 * n)   # unit levels
y1 = alpha + rng.normal(0, 1, 2 * n)                               # period 1, nobody treated
trend = 1.5                                                        # common change from period 1 to 2
for label, extra in [("parallel trends hold", 0.0), ("treated trend +0.8 (violated)", 0.8)]:
    y2 = alpha + trend + extra * treated + 2.0 * treated + rng.normal(0, 1, 2 * n)
    print(f"A) {label}; true effect on the treated = 2.0")
    print(f"   means: treated {y1[treated].mean():.3f} -> {y2[treated].mean():.3f}, "
          f"control {y1[~treated].mean():.3f} -> {y2[~treated].mean():.3f}")
    print(f"   post-period difference = {y2[treated].mean() - y2[~treated].mean():.3f}")
    print(f"   treated before-after = {y2[treated].mean() - y1[treated].mean():.3f}")
    est, se = did_2x2(y1, y2, treated)
    Y = np.column_stack([y1, y2])
    D = np.column_stack([np.zeros(2 * n), treated.astype(float)])
    print(f"   DiD = {est:.3f} (SE {se:.3f}); TWFE regression slope = {twfe(Y, D):.3f}")

# Part B: event study with one common start date (period 0), reference period -1.
rng = np.random.default_rng(2018)
periods = np.arange(-4, 3)
treated = np.repeat([True, False], 300)
alpha = np.where(treated, 12.0, 10.0) + rng.normal(0, 2, 600)
for label, slope in [("parallel", 0.0), ("diverging by 0.3 per period", 0.3)]:
    Y = (alpha[:, None] + 0.5 * periods[None, :] + slope * periods[None, :] * treated[:, None]
         + 2.0 * (periods[None, :] >= 0) * treated[:, None] + rng.normal(0, 1, (600, periods.size)))
    ref = Y[:, periods == -1][:, 0]
    coefs = [did_2x2(ref, Y[:, k], treated)[0] for k in range(periods.size)]
    print(f"B) event study, {label} (true effect 2.0 from period 0)")
    print("   " + "  ".join(f"{p:+d}:{c:+.2f}" for p, c in zip(periods, coefs)))

# Part C: how often does a pre-trend test catch a linear violation? True effect is zero.
rng = np.random.default_rng(2019)
reps, m, delta = 4000, 50, 0.55
treated = np.repeat([True, False], m)
pre_sig = np.zeros(reps, dtype=bool)
post_sig = np.zeros(reps, dtype=bool)
post_est = np.zeros(reps)
for r in range(reps):
    a = rng.normal(0, 2, 2 * m)
    t = np.array([-2.0, -1.0, 0.0])
    Y = a[:, None] + 0.5 * t + delta * t * treated[:, None] + rng.normal(0, 1, (2 * m, 3))
    b_pre, s_pre = did_2x2(Y[:, 1], Y[:, 0], treated)
    b_post, s_post = did_2x2(Y[:, 1], Y[:, 2], treated)
    pre_sig[r] = abs(b_pre / s_pre) > 1.96
    post_sig[r] = abs(b_post / s_post) > 1.96
    post_est[r] = b_post
print(f"C) linear pre-trend of {delta} per period, no true effect, {m} units per group, {reps} repeats")
print(f"   pre-trend test rejects: {pre_sig.mean():.4f}")
print(f"   'effect' significant: {post_sig.mean():.4f}; among runs that pass the pre-test: {post_sig[~pre_sig].mean():.4f}")
print(f"   mean 'effect' estimate: all runs {post_est.mean():.3f}; runs passing the pre-test {post_est[~pre_sig].mean():.3f}")

# Part D: staggered adoption, effects that grow with time since treatment (no sampling noise).
T = 10
t = np.arange(1, T + 1)
groups = {"early (g=2)": (2, 50), "late (g=7)": (7, 50), "never": (99, 10)}
rng = np.random.default_rng(2020)
rows_y, rows_d, rows_tau, rows_g = [], [], [], []
for name, (g, size) in groups.items():
    lvl = rng.normal(0, 3, size)                     # unit levels differ arbitrarily
    tau = np.where(t >= g, 1.0 + (t - g), 0.0)       # effect 1, 2, 3, ... after adoption
    rows_y.append(lvl[:, None] + 0.3 * t + tau)
    rows_d.append(np.tile((t >= g).astype(float), (size, 1)))
    rows_tau.append(np.tile(tau, (size, 1)))
    rows_g.append(np.full(size, g))
Y, D, TAU, G = (np.vstack(rows_y), np.vstack(rows_d), np.vstack(rows_tau), np.concatenate(rows_g))
print("D) staggered adoption, 10 periods: 50 units adopt at t=2, 50 at t=7, 10 never")
print(f"   true average effect over treated unit-periods = {TAU[D == 1].mean():.3f}")
print(f"   smallest true effect among treated cells = {TAU[D == 1].min():.1f}")
print(f"   static TWFE coefficient = {twfe(Y, D):.3f}")


def mean_y(gval, tt):
    return Y[G == gval, tt - 1].mean()


# Goodman-Bacon style decomposition into 2x2 comparisons (k early, l late, U never)
k, l, U = 2, 7, 99
nk, nl, nU = [(G == x).mean() for x in (k, l, U)]
Dk, Dl = (t >= k).mean(), (t >= l).mean()


def window(a, b):
    return np.arange(a, b)


pre_k, post_k = window(1, k), window(k, T + 1)
pre_l, post_l = window(1, l), window(l, T + 1)
mid = window(k, l)
b_kU = (np.mean([mean_y(k, s) for s in post_k]) - np.mean([mean_y(k, s) for s in pre_k])) - \
       (np.mean([mean_y(U, s) for s in post_k]) - np.mean([mean_y(U, s) for s in pre_k]))
b_lU = (np.mean([mean_y(l, s) for s in post_l]) - np.mean([mean_y(l, s) for s in pre_l])) - \
       (np.mean([mean_y(U, s) for s in post_l]) - np.mean([mean_y(U, s) for s in pre_l]))
b_kl_k = (np.mean([mean_y(k, s) for s in mid]) - np.mean([mean_y(k, s) for s in pre_k])) - \
         (np.mean([mean_y(l, s) for s in mid]) - np.mean([mean_y(l, s) for s in pre_k]))
b_kl_l = (np.mean([mean_y(l, s) for s in post_l]) - np.mean([mean_y(l, s) for s in mid])) - \
         (np.mean([mean_y(k, s) for s in post_l]) - np.mean([mean_y(k, s) for s in mid]))
Dt = D - D.mean(1, keepdims=True) - D.mean(0, keepdims=True) + D.mean()
V = (Dt ** 2).mean()
s_kU = nk * nU * Dk * (1 - Dk) / V
s_lU = nl * nU * Dl * (1 - Dl) / V
s_kl = nk * nl * (Dk - Dl) * (1 - (Dk - Dl)) / V
mu = (1 - Dk) / (1 - (Dk - Dl))
parts = [("early vs never", s_kU, b_kU), ("late vs never", s_lU, b_lU),
         ("early vs late (late not yet treated)", s_kl * mu, b_kl_k),
         ("late vs early (early already treated)", s_kl * (1 - mu), b_kl_l)]
for name, w, b in parts:
    print(f"   2x2 {name}: estimate {b:+.3f}, weight {w:.3f}")
print(f"   weights sum to {sum(w for _, w, _ in parts):.3f}; weighted sum = {sum(w * b for _, w, b in parts):.3f}")

# Clean comparisons: ATT(g, t) against units not yet treated at t (never-treated included)
cells, truth = [], []
for g in (k, l):
    for tt in range(g, T + 1):
        comp = (G > tt)
        att = (mean_y(g, tt) - mean_y(g, g - 1)) - (Y[comp, tt - 1].mean() - Y[comp, g - 2].mean())
        cells.append((att, (G == g).sum()))
        truth.append((TAU[G == g, tt - 1].mean(), (G == g).sum()))
est = sum(a * w for a, w in cells) / sum(w for _, w in cells)
tru = sum(a * w for a, w in truth) / sum(w for _, w in truth)
print(f"   group-time ATTs vs not-yet-treated, size-weighted average = {est:.3f} (truth {tru:.3f})")
