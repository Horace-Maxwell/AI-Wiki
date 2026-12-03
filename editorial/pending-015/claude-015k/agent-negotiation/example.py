"""Original deterministic bargaining calculations and scripted negotiators.
No dataset, no language model: item values and concession rules are synthetic."""
import itertools
import json
import math

COUNTS = (3, 1, 2)
VALUES_A = (2, 2, 1)
VALUES_B = (1, 1, 3)


def rubinstein_share(d1, d2):
    """Proposer 1's share in the unique subgame-perfect outcome."""
    if not (0 <= d1 < 1 and 0 <= d2 < 1):
        raise ValueError('discount factors must lie in [0, 1)')
    return (1 - d2) / (1 - d1 * d2)


def finite_horizon_share(d1, d2, periods):
    """Backward induction: the last proposer takes the whole pie."""
    share = 1.0
    proposer = 1 if periods % 2 == 1 else 2
    for _ in range(periods - 1):
        responder_discount = d2 if proposer == 2 else d1
        share = 1 - responder_discount * share
        proposer = 2 if proposer == 1 else 1
    return share


def utility(values, bundle):
    return sum(v * n for v, n in zip(values, bundle))


def allocations():
    for bundle in itertools.product(*(range(c + 1) for c in COUNTS)):
        other = tuple(c - n for c, n in zip(COUNTS, bundle))
        yield bundle, (utility(VALUES_A, bundle), utility(VALUES_B, other))


def pareto(points):
    return sorted({u for _, u in points if not any(
        v[0] >= u[0] and v[1] >= u[1] and v != u for _, v in points)})


def aspiration(t, deadline, beta, best, reserve):
    """Scripted time-dependent target: beta < 1 concedes late, beta > 1 concedes early."""
    return best - (best - reserve) * (min(t, deadline) / deadline) ** (1 / beta)


def negotiate(beta_a, beta_b, deadline=8, reserve=(4, 4), knows_other=True):
    """Alternating offers. Each side accepts when the offer meets its own current target."""
    space = list(allocations())
    for t in range(deadline + 1):
        proposer = 'A' if t % 2 == 0 else 'B'
        me, them = (0, 1) if proposer == 'A' else (1, 0)
        target_me = aspiration(t, deadline, beta_a if me == 0 else beta_b, 10, reserve[me])
        target_them = aspiration(t, deadline, beta_b if me == 0 else beta_a, 10, reserve[them])
        candidates = [(bundle, u) for bundle, u in space if u[me] >= target_me]
        if knows_other:
            bundle, offer = max(candidates, key=lambda c: (c[1][them], c[1][me]))
        else:
            bundle, offer = min(candidates, key=lambda c: (c[1][me], c[0]))
        if offer[them] >= target_them:
            return dict(agreed=True, round=t, proposer=proposer, a_bundle=list(bundle),
                        utilities=list(offer))
    return dict(agreed=False, round=None, proposer=None, a_bundle=None, utilities=[0, 0])


if __name__ == '__main__':
    space = list(allocations())
    frontier = pareto(space)
    nash = max(frontier, key=lambda u: (u[0] * u[1], u[0]))
    utilitarian = max(frontier, key=lambda u: (u[0] + u[1], u[0]))
    runs = {}
    for name, (ba, bb) in {'conceder_vs_conceder': (3, 3), 'boulware_vs_conceder': (0.3, 3),
                           'boulware_vs_boulware': (0.3, 0.3)}.items():
        for info in ('known', 'private'):
            r = negotiate(ba, bb, knows_other=(info == 'known'))
            r['pareto_optimal'] = tuple(r['utilities']) in frontier
            r['nash_product'] = r['utilities'][0] * r['utilities'][1]
            runs[f'{name}_{info}'] = r
    no_zone = negotiate(0.3, 0.3, reserve=(7, 7))
    rates = [(r1, r2) for r1, r2 in ((1, 1), (1, 2), (2, 1))]
    limits = []
    for r1, r2 in rates:
        row = {'r1': r1, 'r2': r2, 'limit_r2_over_sum': r2 / (r1 + r2)}
        for dt in (1.0, 0.1, 0.01):
            row[f'dt_{dt}'] = round(rubinstein_share(math.exp(-r1 * dt), math.exp(-r2 * dt)), 6)
        limits.append(row)
    print(json.dumps(dict(
        rubinstein_0_9_0_8=round(rubinstein_share(.9, .8), 6),
        finite_horizon={T: round(finite_horizon_share(.9, .8, T), 6) for T in (1, 2, 3, 4, 10, 50)},
        equal_discount_0_9=round(rubinstein_share(.9, .9), 6),
        vanishing_period_limits=limits,
        allocations=len(space), pareto_frontier=[list(u) for u in frontier],
        nash_point=list(nash), nash_product=nash[0] * nash[1], utilitarian_point=list(utilitarian),
        negotiations=runs, reserves_7_7=no_zone,
    ), indent=2))
