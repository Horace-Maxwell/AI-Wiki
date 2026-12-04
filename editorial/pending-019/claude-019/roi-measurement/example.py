import math
import numpy as np

rng = np.random.default_rng(1903)

print("Part A. Before/after versus a randomized rollout (synthetic support team)")
agents, weeks, launch = 400, 24, 12
skill = rng.normal(0.0, 1.0, size=agents)
base = 50.0 * np.exp(0.15 * skill)
trend = 1.012 ** np.arange(weeks)
true_lift = 0.05


def resolved(treat_from):
    on = (np.arange(weeks)[None, :] >= treat_from[:, None])
    mean = base[:, None] * trend[None, :] * np.where(on, 1 + true_lift, 1.0)
    return rng.poisson(mean)


everyone = resolved(np.full(agents, launch))
before = everyone[:, :launch].mean()
after = everyone[:, launch:].mean()
print(f"  true effect of the tool: +{true_lift:.0%}; workload grows 1.2% per week anyway")
print(f"  before/after (all agents, weeks 1-12 vs 13-24): {before:.2f} -> {after:.2f} tickets, {after / before - 1:+.1%}")
group = rng.permutation(agents) < agents // 2
start = np.where(group, launch, weeks + 1)
rollout = resolved(start)
post_t = rollout[group, launch:].mean(axis=1)
post_c = rollout[~group, launch:].mean(axis=1)
pre_t = rollout[group, :launch].mean(axis=1)
pre_c = rollout[~group, :launch].mean(axis=1)
ratio = post_t.mean() / post_c.mean() - 1
d = post_t.mean() - post_c.mean()
se = math.sqrt(post_t.var(ddof=1) / len(post_t) + post_c.var(ddof=1) / len(post_c))
print(f"  randomized rollout, weeks 13-24: {post_t.mean():.2f} vs {post_c.mean():.2f}, {ratio:+.1%}, difference {d:+.2f} (SE {se:.2f})")
lr_t = np.log(post_t / pre_t)
lr_c = np.log(post_c / pre_c)
dl = lr_t.mean() - lr_c.mean()
sl = math.sqrt(lr_t.var(ddof=1) / len(lr_t) + lr_c.var(ddof=1) / len(lr_c))
lift_hat = math.exp(dl) - 1
lo, hi = math.exp(dl - 1.96 * sl) - 1, math.exp(dl + 1.96 * sl) - 1
print(f"  same rollout, change against each agent's own baseline: {lift_hat:+.1%}, 95% CI [{lo:+.1%}, {hi:+.1%}]")
reps, cover, ests = 200, 0, []
for _ in range(reps):
    g = rng.permutation(agents) < agents // 2
    r = resolved(np.where(g, launch, weeks + 1))
    a = np.log(r[g, launch:].mean(axis=1) / r[g, :launch].mean(axis=1))
    b = np.log(r[~g, launch:].mean(axis=1) / r[~g, :launch].mean(axis=1))
    m = a.mean() - b.mean()
    e = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    cover += (m - 1.96 * e <= math.log(1 + true_lift) <= m + 1.96 * e)
    ests.append(math.exp(m) - 1)
print(f"  {reps} repeated rollouts: mean own-baseline estimate {np.mean(ests):+.1%}, 95% CI covers +5% in {cover / reps:.0%}")
print(f"  workload trend alone over 12 weeks: {trend[launch] - 1:+.1%}")

print()
print("Part B. Net value with costs and a confidence interval (invented prices)")
value_per_ticket = 6.0
seats = 400
weeks_year = 48
licence = 20.0 * 12
setup = 60000.0
review_hours = 0.25 * weeks_year
wage = 40.0
tickets = post_c.mean()
extra = lift_hat * tickets
scale = value_per_ticket * weeks_year * seats
gain = extra * scale
print(f"  extra tickets per agent-week: {extra:.2f} (lift {lift_hat:.1%} of {tickets:.2f}); yearly gain {gain:,.0f}")
costs_visible = licence * seats + setup
costs_hidden = review_hours * wage * seats
for label, cost in [("licences and setup only", costs_visible), ("plus review time", costs_visible + costs_hidden)]:
    net = gain - cost
    net_lo = lo * tickets * scale - cost
    net_hi = hi * tickets * scale - cost
    print(f"  {label}: cost {cost:,.0f}; net {net:,.0f}, 95% CI [{net_lo:,.0f}, {net_hi:,.0f}]; ROI {net / cost:+.0%}")
breakeven = (costs_visible + costs_hidden) / scale
print(f"  break-even: {breakeven:.2f} extra tickets per agent-week, a lift of {breakeven / tickets:.1%}")

print()
print("Part C. Uneven effects by prior skill (labelled illustration, invented sizes)")
n = 4000
s = rng.normal(0.0, 1.0, size=n)
q = np.searchsorted(np.quantile(s, [0.2, 0.4, 0.6, 0.8]), s)
t = rng.permutation(n) < n // 2
eff = np.array([0.30, 0.20, 0.10, 0.04, 0.00])
y = rng.poisson(50.0 * np.exp(0.15 * s) * (1 + t * eff[q]))
for k in range(5):
    a, b = y[(q == k) & t], y[(q == k) & ~t]
    r = a.mean() / b.mean() - 1
    se_r = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) / b.mean()
    print(f"  skill quintile {k + 1}: estimated lift {r:+.1%} (SE {se_r:.1%}), true {eff[k]:+.0%}")
print(f"  pooled estimate: {y[t].mean() / y[~t].mean() - 1:+.1%}")
inside_gain, outside_loss = 0.25, -0.20
for share_out in [0.0, 0.2, 0.5]:
    net_q = (1 - share_out) * inside_gain + share_out * outside_loss
    print(f"  task mix with {share_out:.0%} outside the tool's competence: average change {net_q:+.3f}")

print()
print("Part D. Why measured productivity can dip first (toy J-curve)")
years = 6
redesign_hours = [0.10, 0.08, 0.04, 0.0, 0.0, 0.0]
true_gain = [0.0, 0.02, 0.06, 0.10, 0.12, 0.12]
for yr in range(years):
    output = 1.0 + true_gain[yr]
    hours = 1.0 + redesign_hours[yr]
    print(f"  year {yr + 1}: measured output per hour {output / hours:.3f} (redesign hours {redesign_hours[yr]:.2f}, gain {true_gain[yr]:.2f})")
