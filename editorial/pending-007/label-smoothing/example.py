import numpy as np


def target_distribution(classes, label, epsilon):
    if type(classes) is not int or not 2 <= classes <= 8 or type(label) is not int or not 0 <= label < classes:
        raise ValueError('Use 2 to 8 classes and an integer class index.')
    if not np.isfinite(epsilon) or not 0 <= epsilon <= 1:
        raise ValueError('Smoothing must be in [0, 1].')
    q = np.full(classes, epsilon / classes)
    q[label] += 1 - epsilon
    return q


def loss_grad(logits, label, epsilon):
    z = np.asarray(logits, dtype=float)
    if z.ndim != 1 or not np.isfinite(z).all():
        raise ValueError('Use a finite logit vector.')
    q = target_distribution(len(z), label, epsilon)
    shifted = z - z.max()
    logp = shifted - np.log(np.exp(shifted).sum())
    return float(-q @ logp), np.exp(logp) - q, np.exp(logp)


def train(steps=120):
    if type(steps) is not int or not 0 <= steps <= 256:
        raise ValueError('Use 0 to 256 integer steps.')
    z, losses = np.zeros(3), []
    for _ in range(steps):
        value, grad, _ = loss_grad(z, 1, 0.2)
        losses.append(value)
        z -= 0.5 * grad
    return z, loss_grad(z, 1, 0.2), losses


if __name__ == '__main__':
    z, (value, _, p), losses = train()
    print('target', target_distribution(3, 1, 0.2).round(9).tolist())
    print('first gradient', loss_grad(np.zeros(3), 1, 0.2)[1].round(9).tolist())
    print('final probabilities', p.round(9).tolist())
    print('initial loss', round(losses[0], 9), 'final loss', round(value, 9))
    print('logit gap', round(z[1] - z[0], 9), 'optimal gap', round(float(np.log(13)), 9))
