"""Original toy distributed constraint problem: ten agents colour the Petersen graph.
Scripted agents only; no learning model, network or LLM is used."""
import random
import statistics

OUTER = [(i, (i + 1) % 5) for i in range(5)]
SPOKES = [(i, i + 5) for i in range(5)]
INNER = [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
EDGES = OUTER + SPOKES + INNER
N, COLOURS = 10, 3
NEIGHBOURS = {i: sorted({b for a, b in EDGES if a == i} | {a for a, b in EDGES if b == i}) for i in range(N)}


def conflicts(state, i, value):
    return sum(state[j] == value for j in NEIGHBOURS[i])


def total_conflicts(state):
    return sum(state[a] == state[b] for a, b in EDGES)


def best_values(state, i):
    scores = [conflicts(state, i, v) for v in range(COLOURS)]
    low = min(scores)
    return [v for v in range(COLOURS) if scores[v] == low]


def synchronous_greedy(max_rounds=50):
    """Every conflicted agent moves at once to its lowest-index best value."""
    state, seen = [0] * N, {}
    for rounds in range(max_rounds):
        if total_conflicts(state) == 0:
            return {'solved': True, 'rounds': rounds}
        key = tuple(state)
        if key in seen:
            return {'solved': False, 'cycle_start': seen[key], 'cycle_length': rounds - seen[key],
                    'conflicts': total_conflicts(state)}
        seen[key] = rounds
        state = [best_values(state, i)[0] if conflicts(state, i, state[i]) else state[i] for i in range(N)]
    return {'solved': False, 'cycle_start': None}


def dsa(p, seed, max_rounds=200):
    """Distributed stochastic search: a conflicted agent moves with probability p."""
    rng = random.Random(seed)
    state, messages = [0] * N, 0
    for rounds in range(max_rounds):
        if total_conflicts(state) == 0:
            return rounds, messages
        new = state[:]
        for i in range(N):
            if conflicts(state, i, state[i]) and rng.random() < p:
                choice = rng.choice(best_values(state, i))
                if choice != state[i]:
                    new[i] = choice
                    messages += len(NEIGHBOURS[i])
        state = new
    return None, messages


def backtracking():
    """Centralised baseline with full information; counts partial assignments tried."""
    assignment, tried = [None] * N, 0

    def extend(i):
        nonlocal tried
        if i == N:
            return True
        for v in range(COLOURS):
            tried += 1
            if all(assignment[j] != v for j in NEIGHBOURS[i] if j < i):
                assignment[i] = v
                if extend(i + 1):
                    return True
        assignment[i] = None
        return False

    return extend(0), tried, assignment[:]


def pair_rounds(p, seed, trials=20000):
    """Two adjacent agents, two colours, both conflicted: rounds until exactly one moves."""
    rng, total = random.Random(seed), 0
    for _ in range(trials):
        rounds = 1
        while (rng.random() < p) == (rng.random() < p):
            rounds += 1
        total += rounds
    return total / trials


if __name__ == '__main__':
    print('edges', len(EDGES), 'degree', sorted({len(v) for v in NEIGHBOURS.values()}))
    print('initial conflicts', total_conflicts([0] * N))
    print('synchronous greedy', synchronous_greedy())
    ok, tried, colouring = backtracking()
    print('central backtracking solved', ok, 'values tried', tried, 'colouring', colouring)
    for p in (0.1, 0.3, 0.5, 0.7, 0.9):
        runs = [dsa(p, seed) for seed in range(300)]
        solved = [r for r, _ in runs if r is not None]
        print(f'DSA p={p}: solved {len(solved)}/300, mean rounds {statistics.mean(solved):.2f}, '
              f'max {max(solved)}, mean messages {statistics.mean(m for _, m in runs):.1f}')
    for p in (0.1, 0.5, 0.9):
        print(f'pair p={p}: simulated {pair_rounds(p, 7):.3f}, formula {1 / (2 * p * (1 - p)):.3f}')
