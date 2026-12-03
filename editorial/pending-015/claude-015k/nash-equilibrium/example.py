"""Exact support enumeration for small bimatrix games (stdlib only, synthetic games)."""
from fractions import Fraction as F
from itertools import combinations


def solve(matrix, rhs):
    """Gaussian elimination over fractions; returns None if the square system is singular."""
    n = len(matrix)
    m = [[F(v) for v in row] + [F(b)] for row, b in zip(matrix, rhs)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if m[r][col] != 0), None)
        if pivot is None:
            return None
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(n):
            if r != col and m[r][col] != 0:
                factor = m[r][col] / m[col][col]
                m[r] = [a - factor * b for a, b in zip(m[r], m[col])]
    return [m[i][n] / m[i][i] for i in range(n)]


def opponent_mix(payoff, own_support, other_support):
    """Mix over other_support that makes every action in own_support equally good.

    payoff[i][j] is the payoff of the player choosing i when the opponent chooses j.
    Unknowns: probabilities on other_support, then the common value.
    """
    k = len(other_support)
    rows = [[payoff[i][j] for j in other_support] + [-1] for i in own_support]
    rows.append([1] * k + [0])
    rhs = [0] * len(own_support) + [1]
    sol = solve(rows, rhs)
    if sol is None:
        return None
    return sol[:k], sol[k]


def transpose(m):
    return [list(col) for col in zip(*m)]


def regret(A, B, x, y):
    """Largest gain any player gets from a pure deviation (0 means Nash equilibrium)."""
    row_vals = [sum(A[i][j] * y[j] for j in range(len(y))) for i in range(len(x))]
    col_vals = [sum(B[i][j] * x[i] for i in range(len(x))) for j in range(len(y))]
    current_row = sum(x[i] * row_vals[i] for i in range(len(x)))
    current_col = sum(y[j] * col_vals[j] for j in range(len(y)))
    return max(max(row_vals) - current_row, max(col_vals) - current_col)


def support_enumeration(A, B):
    A = [[F(v) for v in row] for row in A]
    B = [[F(v) for v in row] for row in B]
    m, n = len(A), len(A[0])
    Bt = transpose(B)
    found, stats = [], {'support_pairs': 0, 'singular_systems': 0}
    for k in range(1, min(m, n) + 1):
        for S1 in combinations(range(m), k):
            for S2 in combinations(range(n), k):
                stats['support_pairs'] += 1
                ys = opponent_mix(A, S1, S2)    # column mix making the row player indifferent on S1
                xs = opponent_mix(Bt, S2, S1)   # row mix making the column player indifferent on S2
                if ys is None or xs is None:
                    stats['singular_systems'] += 1
                    continue
                (yS, u), (xS, v) = ys, xs
                if min(yS) <= 0 or min(xS) <= 0:
                    continue
                y = [F(0)] * n
                x = [F(0)] * m
                for j, p in zip(S2, yS):
                    y[j] = p
                for i, p in zip(S1, xS):
                    x[i] = p
                if regret(A, B, x, y) == 0:
                    found.append((x, y, u, v))
    return found, stats


def show(name, A, B, labels_row, labels_col):
    found, stats = support_enumeration(A, B)
    print(name, '| support pairs checked:', stats['support_pairs'],
          '| singular systems:', stats['singular_systems'], '| equilibria found:', len(found))
    for x, y, u, v in found:
        xs = ', '.join(f'{a}={p}' for a, p in zip(labels_row, x) if p)
        ys = ', '.join(f'{a}={p}' for a, p in zip(labels_col, y) if p)
        print(f'  row[{xs}] col[{ys}] payoffs ({u}, {v})')
    return found


chicken_A = [[3, 1], [4, 0]]
chicken_B = [[3, 4], [1, 0]]
show('Chicken (Swerve/Straight)', chicken_A, chicken_B, 'SW ST'.split(), 'SW ST'.split())

I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
show('3x3 identity coordination', I3, I3, 'abc', 'abc')

cyc_A = [[0, -1, 3], [1, 0, -1], [-1, 2, 0]]
cyc_B = [[0, 2, -1], [-1, 0, 3], [1, -2, 0]]
show('3x3 cyclic general-sum', cyc_A, cyc_B, 'RPS', 'RPS')
cyc_B2 = [[1, 3, 0], [0, 1, 3], [3, 0, 1]]
show('Same row payoffs, new column payoffs', cyc_A, cyc_B2, 'RPS', 'RPS')

deg_A = [[1, 1], [0, 0]]
deg_B = [[0, 0], [1, 0]]
show('Degenerate game (row T strictly dominant, column indifferent)', deg_A, deg_B, 'TB', 'LR')
for y_left in (F(1, 4), F(1, 2), F(3, 4)):
    r = regret([[F(v) for v in row] for row in deg_A], [[F(v) for v in row] for row in deg_B],
               [F(1), F(0)], [y_left, 1 - y_left])
    print(f'  check (T, L={y_left}): max deviation gain = {r}')

show('Perturbed degenerate game (column payoff R gets +1/1000 against T)',
     deg_A, [[0, F(1, 1000)], [1, 0]], 'TB', 'LR')
