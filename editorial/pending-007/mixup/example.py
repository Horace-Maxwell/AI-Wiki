import numpy as np


def mixup(x, targets, permutation, lam):
    x, q = np.asarray(x, dtype=float), np.asarray(targets, dtype=float)
    order = np.asarray(permutation)
    if x.ndim != 2 or q.ndim != 2 or not 2 <= len(x) <= 16 or len(q) != len(x) or not 1 <= x.shape[1] <= 64 or not 2 <= q.shape[1] <= 8:
        raise ValueError('Use matching small feature and class matrices.')
    if not np.isfinite(x).all() or not np.isfinite(q).all() or np.any(q < 0) or not np.allclose(q.sum(axis=1), 1):
        raise ValueError('Features must be finite and targets must be probability rows.')
    if order.dtype.kind not in 'iu' or order.shape != (len(x),) or sorted(order.tolist()) != list(range(len(x))):
        raise ValueError('Pairing must be a permutation of row indices.')
    if not np.isfinite(lam) or not 0 <= lam <= 1:
        raise ValueError('Mixing coefficient must be in [0, 1].')
    return lam * x + (1 - lam) * x[order], lam * q + (1 - lam) * q[order]


def loss_gradient(x, q, weights):
    z = x @ weights
    shifted = z - z.max(axis=1, keepdims=True)
    logp = shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))
    p = np.exp(logp)
    return float(-np.sum(q * logp) / len(x)), x.T @ (p - q) / len(x), p


def train(steps=200):
    if type(steps) is not int or not 0 <= steps <= 500:
        raise ValueError('Use 0 to 500 training steps.')
    x = np.array([[1, 1, 0, 0], [0, 0, 1, 1]], dtype=float)
    q = np.eye(2)
    mixed_x, mixed_q = mixup(x, q, [1, 0], 0.25)
    w = np.zeros((4, 2))
    for _ in range(steps):
        _, grad, _ = loss_gradient(mixed_x, mixed_q, w)
        w -= 0.5 * grad
    return x, q, mixed_x, mixed_q, w


if __name__ == '__main__':
    x, q, mx, mq, w = train()
    print('mixed features', mx.tolist(), 'mixed targets', mq.tolist())
    value, _, p = loss_gradient(mx, mq, w)
    print('mixed predictions', p.round(9).tolist(), 'loss', round(value, 9))
    print('original predictions', loss_gradient(x, q, w)[2].round(9).tolist())
    print('target entropy', round(float(-mq[0] @ np.log(mq[0])), 9))
    print('parabola counterexample: mixed input', 0.5 * (-1) + 0.5 * 1,
          'mixed label', 0.5 * 1 + 0.5 * 1, 'true squared value', 0 ** 2)
