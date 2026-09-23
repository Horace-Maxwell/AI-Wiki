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


def train(seed=0, steps=3000, period=40):
    steps, period = integer(steps, 1), integer(period, 1)
    online = network(seed)
    target = copy_network(online)
    rng = random.Random(seed + 1009)
    initial_policy, initial_return = evaluate(online)
    memory, cursor, updates, state = [], 0, 0, 0
    snapshots = []
    for step in range(steps):
        action = rng.randrange(2) if rng.random() < .25 else int(forward(online, encode([state]))[0].argmax())
        reward, next_state, done = transition(state, action)
        row = (state, action, reward, next_state, done)
        if len(memory) < 64:
            memory.append(row)
        else:
            memory[cursor] = row
        cursor = (cursor + 1) % 64
        state = 0 if done else next_state
        if len(memory) < 16:
            continue
        batch = [memory[rng.randrange(len(memory))] for _ in range(16)]
        s, a, r, ns, d = zip(*batch)
        y = targets(target, r, encode(ns), d)
        loss, gradients = loss_gradient(online, encode(s), a, y)
        for k in online:
            online[k] -= .03 * gradients[k]
        updates += 1
        if updates % period == 0:
            update_target(target, online)
        if (step + 1) % 500 == 0:
            policy, ret = evaluate(online)
            snapshots.append(dict(step=step + 1, updates=updates, minibatch_loss=loss, policy=policy, greedy_return=ret))
    policy, ret = evaluate(online)
    expected = np.array([[.2, .9 ** 3], [.2, .9 ** 2], [.2, .9], [.2, 1.]])
    q = forward(online, encode(range(4)))[0]
    return dict(seed=seed, steps=steps, updates=updates, target_copies=updates // period,
                initial_policy=initial_policy, initial_return=initial_return,
                policy=policy, greedy_return=ret, optimal_return=.9 ** 3,
                max_q_error=float(np.abs(q - expected).max()), q=q.tolist(), checkpoints=snapshots)


def demo():
    runs = [train(seed) for seed in range(8)]
    return dict(model='Original four-state teaching MDP; 1-8-8-2 tanh Q-network',
                exploration=.25, capacity=64, batch_size=16, learning_rate=.03,
                gamma=.9, hard_copy_every_gradient_updates=40, runs=runs,
                mean_return=float(np.mean([x['greedy_return'] for x in runs])),
                maximum_q_error=max(x['max_q_error'] for x in runs))


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
