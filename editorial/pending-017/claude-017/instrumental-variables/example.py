# Instrumental variables in a synthetic encouragement design (original toy data, not real data).
import numpy as np


def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def wald(z, d, y):
    first = d[z == 1].mean() - d[z == 0].mean()
    itt = y[z == 1].mean() - y[z == 0].mean()
    return itt / first, itt, first


def simulate(rng, n, p_always, p_never, direct=0.0, p_defier=0.0):
    u = rng.normal(0, 1, n)                      # unmeasured confounder
    q = rng.random(n)                            # rank of u decides the compliance type
    rank = np.argsort(np.argsort(u)) / n
    always = rank >= 1 - p_always                # high u: takes treatment anyway
    never = rank < p_never                       # low u: never takes it
    defier = (~always) & (~never) & (q < p_defier)
    complier = (~always) & (~never) & (~defier)
    z = (rng.random(n) < 0.5).astype(int)        # randomized encouragement
    d = np.where(always, 1, np.where(never, 0, np.where(complier, z, 1 - z)))
    tau = np.where(complier, 2.0, np.where(always, 6.0, np.where(never, 1.0, 6.0)))
    y0 = 10 + 3 * u + rng.normal(0, 1, n)
    y = y0 + tau * d + direct * z
    return z, d, y, tau, complier


# Part A: one large study, 20% always-takers, 30% never-takers, 50% compliers.
rng = np.random.default_rng(1601)
n = 100_000
z, d, y, tau, comp = simulate(rng, n, 0.2, 0.3)
ones = np.ones(n)
print("A) Encouragement design, n = 100000")
print(f"   true ATE = {tau.mean():.4f}; true complier effect (LATE) = {tau[comp].mean():.4f}")
print(f"   naive treated-minus-untreated (OLS of Y on D) = {ols(np.column_stack([ones, d]), y)[1]:.4f}")
est, itt, first = wald(z, d, y)
print(f"   intention-to-treat = {itt:.4f}; first stage = {first:.4f}; Wald = {est:.4f}")
dhat = np.column_stack([ones, z]) @ ols(np.column_stack([ones, z]), d)
X2 = np.column_stack([ones, dhat])
b2 = ols(X2, y)
print(f"   two-stage least squares = {b2[1]:.4f} (difference from Wald {abs(b2[1] - est):.1e})")
adj = y - est * d                                 # Ding's adjusted outcome
v = adj[z == 1].var(ddof=1) / (z == 1).sum() + adj[z == 0].var(ddof=1) / (z == 0).sum()
se = np.sqrt(v) / abs(first)
print(f"   delta-method SE = {se:.4f}; 95% interval = [{est - 1.96 * se:.4f}, {est + 1.96 * se:.4f}]")
r_wrong = y - X2 @ b2                             # second-stage residuals use fitted D
r_right = y - np.column_stack([ones, d]) @ b2     # correct residuals use actual D
xtx = np.linalg.inv(X2.T @ X2)
se_wrong = np.sqrt((xtx @ (X2.T * r_wrong ** 2) @ X2 @ xtx)[1, 1])
se_right = np.sqrt((xtx @ (X2.T * r_right ** 2) @ X2 @ xtx)[1, 1])
print(f"   robust SE from naive second stage = {se_wrong:.4f}; with actual-D residuals = {se_right:.4f}")

# Part B: strong versus weak instruments, 2000 repeated studies of n = 2000 each.
print("\nB) Repeated studies, n = 2000, complier effect 2")
for label, pa, pn in (("strong (50% compliers)", 0.2, 0.3), ("weak (4% compliers)", 0.38, 0.58),
                      ("irrelevant (0% compliers)", 0.4, 0.6)):
    ests, fs, naive = [], [], []
    for _ in range(2000):
        z, d, y, tau, comp = simulate(rng, 2000, pa, pn)
        with np.errstate(divide="ignore", invalid="ignore"):
            e, _, f1 = wald(z, d, y)
        p1, p0 = d[z == 1].mean(), d[z == 0].mean()
        se1 = np.sqrt(p1 * (1 - p1) / (z == 1).sum() + p0 * (1 - p0) / (z == 0).sum())
        ests.append(e)
        naive.append(y[d == 1].mean() - y[d == 0].mean())
        fs.append((f1 / se1) ** 2)
    ests, fs = np.array(ests), np.array(fs)
    ok = np.isfinite(ests)                        # a first stage of exactly 0 leaves Wald undefined
    q25, q50, q75 = np.percentile(ests[ok], [25, 50, 75])
    print(f"   {label}: median F = {np.median(fs):.1f}, median estimate = {q50:.3f}, "
          f"IQR = [{q25:.3f}, {q75:.3f}], share off by more than 5 = {np.mean(np.abs(ests[ok] - 2) > 5):.3f}, "
          f"undefined = {np.sum(~ok)}")
    print(f"      median naive treated-minus-untreated in the same studies = {np.median(naive):.3f}")

# Part C: the instrument also moves the outcome directly by 0.2 (exclusion restriction fails).
print("\nC) Direct effect of Z on Y = 0.2, n = 400000, same samples with and without it")
for label, pa, pn in (("strong", 0.2, 0.3), ("weak", 0.38, 0.52)):
    z, d, y, tau, comp = simulate(rng, 400_000, pa, pn, direct=0.2)
    e, itt, f1 = wald(z, d, y)
    e0 = wald(z, d, y - 0.2 * z)[0]
    print(f"   {label}: first stage = {f1:.4f}, Wald valid = {e0:.4f}, Wald with direct effect = {e:.4f}, "
          f"shift = {e - e0:.4f} = 0.2 / first stage")

# Part D: 20% of the middle group (about 10% of all units) are defiers with effect 6 (monotonicity fails).
print("\nD) Defiers present, n = 400000")
z, d, y, tau, comp = simulate(rng, 400_000, 0.2, 0.3, p_defier=0.2)
e, itt, f1 = wald(z, d, y)
print(f"   first stage = {f1:.4f}, Wald = {e:.4f}, complier effect = {tau[comp].mean():.4f}")
print(f"   population value (0.4 * 2 - 0.1 * 6) / (0.4 - 0.1) = {(0.4 * 2 - 0.1 * 6) / 0.3:.4f}")
