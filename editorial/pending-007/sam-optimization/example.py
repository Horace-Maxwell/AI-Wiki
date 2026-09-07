import numpy as np

H = np.array([1.0, 9.0])


def loss(theta):
    theta = np.asarray(theta, dtype=float)
    return float(np.sum(H * theta ** 2) / 2)


def perturbation(theta, rho=0.2, exact=False):
    theta = np.asarray(theta, dtype=float)
    if theta.shape != (2,) or not np.isfinite(theta).all() or not np.isfinite(rho) or not 0 <= rho <= 1:
        raise ValueError('Use two finite parameters and radius in [0, 1].')
    g = H * theta
    norm = np.linalg.norm(g)
    if rho == 0:
        return np.zeros(2)
    if not exact:
        return rho * g / norm if norm else np.zeros(2)
    # The hard case: no gradient in the largest-curvature eigendirection.
    if g[1] == 0 and abs(g[0]) / 8 <= rho:
        first = g[0] / 8
        return np.array([first, np.sqrt(max(0, rho ** 2 - first ** 2))])
    lower, upper = 9.0, 10.0
    while np.linalg.norm(g / (upper - H)) > rho:
        upper = 2 * upper - 9
    for _ in range(100):
        middle = (lower + upper) / 2
        if np.linalg.norm(g / (middle - H)) > rho:
            lower = middle
        else:
            upper = middle
    return g / (upper - H)


def train(mode, gradient_budget=12):
    if mode not in ('sgd', 'sam') or type(gradient_budget) is not int or not 2 <= gradient_budget <= 64 or gradient_budget % 2:
        raise ValueError('Use sgd or sam and an even gradient budget from 2 to 64.')
    theta = np.array([1.0, 1.0])
    cost = 2 if mode == 'sam' else 1
    for _ in range(gradient_budget // cost):
        eps = perturbation(theta) if mode == 'sam' else np.zeros(2)
        theta -= 0.05 * H * (theta + eps)
    worst = perturbation(theta, exact=True)
    return theta, loss(theta), loss(theta + worst)


if __name__ == '__main__':
    theta = np.ones(2)
    for exact in (False, True):
        eps = perturbation(theta, exact=exact)
        print('exact inner', exact, 'perturbation', eps.round(9).tolist(),
              'perturbed loss', round(loss(theta + eps), 9))
    for mode in ('sgd', 'sam'):
        theta, ordinary, robust = train(mode)
        print(mode, 'gradient calls 12', 'point', theta.round(9).tolist(),
              'ordinary / robust loss', round(ordinary, 9), round(robust, 9))
    print('zero-gradient point: approximate / exact robust loss',
          loss(perturbation([0, 0])), loss(perturbation([0, 0], exact=True)))
