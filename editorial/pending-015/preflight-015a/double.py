"""Original NumPy teaching network, not an Atari reproduction."""
import math
import random
import numpy as np


def integer(value, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < minimum:
        raise ValueError('Expected an integer within the documented range')
    return int(value)


def network(seed=0):
    rng = np.random.default_rng(integer(seed))
    return {name: value for name, value in [
        ('w1', rng.normal(0, .5, (1, 8))), ('b1', np.zeros(8)),
        ('w2', rng.normal(0, .3, (8, 8))), ('b2', np.zeros(8)),
        ('w3', rng.normal(0, .3, (8, 2))), ('b3', np.zeros(2))]}


def forward(p, x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or x.shape[1] != 1 or not np.isfinite(x).all():
        raise ValueError('Expected finite input with shape (batch, 1)')
    h1 = np.tanh(x @ p['w1'] + p['b1'])
    h2 = np.tanh(h1 @ p['w2'] + p['b2'])
    return h2 @ p['w3'] + p['b3'], (x, h1, h2)


def loss_gradient(p, x, actions, targets):
    q, (x, h1, h2) = forward(p, x)
    a = np.asarray(actions)
    y = np.asarray(targets, dtype=float)
    n = len(x)
    if not n or a.shape != (n,) or a.dtype.kind not in 'iu' or np.any((a < 0) | (a >= 2)):
        raise ValueError('One integer action 0 or 1 is required per row')
    if y.shape != (n,) or not np.isfinite(y).all():
        raise ValueError('One finite fixed target is required per row')
    error = q[np.arange(n), a] - y
    dq = np.zeros_like(q)
    dq[np.arange(n), a] = error / n
    d2 = (dq @ p['w3'].T) * (1 - h2 * h2)
    d1 = (d2 @ p['w2'].T) * (1 - h1 * h1)
    g = {'w1': x.T @ d1, 'b1': d1.sum(0), 'w2': h1.T @ d2,
         'b2': d2.sum(0), 'w3': h2.T @ dq, 'b3': dq.sum(0)}
    return float(.5 * np.mean(error * error)), g


def copy_network(p):
    return {k: v.copy() for k, v in p.items()}


def update_target(target, online, tau=1.):
    # tau weights the NEW online parameters; Spinning Up's rho = 1 - tau.
    if not math.isfinite(tau) or not 0 <= tau <= 1 or target.keys() != online.keys():
        raise ValueError('Invalid target update')
    for k in target:
        if target[k].shape != online[k].shape or np.shares_memory(target[k], online[k]):
            raise ValueError('Target must be a separate, shape-compatible network')
    for k in target:
        target[k][...] = (1 - tau) * target[k] + tau * online[k]


def targets(target, rewards, next_x, terminated, gamma=.9):
    r = np.asarray(rewards, dtype=float)
    x = np.asarray(next_x, dtype=float)
    done = np.asarray(terminated)
    if not math.isfinite(gamma) or not 0 <= gamma <= 1:
        raise ValueError('Discount must be in [0, 1]')
    if r.ndim != 1 or x.shape != (len(r), 1) or done.shape != r.shape or done.dtype.kind != 'b':
        raise ValueError('Mismatched batch or non-boolean terminal flags')
    if not np.isfinite(r).all():
        raise ValueError('Finite rewards required')
    y = r.copy()
    live = ~done
    # Do not evaluate a terminal placeholder (which may be NaN).
    if live.any():
        y[live] += gamma * forward(target, x[live])[0].max(axis=1)
    return y


def transition(state, action):
    s, a = integer(state), integer(action)
    if s > 3 or a > 1:
        raise ValueError('Four states and two actions only')
    if a == 0:
        return .2, 0, True
    return (1., 0, True) if s == 3 else (0., s + 1, False)


def encode(states):
    return (np.asarray(states, dtype=float).reshape(-1, 1) - 1.5) / 1.5


def evaluate(p, gamma=.9):
    policy = forward(p, encode(range(4)))[0].argmax(axis=1).tolist()
    state, discount, total = 0, 1., 0.
    for _ in range(4):
        reward, state, done = transition(state, policy[state])
        total += discount * reward
        if done:
            return policy, total
        discount *= gamma
    raise AssertionError('This acyclic environment ends within four steps')

from fractions import Fraction
import itertools


def double_targets(online, target, rewards, next_x, terminated, gamma=.9):
    r = np.asarray(rewards, dtype=float)
    x = np.asarray(next_x, dtype=float)
    done = np.asarray(terminated)
    if not math.isfinite(gamma) or not 0 <= gamma <= 1:
        raise ValueError('Discount must be in [0, 1]')
    if r.ndim != 1 or x.shape != (len(r), 1) or done.shape != r.shape or done.dtype.kind != 'b':
        raise ValueError('Mismatched batch or non-boolean terminal flags')
    if not np.isfinite(r).all():
        raise ValueError('Finite rewards required')
    y = r.copy()
    live = ~done
    if live.any():
        chosen = forward(online, x[live])[0].argmax(axis=1)
        evaluated = forward(target, x[live])[0]
        y[live] += gamma * evaluated[np.arange(live.sum()), chosen]
    return y


def noise_example(means):
    means = list(map(Fraction, means))
    rows = []
    for errors in itertools.product([-1, 1], repeat=4):
        a = [means[i] + errors[i] for i in range(2)]
        b = [means[i] + errors[i + 2] for i in range(2)]
        selected = max(range(2), key=lambda i: a[i])
        rows.append((max(a), b[selected], a[selected]))
    average = [sum(row[j] for row in rows) / len(rows) for j in range(3)]
    return dict(true_means=list(map(float, means)), true_max=float(max(means)),
                single_mean=float(average[0]), independent_double_mean=float(average[1]),
                identical_estimators_mean=float(average[2]),
                exact_averages=list(map(str, average)), cases=len(rows))


def train(seed=0, steps=3000, mode='double'):
    steps = integer(steps, 1)
    if mode not in ('double', 'dqn'):
        raise ValueError('Choose double or dqn')
    online = network(seed)
    target = copy_network(online)
    rng = random.Random(seed + 1009)
    memory, cursor, updates, state = [], 0, 0, 0
    for _ in range(steps):
        action = rng.randrange(2) if rng.random() < .25 else int(forward(online, encode([state]))[0].argmax())
        reward, ns, done = transition(state, action)
        row = (state, action, reward, ns, done)
        if len(memory) < 64:
            memory.append(row)
        else:
            memory[cursor] = row
        cursor = (cursor + 1) % 64
        state = 0 if done else ns
        if len(memory) < 16:
            continue
        batch = [memory[rng.randrange(len(memory))] for _ in range(16)]
        s, a, r, ns, done = zip(*batch)
        y = double_targets(online, target, r, encode(ns), done) if mode == 'double' else targets(target, r, encode(ns), done)
        _, g = loss_gradient(online, encode(s), a, y)
        for k in online:
            online[k] -= .03 * g[k]
        updates += 1
        if updates % 40 == 0:
            update_target(target, online)
    policy, ret = evaluate(online)
    q = forward(online, encode(range(4)))[0]
    exact = np.array([[.2, .729], [.2, .81], [.2, .9], [.2, 1.]])
    return dict(seed=seed, mode=mode, steps=steps, updates=updates, policy=policy,
                greedy_return=ret, max_q_error=float(np.abs(q - exact).max()))


def demo():
    a, b = network(0), network(1)
    for p in [a, b]:
        for value in p.values():
            value[...] = 0.
    a['b3'][:] = [5., 4.]
    b['b3'][:] = [1., 3.]
    comparisons = {mode: [train(seed, mode=mode) for seed in range(8)] for mode in ['dqn', 'double']}
    return dict(equal_means=noise_example([0, 0]), unequal_means=noise_example([0, Fraction(1, 2)]),
                online_values=[5., 4.], target_values=[1., 3.],
                hand_double=double_targets(a, b, [2., 2.], [[0.], [np.nan]], [False, True]).tolist(),
                hand_dqn=targets(b, [2., 2.], [[0.], [np.nan]], [False, True]).tolist(),
                comparisons=comparisons,
                mean_returns={mode: float(np.mean([row['greedy_return'] for row in runs])) for mode, runs in comparisons.items()},
                scope='Exact estimator enumeration and original four-state NumPy control; not an Atari comparison or general bias theorem.')


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
