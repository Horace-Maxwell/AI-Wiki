import numpy as np


def check(x, y, weights, theta):
    x, y, weights, theta = [np.asarray(a, dtype=float) for a in (x, y, weights, theta)]
    if x.ndim != 2 or not 1 <= len(x) <= 64 or x.shape[1] != 2 or y.shape != (len(x),) or weights.shape != y.shape or theta.shape != (2,):
        raise ValueError('Expected 1 to 64 rows, two features and matching vectors.')
    if not all(np.isfinite(a).all() for a in (x, y, weights, theta)) or np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError('Use finite values and positive total nonnegative weight.')
    return x, y, weights, theta


def full(x, y, weights, theta):
    x, y, weights, theta = check(x, y, weights, theta)
    residual = x @ theta - y
    penalty = np.array([0.2 * theta[0], 0.0])
    value = (weights * residual ** 2).sum() / (2 * weights.sum()) + 0.1 * theta[0] ** 2
    grad = x.T @ (weights * residual) / weights.sum() + penalty
    return float(value), grad


def accumulate(x, y, weights, theta, sizes):
    x, y, weights, theta = check(x, y, weights, theta)
    if not sizes or any(type(s) is not int or s < 1 for s in sizes) or sum(sizes) != len(x):
        raise ValueError('Positive integer microbatch sizes must partition all rows.')
    numerator = np.zeros(2)
    means, begin = [], 0
    for size in sizes:
        end = begin + size
        mass = weights[begin:end].sum()
        if mass > 0:
            g = x[begin:end].T @ (weights[begin:end] * (x[begin:end] @ theta - y[begin:end])) / mass
            numerator += mass * g
            means.append(g)
        begin = end
    penalty = np.array([0.2 * theta[0], 0.0])
    return numerator / weights.sum() + penalty, np.mean(means, axis=0) + penalty


def data():
    return np.column_stack(([-2, -1, 0, 1, 2, 3], np.ones(6))), np.array([1, 0, 2, 1, 3, 5]), np.array([1, 1, 0, 2, 1, 1]), np.array([0.3, -0.2])


def normalize(values):
    values = np.asarray(values, dtype=float)
    return (values - values.mean()) / np.sqrt(values.var() + 1)


if __name__ == '__main__':
    x, y, weights, theta = data()
    value, reference = full(x, y, weights, theta)
    actual, wrong = accumulate(x, y, weights, theta, [1, 2, 3])
    print('loss', round(value, 9), 'full gradient', reference.round(9).tolist())
    print('weighted accumulation', actual.round(9).tolist(), 'wrong equal means', wrong.round(9).tolist())
    print('one update', (theta - 0.1 * actual).round(9).tolist())
    print('normalization whole', normalize([0, 2, 4, 6]).round(6).tolist())
    print('normalization split', np.concatenate((normalize([0, 2]), normalize([4, 6]))).round(6).tolist())
