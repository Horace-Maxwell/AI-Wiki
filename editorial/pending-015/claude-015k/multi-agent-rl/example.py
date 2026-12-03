"""Original tabular toy experiments for multi-agent RL.

Synthetic stateless games only; no real environment, robot or game engine.
"""
import random
from fractions import Fraction

# Matching pennies: row payoff; the column player receives the negative.
PENNIES = [[1, -1], [-1, 1]]
# Shared-reward stage games with actions L, S, R (all numbers are our own).
# FORMATION: both-left and both-right score 10, L1/R2 breaks formation (0),
# every other pair collides. PENALTY: a safe middle action next to a costly miss.
FORMATION = [[10, -5, 0], [-5, -10, -5], [-10, -5, 10]]
PENALTY = [[10, 0, -30], [0, 2, 0], [-30, 0, 10]]
NAMES = 'LSR'


def greedy(q, rng):
    best = max(q)
    return rng.choice([i for i, v in enumerate(q) if v == best])


def act(q, eps, rng):
    return rng.randrange(len(q)) if rng.random() < eps else greedy(q, rng)


def pennies_iql(steps=20000, window=2000, alpha=0.1, eps=0.1, seed=0):
    """Two independent stateless Q-learners; each ignores the other's action."""
    rng = random.Random(seed)
    q1, q2 = [0.0, 0.0], [0.0, 0.0]
    rows, heads1, heads2, switches, last = [], 0, 0, 0, None
    for t in range(1, steps + 1):
        a1, a2 = act(q1, eps, rng), act(q2, eps, rng)
        r = PENNIES[a1][a2]
        q1[a1] += alpha * (r - q1[a1])
        q2[a2] += alpha * (-r - q2[a2])
        heads1 += a1 == 0
        heads2 += a2 == 0
        g = 0 if q1[0] >= q1[1] else 1
        switches += last is not None and g != last
        last = g
        if t % window == 0:
            p2 = heads2 / window
            # Expected reward of agent 1's "heads" given the opponent's recent mix.
            rows.append((t, round(heads1 / window, 3), round(p2, 3), round(2 * p2 - 1, 3),
                         round(q1[0], 3), round(q1[1], 3)))
            heads1 = heads2 = 0
    final_greedy = 0 if q1[0] >= q1[1] else 1
    # A best-responding opponent against a deterministic row policy.
    worst_pure = min(PENNIES[final_greedy][b] for b in range(2))
    worst_mixed = min(Fraction(1, 2) * PENNIES[0][b] + Fraction(1, 2) * PENNIES[1][b] for b in range(2))
    return rows, switches, worst_pure, worst_mixed


def tie_break_coordination(game=FORMATION):
    """Both agents know the joint values and pick greedy actions independently."""
    best = [max(game[a][b] for b in range(3)) for a in range(3)]
    best2 = [max(game[a][b] for a in range(3)) for b in range(3)]
    s1 = [a for a in range(3) if best[a] == max(best)]
    s2 = [b for b in range(3) if best2[b] == max(best2)]
    expected = sum(Fraction(game[a][b], len(s1) * len(s2)) for a in s1 for b in s2)
    coordinated = sum(Fraction(1, len(s1) * len(s2)) for a in s1 for b in s2 if game[a][b] == 10)
    return [NAMES[a] for a in s1], expected, coordinated


def action_values(game, partner):
    """Agent 1's expected reward of each own action against a fixed partner mix."""
    return [str(sum(p * game[a][b] for b, p in enumerate(partner))) for a in range(3)]


def coordination_iql(game, seeds=20, steps=5000, alpha=0.1, eps=0.2):
    outcomes = {}
    for seed in range(seeds):
        rng = random.Random(1000 + seed)
        q1, q2 = [0.0] * 3, [0.0] * 3
        for _ in range(steps):
            a1, a2 = act(q1, eps, rng), act(q2, eps, rng)
            r = game[a1][a2]
            q1[a1] += alpha * (r - q1[a1])
            q2[a2] += alpha * (r - q2[a2])
        joint = NAMES[q1.index(max(q1))] + NAMES[q2.index(max(q2))]
        outcomes[joint] = outcomes.get(joint, 0) + 1
    return dict(sorted(outcomes.items()))


if __name__ == '__main__':
    rows, switches, worst_pure, worst_mixed = pennies_iql()
    print('matching pennies, independent Q-learning (seed 0)')
    print('step  p1_heads  p2_heads  E[r|H]  Q1[H]  Q1[T]')
    for row in rows:
        print(*row)
    print('greedy-action switches of agent 1:', switches)
    print('mean length of a greedy run (steps):', round(20000 / (switches + 1), 2))
    print('worst-case payoff of final greedy policy:', worst_pure)
    print('worst-case payoff of the (1/2, 1/2) minimax policy:', worst_mixed)
    s1, expected, coordinated = tie_break_coordination()
    print('FORMATION with shared values: agent-1 greedy set', s1,
          'P(coordinated) =', coordinated, 'expected reward =', expected)
    print('FORMATION, independent learners, 20 seeds:', coordination_iql(FORMATION))
    print('PENALTY, independent learners, 20 seeds:', coordination_iql(PENALTY))
    third, f = Fraction(1, 3), Fraction(1, 15)
    print('PENALTY values vs uniform partner:', action_values(PENALTY, [third] * 3))
    print('PENALTY values vs partner mostly S:', action_values(PENALTY, [f, 1 - 2 * f, f]))
    print('PENALTY values vs partner mostly L:', action_values(PENALTY, [1 - 2 * f, f, f]))
    print('joint actions with 3 actions per agent:', [3 ** n for n in range(1, 7)])
