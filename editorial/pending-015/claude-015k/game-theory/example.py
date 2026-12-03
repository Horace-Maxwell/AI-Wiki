"""Exact normal-form analysis of small synthetic two-player games (stdlib only)."""
from fractions import Fraction as F
from itertools import product


def game(rows, cols, cells):
    """cells[r][c] = (row payoff, column payoff); stored as exact fractions."""
    return {'rows': rows, 'cols': cols,
            'u': [[(F(a), F(b)) for a, b in line] for line in cells]}


def payoff(g, r, c, player):
    return g['u'][r][c][player]


def pure_nash(g):
    found = []
    for r, c in product(range(len(g['rows'])), range(len(g['cols']))):
        row_ok = all(payoff(g, r, c, 0) >= payoff(g, k, c, 0) for k in range(len(g['rows'])))
        col_ok = all(payoff(g, r, c, 1) >= payoff(g, r, k, 1) for k in range(len(g['cols'])))
        if row_ok and col_ok:
            found.append((g['rows'][r], g['cols'][c]))
    return found


def pareto_optimal(g):
    cells = [(r, c) for r in range(len(g['rows'])) for c in range(len(g['cols']))]
    def dominates(a, b):
        ua, ub = g['u'][a[0]][a[1]], g['u'][b[0]][b[1]]
        return all(x >= y for x, y in zip(ua, ub)) and any(x > y for x, y in zip(ua, ub))
    return [(g['rows'][r], g['cols'][c]) for r, c in cells
            if not any(dominates(o, (r, c)) for o in cells)]


def iterated_strict_dominance(g):
    """Remove actions strictly dominated by another PURE action, until none remain."""
    rows, cols, log = list(range(len(g['rows']))), list(range(len(g['cols']))), []
    changed = True
    while changed:
        changed = False
        for r in list(rows):
            if any(all(payoff(g, k, c, 0) > payoff(g, r, c, 0) for c in cols) for k in rows if k != r):
                rows.remove(r); log.append('row ' + g['rows'][r]); changed = True
        for c in list(cols):
            if any(all(payoff(g, r, k, 1) > payoff(g, r, c, 1) for r in rows) for k in cols if k != c):
                cols.remove(c); log.append('col ' + g['cols'][c]); changed = True
    return log, [g['rows'][r] for r in rows], [g['cols'][c] for c in cols]


def mixed_dominated(g, target, weights):
    """Does the row mixture `weights` strictly beat row `target` against every column?"""
    gaps = [sum(w * payoff(g, k, c, 0) for k, w in weights.items()) - payoff(g, target, c, 0)
            for c in range(len(g['cols']))]
    return all(x > 0 for x in gaps), gaps


def row_maxmin_2x2(g):
    """Exact maxmin for a row player with two actions: check endpoints and the crossing."""
    def worst(p):
        return min(p * payoff(g, 0, c, 0) + (1 - p) * payoff(g, 1, c, 0) for c in range(len(g['cols'])))
    candidates = {F(0), F(1)}
    cols = range(len(g['cols']))
    for c1 in cols:
        for c2 in cols:
            a = payoff(g, 0, c1, 0) - payoff(g, 1, c1, 0) - payoff(g, 0, c2, 0) + payoff(g, 1, c2, 0)
            if a != 0:
                p = (payoff(g, 1, c2, 0) - payoff(g, 1, c1, 0)) / a
                if 0 <= p <= 1:
                    candidates.add(p)
    best = max(candidates, key=lambda p: (worst(p), -p))
    return best, worst(best)


def mixed_2x2_interior(g):
    """Interior mixed equilibrium of a 2x2 game from indifference, if it exists."""
    (a, b), (c, d) = [[payoff(g, r, k, 0) for k in range(2)] for r in range(2)]
    (e, f), (h, i) = [[payoff(g, r, k, 1) for k in range(2)] for r in range(2)]
    if a - b - c + d == 0 or e - f - h + i == 0:
        return None
    q = (d - b) / (a - b - c + d)   # column prob. of first column, makes row indifferent
    p = (i - h) / (e - f - h + i)   # row prob. of first row, makes column indifferent
    if not (0 < p < 1 and 0 < q < 1):
        return None
    row_value = q * a + (1 - q) * b
    col_value = p * e + (1 - p) * h
    return p, q, row_value, col_value


def fmt(x):
    return str(x) if isinstance(x, F) else x


pd = game(['C', 'D'], ['C', 'D'], [[(3, 3), (0, 5)], [(5, 0), (1, 1)]])
bos = game(['X', 'Y'], ['X', 'Y'], [[(3, 2), (0, 0)], [(0, 0), (2, 3)]])
pennies = game(['H', 'T'], ['H', 'T'], [[(1, -1), (-1, 1)], [(-1, 1), (1, -1)]])
chain = game(['T', 'M', 'B'], ['L', 'C', 'R'],
             [[(4, 3), (5, 1), (6, 2)], [(2, 1), (8, 4), (3, 6)], [(3, 0), (9, 6), (2, 8)]])
hidden = game(['T', 'M', 'B'], ['L', 'R'], [[(3, 0), (0, 0)], [(1, 0), (1, 0)], [(0, 0), (3, 0)]])

print('Prisoner-dilemma-shaped game')
print('  dominance log:', iterated_strict_dominance(pd)[0])
print('  pure NE:', pure_nash(pd))
print('  Pareto-optimal pure profiles:', pareto_optimal(pd))
print('Coordination game with conflict (X/Y)')
print('  pure NE:', pure_nash(bos))
p, q, vr, vc = mixed_2x2_interior(bos)
print('  mixed NE: row plays X w.p.', p, '; column plays X w.p.', q, '; payoffs', vr, vc)
print('  row maxmin (prob. of X, value):', tuple(map(fmt, row_maxmin_2x2(bos))))
scaled = game(['X', 'Y'], ['X', 'Y'], [[(30, 2), (0, 0)], [(0, 0), (20, 3)]])
print('  row payoffs x10 -> pure NE:', pure_nash(scaled))
for name, g in (('original', bos), ('scaled', scaled)):
    sums = {(g['rows'][r], g['cols'][c]): sum(g['u'][r][c]) for r in range(2) for c in range(2)}
    top = max(sums.values())
    print('  utility-sum maximizers (' + name + '):', [k for k, v in sums.items() if v == top], 'sum', top)
print('Matching pennies')
print('  pure NE:', pure_nash(pennies))
print('  mixed NE:', tuple(map(fmt, mixed_2x2_interior(pennies))))
print('  row maxmin (prob. of H, value):', tuple(map(fmt, row_maxmin_2x2(pennies))))
print('3x3 chain of strict dominance')
log, rows_left, cols_left = iterated_strict_dominance(chain)
print('  removal order:', log, '-> survivors', rows_left, cols_left)
print('  pure NE:', pure_nash(chain))
print('Pure-only elimination misses mixed domination')
print('  pure-action elimination log:', iterated_strict_dominance(hidden)[0])
ok, gaps = mixed_dominated(hidden, 1, {0: F(1, 2), 2: F(1, 2)})
print('  M strictly dominated by 1/2 T + 1/2 B:', ok, 'gaps', [str(x) for x in gaps])
