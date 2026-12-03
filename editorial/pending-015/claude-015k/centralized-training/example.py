"""Exact toy calculations for centralized training, decentralized execution.

No neural network is trained. STATE_2A/STATE_2B follow the two-step game
in the QMIX paper; PENALTY and the policies below are our own synthetic choices.
"""
from fractions import Fraction as F
from itertools import product

STATE_2A = [[7, 7], [7, 7]]
STATE_2B = [[0, 1], [1, 8]]
PENALTY = [[10, 0, -30], [0, 2, 0], [-30, 0, 10]]


def additive_fit(m):
    """Least-squares q1(a) + q2(b) under uniform data: row mean + column mean - grand mean."""
    n, k = len(m), len(m[0])
    grand = F(sum(map(sum, m)), n * k)
    rows = [F(sum(r), k) for r in m]
    cols = [F(sum(m[a][b] for a in range(n)), n) for b in range(k)]
    return [[rows[a] + cols[b] - grand for b in range(k)] for a in range(n)]


def argmax2(m):
    return max(product(range(len(m)), range(len(m[0]))), key=lambda ab: m[ab[0]][ab[1]])


def monotone_orderings(m):
    """Orderings of each agent's actions under which some monotone mixer fits m exactly."""
    def ok_rows(t):
        for x, y in product(range(len(t)), repeat=2):
            if all(t[x][b] <= t[y][b] for b in range(len(t[0]))) or all(t[x][b] >= t[y][b] for b in range(len(t[0]))):
                continue
            return False
        return True
    transposed = [list(c) for c in zip(*m)]
    # A monotone mixer needs every pair of rows (and of columns) to be ordered entrywise.
    return ok_rows(m), ok_rows(transposed)


def fmt(m):
    return [[str(v) for v in row] for row in m]


def softmax_score(pi, u):
    return [(1 if j == u else 0) - p for j, p in enumerate(pi)]


def gradient_stats(reward, policies, kind):
    """Exact mean and total variance of agent 1's one-sample policy-gradient estimate.

    reward maps a joint action tuple to the shared reward; agent 1 is index 0.
    """
    joints = list(product(*[range(len(p)) for p in policies]))

    def prob(u):
        out = F(1)
        for p, a in zip(policies, u):
            out *= p[a]
        return out

    v = sum(prob(u) * reward(u) for u in joints)
    pi1 = policies[0]
    mean, second = [F(0)] * len(pi1), F(0)
    for u in joints:
        if kind == 'reward':
            adv = reward(u)
        elif kind == 'value baseline':
            adv = reward(u) - v
        else:  # counterfactual: marginalize agent 1's action, keep the others fixed
            adv = reward(u) - sum(pi1[c] * reward((c,) + u[1:]) for c in range(len(pi1)))
        g = [s * adv for s in softmax_score(pi1, u[0])]
        mean = [m + prob(u) * x for m, x in zip(mean, g)]
        second += prob(u) * sum(x * x for x in g)
    return mean, second - sum(m * m for m in mean)


if __name__ == '__main__':
    fit_a, fit_b = additive_fit(STATE_2A), additive_fit(STATE_2B)
    print('additive fit, state 2A:', fmt(fit_a))
    print('additive fit, state 2B:', fmt(fit_b))
    best_a, best_b = max(map(max, fit_a)), max(map(max, fit_b))
    choice = 'A' if best_a >= best_b else 'B'
    true_reward = 7 if choice == 'A' else STATE_2B[1][1]
    print('step-1 greedy values A, B:', str(best_a), str(best_b), '-> choose', choice, 'reward', true_reward)
    print('optimal plan: choose B, then (B, B) for reward', max(map(max, STATE_2B)))
    print('monotone-representable rows/cols, state 2B:', monotone_orderings(STATE_2B))
    print('monotone-representable rows/cols, PENALTY:', monotone_orderings(PENALTY))
    fit_p = additive_fit(PENALTY)
    a, b = argmax2(fit_p)
    print('additive fit argmax on PENALTY:', 'LSR'[a] + 'LSR'[b], 'fitted', str(fit_p[a][b]),
          'true', PENALTY[a][b], 'vs best', max(map(max, PENALTY)))
    pi1 = [F(1, 2), F(1, 4), F(1, 4)]
    pi2 = [F(1, 2), F(1, 4), F(1, 4)]
    print('PENALTY, two agents, both policies (1/2, 1/4, 1/4):')
    for kind in ('reward', 'value baseline', 'counterfactual'):
        mean, var = gradient_stats(lambda u: PENALTY[u[0]][u[1]], [pi1, pi2], kind)
        print(f'{kind:>15}: mean gradient {[str(x) for x in mean]}, total variance {str(var)} = {float(var):.3f}')
    print('additive team, reward = number of agents choosing action 1, all policies (1/2, 1/2):')
    half = [F(1, 2), F(1, 2)]
    for n in (2, 4, 6):
        row = []
        for kind in ('reward', 'value baseline', 'counterfactual'):
            mean, var = gradient_stats(sum, [half] * n, kind)
            row.append(f'{kind} {str(var)}')
        print(f'n={n}: mean {[str(x) for x in mean]};', '; '.join(row))
    new_pi2 = [F(1, 10), F(8, 10), F(1, 10)]
    for name, p2 in (('old partner', pi2), ('new partner', new_pi2)):
        local = [sum(p * PENALTY[u][w] for w, p in enumerate(p2)) for u in range(3)]
        print(f'{name}: local Q1(u1) = {[str(x) for x in local]}; joint Q(L, L) = {PENALTY[0][0]}')
    print('greedy evaluations per step, 3 actions, n agents: joint 3^n vs decentralized 3n:',
          [(n, 3 ** n, 3 * n) for n in (2, 5, 10)])
