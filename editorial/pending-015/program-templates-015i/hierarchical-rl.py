"""Original stochastic corridor: exact and sampled semi-Markov option models."""
import json
import random
import numpy as np

GAMMA = .9
OPTIONS = {
    'left': (tuple(range(6)), True, (0.,) * 6),
    'right': (tuple(range(6)), True, (1.,) * 6),
    'to_mid': ((0, 1, 2), False, (1.,) * 6),
    'to_goal': ((3, 4, 5), False, (1.,) * 6),
    'detour': (tuple(range(6)), False, (1., 1., .25, 1., 1., 1.)),
}


def transition(state, action):
    if state not in range(6) or action not in (0, 1):
        raise ValueError('Nonterminal state and binary action required')
    nxt = min(6, state + 1) if action else max(0, state - 1)
    return [(nxt, .8), (state, .2)]


def option_parameters(name):
    initiation, single, right_probability = OPTIONS[name]
    if not initiation or not set(initiation) <= set(range(6)) or len(right_probability) != 6:
        raise ValueError('Invalid initiation or policy')
    if any(not 0 <= p <= 1 for p in right_probability):
        raise ValueError('Invalid intra-option probability')
    beta = np.array([float(single or s not in initiation) for s in range(7)])
    return initiation, right_probability, beta


def exact_model(name, gamma=GAMMA):
    if not 0 <= gamma < 1:
        raise ValueError('Discount must be in [0,1)')
    initiation, right, beta = option_parameters(name)
    p = np.zeros((6, 7))
    for s in range(6):
        for action, pa in enumerate((1 - right[s], right[s])):
            for nxt, chance in transition(s, action):p[s, nxt] += pa * chance
    continuation = p[:, :6] * (1 - beta[:6])
    exit_kernel = p * beta
    if max(abs(np.linalg.eigvals(continuation))) >= 1 - 1e-12:
        raise ValueError('This option can fail to terminate')
    reward = p @ np.array([-.02] * 6 + [1.])
    discounted = np.eye(6) - gamma * continuation
    return dict(initiation=initiation,
                reward=np.linalg.solve(discounted, reward),
                kernel=np.linalg.solve(discounted, gamma * exit_kernel),
                exit=np.linalg.solve(np.eye(6) - continuation, exit_kernel),
                duration=np.linalg.solve(np.eye(6) - continuation, np.ones(6)))


def rollout(name, start, rng, gamma=GAMMA):
    initiation, right, beta = option_parameters(name)
    if start not in initiation or not 0 <= gamma < 1:
        raise ValueError('Option unavailable or invalid discount')
    state, total = start, 0.
    for duration in range(1, 10001):
        action = int(rng.random() < right[state])
        outcomes = transition(state, action)
        nxt = outcomes[0][0] if rng.random() < .8 else state
        total += gamma ** (duration - 1) * (1. if nxt == 6 else -.02)
        state = nxt
        if beta[state] == 1:return total, gamma ** duration, state, duration
    raise RuntimeError('Guard reached; never silently treat timeout as termination')


def sample_model(name, samples, rng):
    if not isinstance(samples, int) or samples < 1:raise ValueError('Positive samples required')
    initiation, _, _ = option_parameters(name)
    reward, kernel = np.zeros(6), np.zeros((6, 7))
    duration, steps = np.zeros(6), 0
    for s in initiation:
        for _ in range(samples):
            r, discount, end, elapsed = rollout(name, s, rng)
            reward[s] += r / samples;kernel[s, end] += discount / samples
            duration[s] += elapsed / samples;steps += elapsed
    return dict(initiation=initiation, reward=reward, kernel=kernel,
                duration=duration, real_steps=steps, option_runs=samples * len(initiation))


def plan(models, tolerance=1e-12):
    values = np.zeros(7)
    for sweeps in range(1, 10001):
        updated = np.zeros(7);policy = []
        for s in range(6):
            candidates = [(m['reward'][s] + m['kernel'][s] @ values, name)
                          for name, m in models.items() if s in m['initiation']]
            if not candidates:raise ValueError('State has no available option')
            value, name = max(candidates, key=lambda pair: pair[0])
            updated[s] = value;policy.append(name)
        if np.max(np.abs(updated - values)) < tolerance:return updated, policy, sweeps
        values = updated
    raise RuntimeError('Value iteration did not converge')


def evaluate(policy, models):
    rewards = np.array([models[o]['reward'][s] for s, o in enumerate(policy)])
    kernel = np.array([models[o]['kernel'][s, :6] for s, o in enumerate(policy)])
    exits = np.array([models[o]['exit'][s, :6] for s, o in enumerate(policy)])
    duration = np.array([models[o]['duration'][s] for s, o in enumerate(policy)])
    values = np.linalg.solve(np.eye(6) - kernel, rewards)
    if max(abs(np.linalg.eigvals(exits))) >= 1 - 1e-12:
        return dict(value=float(values[0]),expected_steps=None,expected_decisions=None)
    steps = np.linalg.solve(np.eye(6) - exits, duration)
    decisions = np.linalg.solve(np.eye(6) - exits, np.ones(6))
    return dict(value=float(values[0]),expected_steps=float(steps[0]),expected_decisions=float(decisions[0]))


def experiment(seed=0, samples=32):
    exact = {o: exact_model(o) for o in OPTIONS}
    variants = {'primitive': ['left','right'], 'segments': ['to_mid','to_goal'],
                'augmented': ['left','right','to_mid','to_goal'], 'restricted': ['detour']}
    comparisons = {}
    for name, names in variants.items():
        model = {o:exact[o] for o in names};values, policy, sweeps = plan(model)
        comparisons[name] = dict(evaluate(policy, exact),policy=policy,sweeps=sweeps)
    rng = random.Random(seed)
    learned = {o:sample_model(o, samples, rng) for o in variants['augmented']}
    predicted, policy, sweeps = plan(learned)
    return dict(seed=seed,samples_per_option_start=samples,exact=comparisons,
                learned=dict(evaluate(policy,exact),predicted=float(predicted[0]),policy=policy,sweeps=sweeps),
                real_steps=sum(m['real_steps'] for m in learned.values()),
                option_runs=sum(m['option_runs'] for m in learned.values()),
                segment_duration=float(exact['to_mid']['duration'][0]),
                segment_discount=float(exact['to_mid']['kernel'][0].sum()),
                discount_at_mean_duration=float(GAMMA ** exact['to_mid']['duration'][0]))


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))
