"""Original finite recovery task: tabular BC and data aggregation. Python 3.11+."""
import json
import random


def expert(state):
    return state[1]  # action 1 flips the lane; lane 0 is desired


def validate(horizon, noise):
    if not isinstance(horizon, int) or horizon < 1 or not 0 <= noise <= 1:
        raise ValueError('Positive integer horizon and noise in [0,1] required')


def fit(data, horizon):
    """Empirical 0-1 risk minimizer; ties/unseen states choose action 0."""
    counts = [[[0, 0] for lane in range(2)] for t in range(horizon)]
    for (t, lane), label in data:
        if not 0 <= t < horizon or lane not in (0, 1) or label not in (0, 1):
            raise ValueError('Invalid labeled state')
        counts[t][lane][label] += 1
    policy = [[int(row[1] > row[0]) for row in step] for step in counts]
    return policy, counts


def collect(policy, episodes, noise, beta, env_rng, mix_rng):
    """Query every visited state; beta changes execution, never the label."""
    horizon = len(policy)
    validate(horizon, noise)
    if not 0 <= beta <= 1 or not isinstance(episodes, int) or episodes < 1:
        raise ValueError('Invalid collection budget or mixture')
    data, trace = [], []
    for episode in range(episodes):
        lane = 0
        for t in range(horizon):
            state = (t, lane)
            label = expert(state)
            intended = label if mix_rng.random() < beta else policy[t][lane]
            flipped = int(env_rng.random() < noise)
            next_lane = lane ^ intended ^ flipped
            data.append((state, label))
            trace.append(dict(episode=episode, state=list(state), label=label,
                              intended=intended, actuator_flip=flipped, next_lane=next_lane))
            lane = next_lane
    return data, trace


def evaluate(policy, noise):
    """Exact forward probabilities, used only for diagnostics, never for fitting."""
    validate(len(policy), noise)
    occupancy = [1.0, 0.0]
    cost = mistakes = 0.0
    for t, actions in enumerate(policy):
        next_occupancy = [0.0, 0.0]
        for lane, mass in enumerate(occupancy):
            if actions[lane] not in (0, 1):
                raise ValueError('Binary action required')
            mistakes += mass * (actions[lane] != expert((t, lane)))
            for flip, chance in ((0, 1 - noise), (1, noise)):
                next_occupancy[lane ^ actions[lane] ^ flip] += mass * chance
        cost += next_occupancy[1]
        occupancy = next_occupancy
    return dict(cost=cost, learner_distribution_error=mistakes / len(policy))


def train(seed=0, horizon=16, noise=.1, rounds=6, episodes_per_round=4):
    validate(horizon, noise)
    if not isinstance(rounds, int) or rounds < 0:
        raise ValueError('Nonnegative round count required')
    zero = [[0, 0] for _ in range(horizon)]
    initial, initial_trace = collect(zero, 2, noise, 1., random.Random(seed), random.Random(seed + 1000))
    bc, initial_counts = fit(initial, horizon)
    data = list(initial)
    more_expert = list(initial)
    dagger = bc
    expert_augmented = bc
    curve, traces = [], []
    env_rng, mix_rng = random.Random(seed + 2000), random.Random(seed + 3000)
    # The comparison uses equal per-round actuator noise streams and equal queries.
    reference_env, reference_mix = random.Random(seed + 2000), random.Random(seed + 4000)
    for i in range(rounds):
        beta = .5 ** i
        fresh, trace = collect(dagger, episodes_per_round, noise, beta, env_rng, mix_rng)
        data.extend(fresh)
        extra, reference_trace = collect(zero, episodes_per_round, noise, 1., reference_env, reference_mix)
        more_expert.extend(extra)
        dagger, counts = fit(data, horizon)
        expert_augmented, _ = fit(more_expert, horizon)
        curve.append(dict(round=i + 1, beta=beta, labels=len(data),
                          dagger=evaluate(dagger, noise), expert_augmented=evaluate(expert_augmented, noise)))
        traces.append(dict(dagger=trace, expert_augmented=reference_trace))
    expert_policy = [[0, 1] for _ in range(horizon)]
    return dict(seed=seed, horizon=horizon, noise=noise,
                bc=evaluate(bc, noise), dagger=evaluate(dagger, noise),
                expert_augmented=evaluate(expert_augmented, noise), expert=evaluate(expert_policy, noise),
                initial_labels=len(initial), final_labels=len(data),
                training_transitions_per_arm=len(data), final_policy=dagger,
                initial_policy=bc, initial_counts=initial_counts,
                known_training_error=sum(dagger[t][lane] != label for (t, lane), label in data) / len(data),
                curve=curve, initial_trace=initial_trace, traces=traces)


def experiment(seed=0):
    return train(seed)


if __name__ == '__main__':
    result = experiment()
    print(json.dumps({k: v for k, v in result.items() if k not in ('initial_trace', 'traces', 'initial_counts')}, indent=2))
