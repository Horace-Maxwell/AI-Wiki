import numpy as np


def initial(seed=7):
    return np.random.default_rng(seed).normal(0, 0.5, 13)


def forward(theta, x):
    hidden = np.tanh(x[:, None] * theta[4:8] + theta[8:12])
    return hidden @ theta[:4] / 2 + theta[12], hidden


def train(theta0, mask, steps=4000):
    theta0, mask = np.asarray(theta0, dtype=float), np.asarray(mask)
    if theta0.shape != (13,) or mask.shape != (13,) or mask.dtype != bool or not np.isfinite(theta0).all() or type(steps) is not int or not 0 <= steps <= 6000:
        raise ValueError('Use 13 finite parameters, a Boolean mask and 0 to 6000 steps.')
    x = np.linspace(-1, 1, 16); y = x ** 2
    theta = theta0.copy() * mask
    for _ in range(steps):
        prediction, hidden = forward(theta, x)
        residual = (prediction - y) / len(x)
        hidden_grad = residual[:, None] * theta[:4] * (1 - hidden ** 2) / 2
        grad = np.r_[hidden.T @ residual / 2, (hidden_grad * x[:, None]).sum(axis=0),
                     hidden_grad.sum(axis=0), residual.sum()]
        theta = (theta - 0.1 * grad) * mask
    return theta


def magnitude_mask(trained, keep=4):
    trained = np.asarray(trained, dtype=float)
    if trained.shape != (13,) or not np.isfinite(trained).all() or type(keep) is not int or not 0 <= keep <= 8:
        raise ValueError('Keep an integer number of the eight weight entries.')
    order = sorted(range(8), key=lambda i: (-abs(trained[i]), i))
    mask = np.ones(13, dtype=bool); mask[:8] = False; mask[order[:keep]] = True
    return mask


def diagnostic_mse(theta):
    # This synthetic grid was inspected while developing the teaching example; it is not an untouched test set.
    x = np.linspace(-0.97, 0.97, 31)
    return float(np.mean((forward(theta, x)[0] - x ** 2) ** 2))


def experiment():
    theta0 = initial(); dense = train(theta0, np.ones(13, dtype=bool))
    mask = magnitude_mask(dense)
    rng = np.random.default_rng(11); random_mask = np.ones(13, dtype=bool)
    random_mask[:8] = False; random_mask[rng.choice(8, 4, replace=False)] = True
    variants = {'dense': dense, 'reset ticket': train(theta0, mask),
                'fresh initialization': train(initial(13), mask), 'random mask': train(theta0, random_mask)}
    return theta0, dense, mask, variants


if __name__ == '__main__':
    theta0, dense, mask, variants = experiment()
    print('retained weight indices', np.flatnonzero(mask[:8]).tolist(), 'unmasked parameters including biases', int(mask.sum()))
    for name, theta in variants.items():
        print(name, 'diagnostic grid MSE', round(diagnostic_mse(theta), 9))
    print('reset differs from fine-tuning start', round(float(np.linalg.norm(theta0 * mask - dense * mask)), 9))
    print('updates: discovery 4000; each compared training run 4000; discovery is additional search cost')
