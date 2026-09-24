"""Original two-head nonlinear value representation; supervised architecture probe."""
import numpy as np


def network(seed=0, actions=3):
    if isinstance(actions, bool) or not isinstance(actions, int) or actions < 1:
        raise ValueError('Positive integer action count required')
    rng = np.random.default_rng(seed)
    return dict(w=rng.normal(0, .3, (2, 6)), b=np.zeros(6),
                wv=rng.normal(0, .3, (6, 1)), bv=np.zeros(1),
                wa=rng.normal(0, .3, (6, actions)), ba=np.zeros(actions))


def forward(p, x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or x.shape[1] != 2 or not np.isfinite(x).all():
        raise ValueError('Finite (batch,2) inputs required')
    h = np.tanh(x @ p['w'] + p['b'])
    v, raw = h @ p['wv'] + p['bv'], h @ p['wa'] + p['ba']
    centered = raw - raw.mean(axis=1, keepdims=True)
    return v + centered, (x, h, v, raw, centered)


def loss_gradient(p, x, actions, targets):
    q, (x, h, v, raw, centered) = forward(p, x)
    a, y = np.asarray(actions), np.asarray(targets, dtype=float)
    n = len(x)
    if not n or a.shape != (n,) or a.dtype.kind not in 'iu' or np.any((a < 0) | (a >= q.shape[1])):
        raise ValueError('Valid integer action per row required')
    if y.shape != (n,) or not np.isfinite(y).all():
        raise ValueError('Finite fixed target per row required')
    error = q[np.arange(n), a] - y
    dq = np.zeros_like(q)
    dq[np.arange(n), a] = error / n
    dv = dq.sum(axis=1, keepdims=True)
    da = dq - dq.mean(axis=1, keepdims=True)
    dh = (dv @ p['wv'].T + da @ p['wa'].T) * (1 - h * h)
    g = dict(w=x.T @ dh, b=dh.sum(0), wv=h.T @ dv, bv=dv.sum(0), wa=h.T @ da, ba=da.sum(0))
    return float(.5 * np.mean(error * error)), g


def demo():
    p = network(0)
    states = np.array([[-1., 0.], [0., 1.], [1., 0.]])
    expected = np.array([[2., 2., 2.], [1., 3., 1.], [0., 0., 4.]])
    x, a, y = np.repeat(states, 3, axis=0), np.tile(np.arange(3), 3), expected.ravel()
    initial = loss_gradient(p, x, a, y)[0]
    for _ in range(1200):
        _, g = loss_gradient(p, x, a, y)
        for k in p:
            p[k] -= .05 * g[k]
    q, (_, _, v, raw, centered) = forward(p, states)
    shifted = {k: value.copy() for k, value in p.items()}
    shifted['ba'] += 7.
    shifted_q = forward(shifted, states)[0]
    return dict(states=states.tolist(), fixed_targets=expected.tolist(), predictions=q.tolist(),
                value_head=v.ravel().tolist(), raw_advantage=raw.tolist(), centered_advantage=centered.tolist(),
                mean_q=q.mean(1).tolist(), final_loss=loss_gradient(p, x, a, y)[0], initial_loss=initial,
                raw_shift=7., max_prediction_change_after_shift=float(np.abs(q - shifted_q).max()),
                parameter_count=sum(value.size for value in p.values()), training_steps=1200,
                scope='Fit nine fixed supervised targets to isolate the architecture; no environment interaction or claim of faster RL learning.')


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
