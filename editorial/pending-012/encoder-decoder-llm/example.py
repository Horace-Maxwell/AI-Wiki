"""Original cross-attention readout, not a complete Transformer or T5."""
import itertools
import json
import numpy as np


def dataset():
    source = 2 * np.array(list(itertools.product([0., 1.], repeat=2))) - 1
    target = .5 + .4 * source[:, ::-1]
    return source, target


def forward(theta, source):
    theta, source = np.asarray(theta, float), np.asarray(source, float)
    if theta.shape != (3,) or source.ndim != 2 or source.shape[1] != 2:
        raise ValueError('Three parameters and two source positions required')
    if not np.isfinite(theta).all() or not np.isfinite(source).all():
        raise ValueError('Finite inputs required')
    alpha, weight, bias = theta
    template = np.array([[0., 1.], [1., 0.]])
    scores = alpha * template
    a = np.exp(scores - scores.max(axis=1, keepdims=True))
    a /= a.sum(axis=1, keepdims=True)
    h = source @ a.T
    z = weight * h + bias
    p = np.exp(-np.logaddexp(0, -z))
    return p, z, h, a


def objective(theta, source, target):
    target = np.asarray(target, float)
    p, z, h, a = forward(theta, source)
    if target.shape != p.shape or not np.isfinite(target).all() or ((target < 0) | (target > 1)).any():
        raise ValueError('Targets must be probabilities matching the outputs')
    loss = np.mean(np.logaddexp(0, z) - target*z)
    dz = (p-target)/p.size
    template = np.array([[0., 1.], [1., 0.]])
    da = a * (template - (a*template).sum(axis=1, keepdims=True))
    grad = np.array([np.sum(dz*theta[1]*(source@da.T)), np.sum(dz*h), np.sum(dz)])
    return float(loss), grad


def demo():
    x, y = dataset()
    theta = np.array([.5, .5, 0.])
    trace = []
    for step in range(1201):
        loss, grad = objective(theta, x, y)
        if step % 200 == 0:
            trace.append([step, loss])
        if step < 1200:
            theta -= .5*grad
    p, _, _, a = forward(theta, x)
    # Source permutation changes the requested positional task.
    swapped = forward(theta, x[:, ::-1])[0]
    return dict(parameters=theta.tolist(), attention=a.tolist(), probabilities=p.tolist(),
                trace=trace, constant_baseline=float(np.log(2)),
                entropy_floor=float(-.9*np.log(.9)-.1*np.log(.1)),
                source_change=float(np.max(abs(p-swapped))),
                target_permutation=[1, 0], scope='Identity encoder; position-only queries; three trained scalars; independent output factors')


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
