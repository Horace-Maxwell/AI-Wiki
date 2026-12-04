# A synthetic benefits agency: a risk score flags claims for review, caseworkers
# decide, some wrongly refused claimants appeal, and an automated debt rule
# averages income. Every number is invented; nothing describes a real system.
import numpy as np

rng = np.random.default_rng(2019)
N = 100_000
FLAG_SHARE = 0.10  # the agency can review 10% of claims

# 1. Claims, a risk score and a review cut-off
group = rng.uniform(0, 1, N) < 0.2  # a minority group, 20% of claimants
p_bad = 1 / (1 + np.exp(-(-3.4 + 0.3 * group)))  # true rate of incorrect claims
bad = rng.uniform(0, 1, N) < p_bad
signal = rng.normal(0, 1, N) + 1.3 * bad  # what the case data reveal
score_fair = signal
score_proxy = signal + 0.6 * group  # same data plus a weight on group membership


def screen(score):
    cut = np.quantile(score, 1 - FLAG_SHARE)
    return score >= cut


def describe(name, flag):
    eligible = ~bad
    print("%-28s flagged %5d | incorrect claims caught %.3f | precision %.3f"
          % (name, flag.sum(), flag[bad].mean(), bad[flag].mean()))
    print("%-28s eligible flagged: all %.3f, group %.3f, others %.3f"
          % ("", flag[eligible].mean(), flag[eligible & group].mean(), flag[eligible & ~group].mean()))


print("claimants %d, incorrect claims %d (%.3f)" % (N, bad.sum(), bad.mean()))
print("incorrect-claim rate: group %.3f, others %.3f" % (bad[group].mean(), bad[~group].mean()))
flag = screen(score_fair)
describe("score without group weight", flag)
describe("score with group weight", screen(score_proxy))

# 2. Review and appeal (using the score without the group weight)
CLEAR_ELIGIBLE = 0.85  # caseworker clears a flagged eligible claimant
APPEAL_WIN = 0.90  # an appeal by an eligible claimant succeeds
fp = flag & ~bad
refused_wrongly = fp & (rng.uniform(0, 1, N) > CLEAR_ELIGIBLE)
print()
print("eligible claimants flagged: %d (%.1f%% of flags); payments held while they send documents"
      % (fp.sum(), 100 * fp.sum() / flag.sum()))
print("eligible claimants refused after review: %d" % refused_wrongly.sum())
for appeal_rate in (0.1, 0.3, 0.6):
    appeals = refused_wrongly & (rng.uniform(0, 1, N) < appeal_rate)
    fixed = appeals & (rng.uniform(0, 1, N) < APPEAL_WIN)
    print("  appeal rate %.1f: corrected %4d (%.3f of wrongful refusals), still wrong %4d"
          % (appeal_rate, fixed.sum(), fixed.sum() / refused_wrongly.sum(), refused_wrongly.sum() - fixed.sum()))

# 3. An automated debt rule that averages annual income (illustration only)
BASE, FREE, TAPER = 1000.0, 300.0, 0.5  # monthly benefit, income-free area, taper rate


def benefit(income):
    return np.maximum(0.0, BASE - TAPER * np.maximum(0.0, income - FREE))


def debts(income, on_benefit):
    # Claimants report every month honestly, so they were paid their true entitlement.
    paid = np.where(on_benefit, benefit(income), 0.0)
    avg = income.sum(axis=-1, keepdims=True) / 12.0  # the rule spreads annual income evenly
    averaged_entitlement = np.where(on_benefit, benefit(np.broadcast_to(avg, income.shape)), 0.0)
    true_debt = np.zeros(income.shape[:-1])
    return true_debt, (paid - averaged_entitlement).sum(axis=-1)


steady = np.full(12, 600.0)
seasonal = np.array([2400.0] * 6 + [0.0] * 6)
print()
print("debt rule (true monthly income vs annual income averaged over 12 months):")
for name, inc, on in [("steady 600/month, on benefit all year", steady, np.ones(12, bool)),
                      ("seasonal: 6 months work, 6 months on benefit", seasonal, seasonal == 0)]:
    t, a = debts(inc, on)
    print("  %-46s true debt %6.0f  averaged-rule debt %6.0f" % (name, t, a))

M = 10_000
months_worked = rng.integers(0, 13, M)
order = rng.permuted(np.tile(np.arange(12), (M, 1)), axis=1)
works = order < months_worked[:, None]
wage = rng.uniform(1500, 3500, (M, 1))
income = np.where(works, wage, rng.uniform(0, 400, (M, 12)))
on = ~works
t, a = debts(income, on)
gap = a - t
varied = (months_worked > 0) & (months_worked < 12)
print("population of %d with irregular work (all honest, true debt %.0f in total):" % (M, t.sum()))
print("  people assigned a debt by averaging: %d (%.3f); among them mean debt %.0f"
      % ((gap > 1).sum(), (gap > 1).mean(), gap[gap > 1].mean()))
print("  share of people with some months of work who get a false debt: %.3f" % (gap[varied] > 1).mean())
