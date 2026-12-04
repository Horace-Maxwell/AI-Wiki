# A toy AI risk register for a synthetic billing-support chatbot: likelihood x
# impact scores, a 5 x 5 risk matrix, ranking, residual risk after treatment,
# and a Monte Carlo estimate of annual loss with uncertainty. Every risk,
# score, rate, loss and cost below is invented for teaching.
import numpy as np

rng = np.random.default_rng(19)
YEARS = 20_000      # simulated years
TOLERANCE = 6       # residual score above this is escalated (our choice)

# name, characteristic, L, I, treatment, L after, I after,
# events/yr before, after, median loss $k before, after, log-sd, cost $k/yr
RISKS = [
    ("R1 wrong refund amount stated", "valid & reliable", 4, 3, "mitigate", 2, 3,
     6.0, 2.0, 8.0, 8.0, 1.0, 15.0),
    ("R2 leaks another customer's data", "privacy-enhanced", 2, 5, "mitigate", 1, 5,
     0.3, 0.1, 150.0, 150.0, 1.2, 10.0),
    ("R3 abusive or toxic reply", "safe", 3, 2, "mitigate", 2, 2,
     4.0, 2.0, 2.0, 2.0, 0.8, 3.0),
    ("R4 injected text changes an account", "secure & resilient", 2, 4, "mitigate", 1, 3,
     0.5, 0.2, 40.0, 20.0, 1.0, 8.0),
    ("R5 worse answers in minority languages", "fair, bias managed", 4, 3, "mitigate", 3, 2,
     5.0, 3.0, 5.0, 3.0, 0.9, 12.0),
    ("R6 outage during billing week", "valid & reliable", 3, 3, "accept", 3, 3,
     2.0, 2.0, 10.0, 10.0, 0.7, 0.0),
    ("R7 agents over-trust bot summaries", "accountable & transparent", 3, 3, "mitigate", 2, 3,
     3.0, 1.5, 6.0, 6.0, 1.0, 4.0),
    ("R8 users not told they chat with a bot", "accountable & transparent", 2, 4, "avoid", 1, 4,
     0.2, 0.02, 60.0, 60.0, 0.8, 1.0),
    ("R9 frequent minor formatting errors", "valid & reliable", 5, 2, "accept", 5, 2,
     40.0, 40.0, 0.2, 0.2, 0.5, 0.0),
]


def band(score):
    return "high" if score >= 10 else ("medium" if score >= 5 else "low")


print("Risk register (synthetic)")
print("  risk                                      L  I  score  band    -> treatment  L' I' residual")
for r in sorted(RISKS, key=lambda r: (-r[2] * r[3], r[0])):
    name, _, L, I, treat, L2, I2 = r[:7]
    res = L2 * I2
    flag = "  ESCALATE" if res > TOLERANCE else ""
    print(f"  {name:<41} {L}  {I}  {L * I:>5}  {band(L * I):<7} -> {treat:<9}  {L2}  {I2}  {res:>8}{flag}")

for label, li in (("before treatment", (2, 3)), ("after treatment", (5, 6))):
    grid = np.zeros((5, 5), dtype=int)
    for r in RISKS:
        grid[5 - r[li[0]], r[li[1]] - 1] += 1
    print(f"\nRisk matrix {label} (rows: likelihood 5..1, columns: impact 1..5)")
    for i, row in enumerate(grid):
        print(f"  L={5 - i}  " + "  ".join(str(v) if v else "." for v in row))
before = sum(r[2] * r[3] for r in RISKS)
after = sum(r[5] * r[6] for r in RISKS)
print(f"\nsum of scores: {before} before, {after} after;"
      f" high-band risks: {sum(band(r[2] * r[3]) == 'high' for r in RISKS)} before,"
      f" {sum(band(r[5] * r[6]) == 'high' for r in RISKS)} after")


def eal(lam, median, sd):
    return lam * median * np.exp(sd ** 2 / 2)


print("\nSame score, different expected loss")
for i in (1, 8):
    r = RISKS[i]
    print(f"  {r[0]:<41} score {r[2] * r[3]}  expected annual loss {eal(r[7], r[9], r[11]):6.1f} $k")


def simulate(after_treatment):
    total = np.zeros(YEARS)
    for r in RISKS:
        lam = r[8] if after_treatment else r[7]
        med = r[10] if after_treatment else r[9]
        lam_year = rng.gamma(4.0, lam / 4.0, YEARS)   # uncertain rate, CV 0.5
        n = rng.poisson(lam_year)
        losses = rng.lognormal(np.log(med), r[11], n.sum())
        year_of = np.repeat(np.arange(YEARS), n)
        np.add.at(total, year_of, losses)
    return total


print(f"\nMonte Carlo over {YEARS} simulated years (losses in $k)")
for label, flag, col in (("before", False, (7, 9)), ("after", True, (8, 10))):
    t = simulate(flag)
    exact = sum(eal(r[col[0]], r[col[1]], r[11]) for r in RISKS)
    se = t.std(ddof=1) / np.sqrt(YEARS)
    lo, med, hi, p99 = np.percentile(t, [5, 50, 95, 99])
    print(f"  {label:<6} mean {t.mean():6.1f} (exact {exact:6.1f}, MC s.e. {se:.1f})"
          f"  median {med:6.1f}  90% range {lo:6.1f}-{hi:6.1f}"
          f"  99th pct {p99:6.1f}  P(>200) {np.mean(t > 200):.3f}")

print("\nRanking by score vs by expected annual loss (before treatment)")
by_score = sorted(RISKS, key=lambda r: (-r[2] * r[3], r[0]))
by_eal = sorted(RISKS, key=lambda r: -eal(r[7], r[9], r[11]))
for k in range(len(RISKS)):
    a, b = by_score[k], by_eal[k]
    print(f"  {k + 1}. {a[0][:2]} score {a[2] * a[3]:>2}    |  {b[0][:2]} EAL {eal(b[7], b[9], b[11]):6.1f}")

print("\nTreatment cost vs reduction in expected annual loss ($k/yr)")
for r in RISKS:
    if r[4] in ("mitigate", "avoid"):
        cut = eal(r[7], r[9], r[11]) - eal(r[8], r[10], r[11])
        print(f"  {r[0][:2]} {r[4]:<9} reduction {cut:6.1f}  cost {r[12]:5.1f}  net {cut - r[12]:6.1f}")
