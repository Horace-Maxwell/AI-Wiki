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


def scalar_trace(values, period=3, tau=.25):
    period = integer(period, 1)
    online = {'value': np.array([0.])}
    hard, soft = copy_network(online), copy_network(online)
    rows = []
    for count, value in enumerate(values, 1):
        if not math.isfinite(value):
            raise ValueError('Finite scalar required')
        # Values stand for online parameters AFTER this gradient update.
        online['value'][0] = value
        hard_before = float(hard['value'][0])
        soft_before = float(soft['value'][0])
        if count % period == 0:
            update_target(hard, online)
        update_target(soft, online, tau)
        rows.append(dict(update=count, online=value, hard_used=hard_before,
                         soft_used=soft_before, hard_next=float(hard['value'][0]),
                         soft_next=float(soft['value'][0])))
    return rows


def demo():
    online = network(4)
    target = copy_network(online)
    x = encode([0, 1, 2, 3])
    a, r, d = [1, 1, 1, 1], [0., 0., 0., 1.], [False, False, False, True]
    nx = encode([1, 2, 3, 0])
    fixed = targets(target, r, nx, d)
    before = forward(online, x)[0]
    loss, g = loss_gradient(online, x, a, fixed)
    for k in online:
        online[k] -= .05 * g[k]
    still_fixed = targets(target, r, nx, d)
    update_target(target, online)
    copied = targets(target, r, nx, d)
    return dict(scalar_trace=scalar_trace([1., 2., 3., 4., 5., 6.]),
                gamma=.9, tau_new_weight=.25, equivalent_rho_old_weight=.75,
                predictions_before=before.tolist(), predictions_after=forward(online, x)[0].tolist(),
                targets_before=fixed.tolist(), targets_after_online_step=still_fixed.tolist(),
                targets_after_copy=copied.tolist(), half_squared_loss_before=loss,
                half_squared_loss_after=loss_gradient(online, x, a, fixed)[0],
                terminal_target=float(copied[-1]))


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
