# Synthetic effect-size demo: all data are simulated, no real models.
import itertools
import math
from statistics import NormalDist

import numpy as np

Z975 = NormalDist().inv_cdf(0.975)


def pooled_sd(x, y):
    n1, n2 = len(x), len(y)
    v = ((n1 - 1) * x.var(ddof=1) + (n2 - 1) * y.var(ddof=1)) / (n1 + n2 - 2)
    return math.sqrt(v)


def hedges_factor(n1, n2):
    return 1 - 3 / (4 * (n1 + n2) - 9)


def two_sided_p(z):
    return math.erfc(abs(z) / math.sqrt(2))


print("A. Significance is not size")
rng = np.random.default_rng(2018)
n = 50_000
x = rng.normal(0.0, 1.0, n)
y = rng.normal(0.03, 1.0, n)
diff = y.mean() - x.mean()
se = math.sqrt(x.var(ddof=1) / n + y.var(ddof=1) / n)
d = diff / pooled_sd(x, y)
print(f"  large study: n={n} per group")
print(f"    difference {diff:.4f}, 95% CI [{diff - Z975 * se:.4f}, {diff + Z975 * se:.4f}]")
print(f"    z = {diff / se:.2f}, p = {two_sided_p(diff / se):.1e}, Cohen's d = {d:.3f}")

rng = np.random.default_rng(31)
m = 8
xs = rng.normal(0.0, 1.0, m)
ys = rng.normal(0.8, 1.0, m)
obs = ys.mean() - xs.mean()
pool = np.concatenate([xs, ys])
total = pool.sum()
diffs = []
for idx in itertools.combinations(range(2 * m), m):
    s = pool[list(idx)].sum()
    diffs.append(s / m - (total - s) / m)
diffs = np.array(diffs)
p_perm = np.mean(np.abs(diffs) >= abs(obs) - 1e-12)
ds = obs / pooled_sd(xs, ys)
gs = ds * hedges_factor(m, m)
B = 10_000
bx = xs[rng.integers(0, m, (B, m))]
by = ys[rng.integers(0, m, (B, m))]
bdiff = by.mean(1) - bx.mean(1)
bsd = np.sqrt((bx.var(1, ddof=1) + by.var(1, ddof=1)) / 2)
bg = bdiff / bsd * hedges_factor(m, m)
lo, hi = np.percentile(bdiff, [2.5, 97.5])
glo, ghi = np.percentile(bg, [2.5, 97.5])
print(f"  small study: n={m} per group, exact permutation test over {len(diffs)} splits")
print(f"    difference {obs:.3f}, bootstrap 95% CI [{lo:.3f}, {hi:.3f}]")
print(f"    p = {p_perm:.3f}, Cohen's d_s = {ds:.3f}, Hedges' g_s = {gs:.3f}")
print(f"    bootstrap 95% CI for g_s [{glo:.2f}, {ghi:.2f}]")

print()
print("B. Cohen's d and Hedges' g from summary statistics")
m1, s1, m2, s2, n1, n2 = 8.7, 0.82, 7.7, 0.95, 10, 10
sp = math.sqrt(((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2))
d_sum = (m1 - m2) / sp
print(f"  pooled SD {sp:.4f}, d_s = {d_sum:.3f}, correction {hedges_factor(n1, n2):.4f}, g_s = {d_sum * hedges_factor(n1, n2):.3f}")
for k in (5, 10, 20, 50, 100):
    print(f"  n={k:3d} per group: g/d = {hedges_factor(k, k):.4f}")

print()
print("C. Two classifiers on the same 2000 test items")
rng = np.random.default_rng(42)
N = 2000
cells = rng.choice(4, size=N, p=[0.78, 0.06, 0.035, 0.125])
a = np.isin(cells, [0, 1]).astype(float)
b = np.isin(cells, [0, 2]).astype(float)
pa, pb = a.mean(), b.mean()
n11 = int(np.sum(cells == 0)); n10 = int(np.sum(cells == 1))
n01 = int(np.sum(cells == 2)); n00 = int(np.sum(cells == 3))
print(f"  accuracy A {pa:.4f}, B {pb:.4f}, risk difference {pa - pb:.4f}")
print(f"  table: both right {n11}, only A right {n10}, only B right {n01}, both wrong {n00}")
B = 10_000
idx = rng.integers(0, N, (B, N))
paired = a[idx].mean(1) - b[idx].mean(1)
idx2 = rng.integers(0, N, (B, N))
unpaired = a[idx].mean(1) - b[idx2].mean(1)
plo, phi = np.percentile(paired, [2.5, 97.5])
ulo, uhi = np.percentile(unpaired, [2.5, 97.5])
print(f"  paired bootstrap 95% CI   [{plo:.4f}, {phi:.4f}]  width {phi - plo:.4f}")
print(f"  unpaired bootstrap 95% CI [{ulo:.4f}, {uhi:.4f}]  width {uhi - ulo:.4f}")
z = (n10 - n01) / math.sqrt(n10 + n01)
print(f"  McNemar z = {z:.2f}, p = {two_sided_p(z):.4f}")
share = n10 / (n10 + n01)
k = n10 + n01
c = Z975
centre = (share + c * c / (2 * k)) / (1 + c * c / k)
half = c * math.sqrt(share * (1 - share) / k + c * c / (4 * k * k)) / (1 + c * c / k)
wl, wh = centre - half, centre + half
print(f"  A wins {share:.3f} of disagreements, Wilson 95% CI [{wl:.3f}, {wh:.3f}]")
print(f"  discordant odds ratio {n10 / n01:.2f}, 95% CI [{wl / (1 - wl):.2f}, {wh / (1 - wh):.2f}]")
odds = lambda p: p / (1 - p)
print(f"  marginal odds ratio {odds(pa) / odds(pb):.3f}")
print(f"  error rates A {1 - pa:.4f}, B {1 - pb:.4f}, relative error reduction {(pa - pb) / (1 - pb):.3f}")

print()
print("D. Ten paired training runs: probability of outperforming")
rng = np.random.default_rng(11)
noise = rng.normal(0.0, 0.006, (10, 2))
shared = rng.normal(0.0, 0.004, 10)
acc_a = 0.840 + shared + noise[:, 0]
acc_b = 0.836 + shared + noise[:, 1]
wins = acc_a > acc_b
print("  run  A       B       A>B")
for i in range(10):
    print(f"  {i:3d}  {acc_a[i]:.4f}  {acc_b[i]:.4f}  {int(wins[i])}")
print(f"  mean difference {np.mean(acc_a - acc_b):.4f}, P(A>B) = {wins.mean():.2f}")
bw = wins[rng.integers(0, 10, (10_000, 10))].mean(1)
blo, bhi = np.percentile(bw, [2.5, 97.5])
print(f"  bootstrap 95% CI for P(A>B) [{blo:.2f}, {bhi:.2f}]")
