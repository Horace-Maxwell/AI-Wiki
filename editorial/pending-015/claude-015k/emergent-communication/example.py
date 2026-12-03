"""Original Lewis-style signaling game with reinforcement urns.
Deterministic seeds, synthetic states, no neural network and no language model."""
import json
import math
import random


def draw(weights, rng):
    x = rng.random() * sum(weights)
    for index, w in enumerate(weights):
        x -= w
        if x < 0:
            return index
    return len(weights) - 1


def normalize(rows):
    return [[w / sum(row) for w in row] for row in rows]


def success(sender, receiver):
    """Exact expected success with uniform states: sum_s pi(s) sum_m sigma(m|s) rho(s|m)."""
    n = len(sender)
    return sum(sender[s][m] * receiver[m][s] for s in range(n) for m in range(len(receiver))) / n


def mutual_information(sender):
    """I(S;M) in bits for uniform states and sender policy sigma(m|s)."""
    n, k = len(sender), len(sender[0])
    pm = [sum(sender[s][m] for s in range(n)) / n for m in range(k)]
    return sum(sender[s][m] / n * math.log2(sender[s][m] / pm[m])
               for s in range(n) for m in range(k) if sender[s][m] > 0)


def play(n_states, n_signals, rounds, seed, reward=1.0):
    rng = random.Random(seed)
    send = [[1.0] * n_signals for _ in range(n_states)]
    act = [[1.0] * n_states for _ in range(n_signals)]
    for _ in range(rounds):
        state = rng.randrange(n_states)
        signal = draw(send[state], rng)
        guess = draw(act[signal], rng)
        if guess == state:
            send[state][signal] += reward
            act[signal][guess] += reward
    sigma, rho = normalize(send), normalize(act)
    code = tuple(max(range(n_signals), key=lambda m: sigma[s][m]) for s in range(n_states))
    return dict(success=success(sigma, rho), info_bits=mutual_information(sigma), code=code)


def summarize(n_states, n_signals, seeds=30, rounds=3000):
    runs = [play(n_states, n_signals, rounds, seed) for seed in range(seeds)]
    near = [r for r in runs if r['success'] > 0.95]
    return dict(states=n_states, signals=n_signals, seeds=seeds, rounds=rounds,
                mean_success=round(sum(r['success'] for r in runs) / seeds, 4),
                min_success=round(min(r['success'] for r in runs), 4),
                runs_above_0_95=len(near),
                distinct_majority_codes=len({r['code'] for r in runs}),
                distinct_one_to_one_codes=len({r['code'] for r in runs
                                               if len(set(r['code'])) == n_states}),
                mean_info_bits=round(sum(r['info_bits'] for r in runs) / seeds, 4),
                max_info_bits=round(math.log2(min(n_states, n_signals)), 4))


if __name__ == '__main__':
    pooling_sender = [[1, 0, 0], [1, 0, 0], [0, 1, 0]]
    pooling_receiver = [[.5, .5, 0], [0, 0, 1], [1 / 3, 1 / 3, 1 / 3]]
    permuted = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
    permuted_receiver = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]
    print(json.dumps(dict(
        no_signal_baseline_3=round(1 / 3, 4),
        partial_pooling_example=dict(success=round(success(pooling_sender, pooling_receiver), 4),
                                     info_bits=round(mutual_information(pooling_sender), 4)),
        permuted_signaling_system=dict(success=success(permuted, permuted_receiver),
                                       info_bits=round(mutual_information(permuted), 4)),
        learned=[summarize(2, 2), summarize(3, 3), summarize(4, 4), summarize(3, 2)],
        longer_training_3x3=summarize(3, 3, rounds=12000),
    ), indent=2))
