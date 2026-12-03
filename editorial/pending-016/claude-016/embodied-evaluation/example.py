# Synthetic evaluation of toy embodied agents (no simulator, no real robot).
import math
import numpy as np


def wilson(k, n, z=1.959964):
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


def spl(success, shortest, taken):
    return float(np.mean(success * shortest / np.maximum(taken, shortest)))


def binom_pmf(n, p):
    k = np.arange(n + 1)
    logc = np.array([math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) for i in k])
    return np.exp(logc + k * math.log(p) + (n - k) * math.log(1 - p))


print("1) SPL by hand (Anderson et al. examples)")
ell = np.array([4.0, 6.0, 5.0, 10.0])
print("  half succeed, optimal paths:", spl(np.array([1, 1, 0, 0]), ell, ell))
print("  all succeed, paths twice as long:", spl(np.ones(4), ell, 2 * ell))
print("  half succeed, paths twice as long:", spl(np.array([1, 1, 0, 0]), ell, 2 * ell))
print("  episode: shortest 8 m, walked 10 m, success ->", 8 / max(10, 8))

print("\n2) Two synthetic agents, 200 episodes each")
rng = np.random.default_rng(16)
n = 200
shortest = rng.uniform(1.0, 30.0, n)
agents = {
    "A (careful, wanders)": (0.80, 1.0, 1.0),
    "B (direct, gives up)": (0.70, 0.05, 0.1),
}
for name, (p_succ, detour_mean, detour_sd) in agents.items():
    s = (rng.random(n) < p_succ).astype(float)
    ratio = 1.0 + np.abs(rng.normal(detour_mean, detour_sd, n))
    taken = shortest * ratio
    k = int(s.sum())
    lo, hi = wilson(k, n)
    est = spl(s, shortest, taken)
    boot = []
    for _ in range(2000):
        idx = rng.integers(0, n, n)
        boot.append(spl(s[idx], shortest[idx], taken[idx]))
    blo, bhi = np.percentile(boot, [2.5, 97.5])
    print(f"  {name}: success {k}/{n} = {k/n:.3f} (Wilson 95% [{lo:.3f}, {hi:.3f}]), "
          f"SPL {est:.3f} (bootstrap 95% [{blo:.3f}, {bhi:.3f}])")

print("\n3) How often does a small evaluation rank two policies wrongly?")
print("  true success: policy X 0.70, policy Y 0.60 (X is better)")
for trials in [10, 20, 50, 100, 200, 400]:
    px = binom_pmf(trials, 0.70)
    py = binom_pmf(trials, 0.60)
    cdf_y = np.cumsum(py)
    p_wrong = float(np.sum(px[:-1] * (1 - cdf_y[:-1]))) if trials > 0 else 0.0
    p_tie = float(np.sum(px * py))
    print(f"  n = {trials:3d} trials each: P(Y observed better) = {p_wrong:.4f}, P(tie) = {p_tie:.4f}")

print("\n4) Bayesian A/B check with uniform priors (Kress-Gazit et al. example counts)")
grid = np.linspace(0.0, 1.0, 20001)
def prob_b_better(sa, fa, sb, fb):
    da = grid ** sa * (1 - grid) ** fa
    db = grid ** sb * (1 - grid) ** fb
    da /= da.sum()
    db /= db.sum()
    cdf_a = np.cumsum(da) - da
    return float(np.sum(db * cdf_a))
print(f"  A 15/18, B 11/17: P(B better than A) = {prob_b_better(15, 3, 11, 6):.3f}")
print(f"  A 150 succ/30 fail, B 110 succ/60 fail: P(B better than A) = {prob_b_better(150, 30, 110, 60):.2e}")

print("\n5) Does a cheap proxy rank policies like the real test? (toy numbers)")
real = np.array([0.20, 0.45, 0.50, 0.80])
proxies = {
    "proxy 1 (one swap of close policies)": np.array([0.10, 0.40, 0.35, 0.70]),
    "proxy 2 (one swap of distant policies)": np.array([0.40, 0.30, 0.35, 0.75]),
}
for name, sim in proxies.items():
    m = len(real)
    worst = []
    for i in range(m):
        rv = [abs(real[i] - real[j]) * float((sim[i] < sim[j]) != (real[i] < real[j])) for j in range(m)]
        worst.append(max(rv))
    mmrv = float(np.mean(worst))
    r = float(np.corrcoef(real, sim)[0, 1])
    print(f"  {name}: MMRV = {mmrv:.4f}, Pearson r = {r:.3f}")
