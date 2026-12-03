"""Original repeated rock-paper-scissors study with scripted competitive agents.
Fixed seeds; no learning library, network or LLM is used."""
import random

ACTIONS = ('R', 'P', 'S')
PAYOFF = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]  # row player's payoff; column player gets the negative


def expected(row_mix, col_mix):
    return sum(row_mix[a] * col_mix[b] * PAYOFF[a][b] for a in range(3) for b in range(3))


def best_response(col_mix):
    values = [sum(col_mix[b] * PAYOFF[a][b] for b in range(3)) for a in range(3)]
    return values.index(max(values)), max(values)


def exploitability(row_mix, col_mix):
    """Sum of both players' best-response gains; zero exactly at an equilibrium of this game."""
    row_gain = best_response(col_mix)[1]
    col_gain = max(-sum(row_mix[a] * PAYOFF[a][b] for a in range(3)) for b in range(3))
    return row_gain + col_gain


class FictitiousPlay:
    """Best response to the empirical frequency of the opponent's past actions."""

    def __init__(self, prior=(1.0, 1.0, 1.0)):
        self.counts = list(prior)

    def act(self):
        total = sum(self.counts)
        return best_response([c / total for c in self.counts])[0]

    def observe(self, opponent_action):
        self.counts[opponent_action] += 1


def biased(rng, weights=(0.5, 0.3, 0.2)):
    return rng.choices(range(3), weights=weights)[0]


def play(rounds, seed):
    rng = random.Random(seed)
    results = {}
    learner, total = FictitiousPlay(), 0
    for _ in range(rounds):
        a, b = learner.act(), biased(rng)
        total += PAYOFF[a][b]
        learner.observe(b)
    results['fp_vs_biased'] = total / rounds
    total = sum(PAYOFF[rng.randrange(3)][biased(rng)] for _ in range(rounds))
    results['uniform_vs_biased'] = total / rounds
    # The counter-agent knows the fictitious-play rule, predicts its next action and beats it.
    learner, total = FictitiousPlay(), 0
    for _ in range(rounds):
        a = learner.act()
        b = (a + 1) % 3
        total += PAYOFF[a][b]
        learner.observe(b)
    results['fp_vs_counter'] = total / rounds
    total = 0
    for _ in range(rounds):
        a = rng.randrange(3)
        guess = FictitiousPlay().act()  # the counter cannot predict an unrevealed random draw
        total += PAYOFF[a][(guess + 1) % 3]
    results['uniform_vs_counter'] = total / rounds
    return results


def self_play(checkpoints):
    one, two = FictitiousPlay((1.0, 0.0, 0.0)), FictitiousPlay((0.0, 1.0, 0.0))
    freq_one, freq_two, total, rows = [0, 0, 0], [0, 0, 0], 0, []
    for t in range(1, max(checkpoints) + 1):
        a, b = one.act(), two.act()
        total += PAYOFF[a][b]
        one.observe(b)
        two.observe(a)
        freq_one[a] += 1
        freq_two[b] += 1
        if t in checkpoints:
            x, y = [c / t for c in freq_one], [c / t for c in freq_two]
            rows.append((t, [round(v, 4) for v in x], round(exploitability(x, y), 4), round(total / t, 4)))
    return rows


if __name__ == '__main__':
    target = (0.5, 0.3, 0.2)
    action, value = best_response(target)
    print('best response to biased opponent', ACTIONS[action], 'expected payoff', round(value, 4))
    print('uniform against anyone', round(expected((1 / 3,) * 3, target), 4))
    for name, mix in (('pure Paper', (0, 1, 0)), ('biased mix', target), ('uniform', (1 / 3,) * 3)):
        print('worst-case payoff of', name, round(min(expected(mix, [int(b == j) for j in range(3)]) for b in range(3)), 4))
    for seed in (0, 1, 2):
        print('seed', seed, {k: round(v, 4) for k, v in play(5000, seed).items()})
    for row in self_play({10, 100, 1000, 10000, 100000}):
        print('self-play t=%d freq1=%s exploitability=%s mean_payoff_1=%s' % row)
