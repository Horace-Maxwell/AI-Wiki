"""Single-item auctions under a stated model: n risk-neutral bidders, independent private
values drawn uniformly from [0, 1], symmetric equilibrium bidding. Synthetic data only."""
import random
import statistics
from fractions import Fraction as F


def exact_moments(n):
    """Exact revenue mean/variance: second-price (truthful) and first-price ((n-1)/n * value)."""
    spa_mean = F(n - 1, n + 1)                               # second-highest of n uniforms
    spa_var = F(2 * (n - 1), (n + 1) ** 2 * (n + 2))
    c = F(n - 1, n)
    fpa_mean = c * F(n, n + 1)                               # shaded highest value
    fpa_var = c * c * F(n, (n + 1) ** 2 * (n + 2))
    return spa_mean, spa_var, fpa_mean, fpa_var


def reserve_revenue(n, r):
    """Expected revenue of a second-price auction with reserve r, via E[virtual value of winner].
    For U[0,1], phi(v) = 2v - 1, so revenue = n * integral_r^1 (2v - 1) v^(n-1) dv."""
    r = F(r)
    return n * (F(2, n + 1) * (1 - r ** (n + 1)) - F(1, n) * (1 - r ** n))


def simulate(n, rounds, seed, shade=None, reserve=0.0):
    rng = random.Random(seed)
    spa, fpa = [], []
    shade = (n - 1) / n if shade is None else shade
    for _ in range(rounds):
        v = sorted(rng.random() for _ in range(n))
        top, second = v[-1], v[-2]
        spa.append(max(second, reserve) if top >= reserve else 0.0)
        fpa.append(shade * top)
    return spa, fpa


def fpa_utility(value, bid, n):
    """Exact expected utility of one bidder bidding `bid` when the n-1 others bid (n-1)/n * value."""
    c = F(n - 1, n)
    win = min(F(1), bid / c) ** (n - 1)
    return (value - bid) * win


for n in (2, 3, 5):
    sm, sv, fm, fv = exact_moments(n)
    spa, fpa = simulate(n, 200_000, seed=7 + n)
    print(f'n={n}: exact mean revenue SPA={sm} FPA={fm}; exact variance SPA={sv} FPA={fv}')
    print(f'      simulated mean SPA={statistics.fmean(spa):.5f} FPA={statistics.fmean(fpa):.5f};'
          f' variance SPA={statistics.pvariance(spa):.5f} FPA={statistics.pvariance(fpa):.5f}')

n, value = 3, F(3, 5)
grid = [F(k, 100) for k in range(0, 61)]
best = max(grid, key=lambda b: fpa_utility(value, b, n))
print(f'FPA best response, n={n}, value={value}: best bid on 0.01 grid = {best},'
      f' utility {fpa_utility(value, best, n)}; equilibrium bid {F(n - 1, n) * value};'
      f' truthful bid utility {fpa_utility(value, value, n)}')

print('Reserve prices with n=2:')
for r in (0, F(1, 4), F(1, 2), F(3, 4)):
    print(f'  reserve {r}: exact expected revenue {reserve_revenue(2, r)}')
spa_r, _ = simulate(2, 200_000, seed=99, reserve=0.5)
print(f'  simulated with reserve 1/2: {statistics.fmean(spa_r):.5f}')
print(f'  third bidder, no reserve: {reserve_revenue(3, 0)}'
      f' vs two bidders with reserve 1/2: {reserve_revenue(2, F(1, 2))}')

_, wrong = simulate(4, 200_000, seed=21, shade=0.5)
print(f'n=4 if everyone bid half their value in FPA (not an equilibrium): mean revenue'
      f' {statistics.fmean(wrong):.5f} vs equilibrium {exact_moments(4)[2]}')
