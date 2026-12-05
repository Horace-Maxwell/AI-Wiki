# Marginal risk of releasing a model, on a fully made-up misuse pathway.
# No real domain is modelled: the three steps are abstract and every number is illustrative.
import numpy as np

rng = np.random.default_rng(2024)


def harm(n_attempts, p, defence):
    """Expected harmful outcomes per year: attempts x chance every step succeeds x not stopped."""
    return n_attempts * np.prod(p, axis=0) * (1 - defence)


def with_uplift(p_step, g):
    """A model closes a share g of the remaining gap on one step: p -> p + g(1 - p)."""
    return p_step + g * (1 - p_step)


# Point estimates. Step 1 = obtaining know-how, step 2 = obtaining means, step 3 = acting unnoticed.
N, DEF = 1000, 0.5
access = {"no model": 0.0, "closed model (API)": 0.15, "open weights": 0.30}
cases = {"know-how is the bottleneck": [0.02, 0.50, 0.40],
         "means are the bottleneck": [0.40, 0.02, 0.40]}
print("point estimates: expected harmful outcomes per year (illustrative)")
for name, p in cases.items():
    base = harm(N, np.array(p), DEF)
    row = []
    for label, g in access.items():
        q = np.array([with_uplift(p[0], g), p[1], p[2]])
        row.append("%s %.2f" % (label, harm(N, q, DEF)))
    print("  %-27s %s" % (name, " | ".join(row)))
    q_open = np.array([with_uplift(p[0], access["open weights"]), p[1], p[2]])
    q_closed = np.array([with_uplift(p[0], access["closed model (API)"]), p[1], p[2]])
    print("  %-27s marginal vs no model %+.2f, vs closed model %+.2f, ratio vs no model %.1fx"
          % ("", harm(N, q_open, DEF) - base, harm(N, q_open, DEF) - harm(N, q_closed, DEF),
             harm(N, q_open, DEF) / base))

# A new downstream defence (step 5 of the framework): how strong must it be to cancel the increase?
p = np.array(cases["know-how is the bottleneck"])
q = np.array([with_uplift(p[0], access["open weights"]), p[1], p[2]])
d_needed = 1 - harm(N, p, DEF) / (N * np.prod(q))
print()
print("defence needed to bring open-weights harm back to the no-model level: %.3f (now %.2f)"
      % (d_needed, DEF))

# Monte Carlo: the same calculation when every input is uncertain.
M = 100_000
n_mc = rng.lognormal(np.log(1000), 0.7, M)
p1 = rng.beta(2, 60, M)          # know-how step, centred near 0.03
p2 = rng.beta(5, 5, M)
p3 = rng.beta(4, 6, M)
d = rng.uniform(0.3, 0.7, M)
g_open = rng.beta(1.5, 4.5, M)   # uplift: very uncertain, mean 0.25
g_closed = g_open * rng.uniform(0.2, 0.8, M)  # safeguards remove part of it
base = harm(n_mc, np.array([p1, p2, p3]), d)
open_ = harm(n_mc, np.array([with_uplift(p1, g_open), p2, p3]), d)
closed = harm(n_mc, np.array([with_uplift(p1, g_closed), p2, p3]), d)
THRESH = 5.0
print()
print("Monte Carlo over uncertain inputs (%d draws):" % M)
for label, delta in [("open vs no model", open_ - base), ("open vs closed", open_ - closed)]:
    lo, med, hi = np.percentile(delta, [5, 50, 95])
    print("  %-17s median %+6.2f, 90%% interval [%+.2f, %+.2f], P(increase > %.0f) = %.3f"
          % (label, med, lo, hi, THRESH, np.mean(delta > THRESH)))
ranks = {k: np.argsort(np.argsort(v)) for k, v in
         [("attempts", n_mc), ("know-how p1", p1), ("means p2", p2), ("acting p3", p3),
          ("defence", d), ("uplift g", g_open)]}
r_delta = np.argsort(np.argsort(open_ - base))
print("  rank correlation with the open-vs-no-model increase:",
      ", ".join("%s %+.2f" % (k, np.corrcoef(v, r_delta)[0, 1]) for k, v in ranks.items()))
for g_fixed in (0.05, 0.25, 0.50):
    delta = harm(n_mc, np.array([with_uplift(p1, g_fixed), p2, p3]), d) - base
    print("  if uplift were known to be %.2f: median %+.2f, P(increase > %.0f) = %.3f"
          % (g_fixed, np.median(delta), THRESH, np.mean(delta > THRESH)))

# An uplift study: two arms, a binary task score, a two-sided test at the 5% level.
print()
print("uplift study power (control success 0.20, true success with model 0.30):")
for n in (15, 50, 200):
    sims = 20_000
    c = rng.binomial(n, 0.20, sims) / n
    t = rng.binomial(n, 0.30, sims) / n
    pooled = (c + t) / 2
    se = np.sqrt(np.maximum(pooled * (1 - pooled), 1e-12) * 2 / n)
    z = (t - c) / se
    half = 1.96 * np.sqrt(0.2 * 0.8 / n + 0.3 * 0.7 / n)
    print("  %3d per arm: power %.3f, typical 95%% CI half-width for the difference %.3f"
          % (n, np.mean(np.abs(z) > 1.96), half))
