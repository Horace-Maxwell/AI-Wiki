"""Exact self-play dynamics on a weighted rock-paper-scissors game.

The payoffs are our own synthetic choice; no game engine or learned network is used.
Row payoff A[i][j] for playing i against j; the game is symmetric and zero-sum.
"""
from fractions import Fraction as F
from itertools import combinations
import numpy as np

NAMES = 'RPS'
# Paper beats rock by 1, scissors beat paper by 1, rock beats scissors by 2.
A = [[0, -1, 2], [1, 0, -1], [-2, 1, 0]]


def payoff_vs(x):
    """Expected payoff of each pure action against mixed strategy x."""
    return [sum(A[i][j] * x[j] for j in range(3)) for i in range(3)]


def best_response(x):
    values = payoff_vs(x)
    return values.index(max(values))  # ties go to the lowest index


def exploitability(x):
    """Gain of a best response against x; the game value is 0, so 0 means equilibrium."""
    return max(payoff_vs(x))


def pure(i):
    return [F(int(j == i)) for j in range(3)]


def latest_self(rounds=7):
    """Iterated best response: train only against the most recent policy."""
    current, history = 0, []
    for _ in range(rounds):
        history.append((NAMES[current], str(exploitability(pure(current)))))
        current = best_response(pure(current))
    return history


def fictitious_play(checkpoints=(1, 10, 100, 1000, 10000)):
    """Best-respond to the average of all previous policies (exact fractions)."""
    counts, rows = [1, 0, 0], []
    for t in range(1, max(checkpoints) + 1):
        avg = [F(c, t) for c in counts]
        br = best_response(avg)
        if t in checkpoints:
            rows.append((t, [round(float(p), 4) for p in avg], round(float(exploitability(avg)), 4),
                         NAMES[br], str(exploitability(pure(br)))))
        counts[br] += 1
    return rows


def solve_zero_sum(M):
    """Maximin strategy of a small square zero-sum matrix by support enumeration."""
    M = np.array(M, dtype=float)
    n = M.shape[0]
    best = None
    for k in range(1, n + 1):
        for rows in combinations(range(n), k):
            for cols in combinations(range(n), k):
                sub = M[np.ix_(rows, cols)]
                # Unknowns: k row probabilities and the value v; columns in support pay v.
                lhs = np.vstack([np.hstack([sub.T, -np.ones((k, 1))]),
                                 np.hstack([np.ones((1, k)), np.zeros((1, 1))])])
                rhs = np.concatenate([np.zeros(k), [1.0]])
                try:
                    sol = np.linalg.solve(lhs, rhs)
                except np.linalg.LinAlgError:
                    continue
                x = np.zeros(n)
                x[list(rows)] = sol[:k]
                if (x < -1e-12).any():
                    continue
                v = float((x @ M).min())
                if best is None or v > best[1] + 1e-12:
                    best = (x, v)
    return best


def double_oracle(start=0, rounds=5):
    """PSRO with a Nash meta-solver over pure-strategy populations (double oracle)."""
    population, log = [start], []
    for _ in range(rounds):
        meta = [[A[i][j] for j in population] for i in population]
        x_sub, value = solve_zero_sum(meta)
        mixed = [0.0] * 3
        for weight, i in zip(x_sub, population):
            mixed[i] += float(weight)
        br = best_response(mixed)
        gain = max(payoff_vs(mixed)) + 0.0
        log.append(([NAMES[i] for i in population], [round(p, 4) for p in mixed],
                    round(value, 4) + 0.0, NAMES[br], round(gain, 4) + 0.0))
        if br in population:
            break
        population.append(br)
    return log


if __name__ == '__main__':
    nash = [F(1, 4), F(1, 2), F(1, 4)]
    print('equilibrium (1/4, 1/2, 1/4): payoffs of R, P, S against it =',
          [str(v) for v in payoff_vs(nash)])
    print('uniform (1/3, 1/3, 1/3): exploitability =', str(exploitability([F(1, 3)] * 3)),
          'by', NAMES[best_response([F(1, 3)] * 3)])
    print('latest-self loop (policy, exploitability):', latest_self())
    print('fictitious play (t, average, exploitability of average, latest BR, its exploitability):')
    for row in fictitious_play():
        print(' ', row)
    print('double oracle (population, meta-Nash as full mix, meta value, BR, BR gain):')
    for row in double_oracle():
        print(' ', row)
