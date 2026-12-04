import math
import numpy as np

rng = np.random.default_rng(1901)


def p_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2))


def diff_ci(y_t, y_c):
    d = y_t.mean() - y_c.mean()
    se = math.sqrt(y_t.var(ddof=1) / len(y_t) + y_c.var(ddof=1) / len(y_c))
    return d, se


print("Part A. A/B test of an AI drafting assistant (synthetic)")
n = 20000
activity = rng.gamma(2.0, 2.5, size=2 * n)
drift = rng.lognormal(0.0, 0.25, size=2 * n)
pre = rng.poisson(activity)
treated = np.zeros(2 * n, dtype=bool)
treated[rng.permutation(2 * n)[:n]] = True
lift = 0.02
post = rng.poisson(activity * drift * np.where(treated, 1 + lift, 1.0))
y_t, y_c = post[treated], post[~treated]
d, se = diff_ci(y_t, y_c)
print(f"  users per arm {n}, control mean {y_c.mean():.3f} drafts, true lift {lift:.0%}")
print(f"  plain difference {d:+.3f}  SE {se:.4f}  95% CI [{d - 1.96 * se:+.3f}, {d + 1.96 * se:+.3f}]  p {p_two_sided(d / se):.4f}")
theta = np.cov(post, pre)[0, 1] / pre.var(ddof=1)
rho = np.corrcoef(post, pre)[0, 1]
adj = post - theta * (pre - pre.mean())
a_t, a_c = adj[treated], adj[~treated]
d2, se2 = diff_ci(a_t, a_c)
print(f"  theta {theta:.3f}  corr(pre, post) {rho:.3f}  1 - rho^2 {1 - rho ** 2:.3f}")
print(f"  CUPED difference {d2:+.3f}  SE {se2:.4f}  95% CI [{d2 - 1.96 * se2:+.3f}, {d2 + 1.96 * se2:+.3f}]  p {p_two_sided(d2 / se2):.6f}")
print(f"  variance ratio CUPED/plain {(se2 / se) ** 2:.3f}")
delta = lift * y_c.mean()
n_plain = 16 * post.var(ddof=1) / delta ** 2
n_cuped = 16 * adj.var(ddof=1) / delta ** 2
print(f"  users per arm for 80% power (16 s^2 / delta^2): plain {n_plain:,.0f}, CUPED {n_cuped:,.0f}")
started = post + rng.poisson(0.5 * activity * np.where(treated, 1 + lift, 1.0))
theta_b = np.cov(post, started)[0, 1] / started.var(ddof=1)
bad = post - theta_b * (started - started.mean())
d3, se3 = diff_ci(bad[treated], bad[~treated])
print(f"  adjusting by an in-experiment covariate (drafts started): {d3:+.3f}  SE {se3:.4f}  (biased towards 0)")
g_t = rng.random(n) < 0.024
g_c = rng.random(n) < 0.020
pg = (g_t.sum() + g_c.sum()) / (2 * n)
zg = (g_t.mean() - g_c.mean()) / math.sqrt(pg * (1 - pg) * 2 / n)
print(f"  guardrail: users reporting a wrong suggestion {g_t.mean():.2%} vs {g_c.mean():.2%}, z {zg:.2f}")

print()
print("Part B. Novelty: weekly effect on returning users decays (synthetic)")
weeks = 8
true_eff = [0.10 + 0.40 * 0.5 ** (w - 1) for w in range(1, weeks + 1)]
for w in range(1, weeks + 1):
    m = 20000
    base_r = rng.gamma(2.0, 2.5, size=2 * m)
    yc = rng.poisson(base_r[:m])
    yt = rng.poisson(base_r[m:] + true_eff[w - 1])
    dw, sw = diff_ci(yt, yc)
    print(f"  week {w}: true {true_eff[w - 1]:.3f}  estimate {dw:+.3f} (SE {sw:.3f})")
k = 2000 * weeks
base_n = rng.gamma(2.0, 2.5, size=2 * k)
nc = rng.poisson(base_n[:k])
nt = rng.poisson(base_n[k:] + 0.10)
dn, sn = diff_ci(nt, nc)
print(f"  new users only (2,000 per arm per week, pooled, no novelty): {dn:+.3f} (SE {sn:.3f})")
print(f"  true week-1 effect is {true_eff[0] / 0.10:.1f} times the long-run effect 0.100")

print()
print("Part C. Interference in a marketplace: sellers share fixed buyer demand (synthetic)")
markets, sellers, demand = 400, 20, 1000.0
boost, growth = 1.3, 0.02


def market_sales(treat_mask, attract):
    a = attract * np.where(treat_mask, boost, 1.0)
    total = demand * (1 + growth * treat_mask.mean())
    return rng.poisson(total * a / a.sum())


attract = rng.lognormal(0.0, 0.3, size=(markets, sellers))
print(f"  true global effect (everyone vs no one): {demand * growth / sellers:+.2f} sales per seller")
st, sc = [], []
for i in range(markets):
    mask = np.zeros(sellers, bool)
    mask[rng.permutation(sellers)[: sellers // 2]] = True
    s = market_sales(mask, attract[i])
    st.append(s[mask])
    sc.append(s[~mask])
dl, sl = diff_ci(np.concatenate(st), np.concatenate(sc))
print(f"  seller-level randomization: {dl:+.2f} (SE {sl:.2f})")
mk = np.zeros(markets, bool)
mk[rng.permutation(markets)[: markets // 2]] = True
per_market = np.array([market_sales(np.full(sellers, mk[i]), attract[i]).mean() for i in range(markets)])
dm, sm = diff_ci(per_market[mk], per_market[~mk])
print(f"  market-level randomization: {dm:+.2f} (SE {sm:.2f}), {markets // 2} markets per arm")

print()
print("Part D. Peeking at an A/A test once a day for 14 days (synthetic)")
sims, days, per_day = 4000, 14, 1000
x = rng.normal(0.0, 1.0 / math.sqrt(per_day), size=(sims, days, 2))
mean_diff = np.cumsum(x[:, :, 0] - x[:, :, 1], axis=1) / np.arange(1, days + 1)
se_d = math.sqrt(2 / per_day) / np.sqrt(np.arange(1, days + 1))
z = mean_diff / se_d
peek = (np.abs(z) > 1.96).any(axis=1).mean()
fixed = (np.abs(z[:, -1]) > 1.96).mean()
first7 = (np.abs(z[:, :7]) > 1.96).any(axis=1).mean()
print(f"  {sims} A/A experiments, {per_day} users per arm per day")
print(f"  stop at the first daily |z| > 1.96: false-positive rate {peek:.1%} (first 7 days alone {first7:.1%})")
print(f"  one look on day 14:                false-positive rate {fixed:.1%}")

print()
print("Part E. Sample ratio mismatch checks")


def srm(n_t, n_c):
    e = (n_t + n_c) / 2
    chi2 = (n_t - e) ** 2 / e + (n_c - e) ** 2 / e
    return chi2, math.erfc(math.sqrt(chi2 / 2))


c1, p1 = srm(821588, 815482)
print(f"  published example 821,588 vs 815,482: chi2 {c1:.2f}, p {p1:.2e} (about 1 in {1 / p1:,.0f})")
m = 100000
act = rng.gamma(2.0, 2.5, size=m)
arm = rng.random(m) < 0.5
y = rng.poisson(act)
light = act < np.quantile(act, 0.2)
lost = arm & light & (rng.random(m) < 0.10)
keep = ~lost
c2, p2 = srm(int((arm & keep).sum()), int((~arm & keep).sum()))
dd, ss = diff_ci(y[arm & keep], y[~arm & keep])
print(f"  toy: treatment loses logs for 10% of its lightest fifth of users; true effect 0")
print(f"  observed users {int((arm & keep).sum()):,} vs {int((~arm & keep).sum()):,}: chi2 {c2:.1f}, p {p2:.1e}")
print(f"  apparent lift {dd:+.3f} drafts (z {dd / ss:.2f}) created only by the missing users")
