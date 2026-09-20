"""Original one-dimensional density lesson; NumPy only, synthetic data."""
import json
import math
import numpy as np


def vector(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or not 1 <= x.size <= 2048 or not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 1e4:
        raise ValueError('Expected 1..2048 finite values with magnitude <= 10000.')
    return x


def parameters(p):
    p = np.asarray(p, dtype=float)
    if p.shape != (2,) or not np.all(np.isfinite(p)) or not (-2 <= p[0] <= 2 and -2 <= p[1] <= 1):
        raise ValueError('Expected [mu, rho] in [-2,2] x [-2,1].')
    return p


def generate(z, p):
    z, (mu, rho) = vector(z), parameters(p)
    argument = np.exp(rho) * z + mu
    if np.max(np.abs(argument)) > 9:
        raise ValueError('Teaching implementation limits the sinh argument to [-9,9].')
    return np.sinh(argument)


def log_density(x, p):
    x, (mu, rho) = vector(x), parameters(p)
    z = (np.arcsinh(x) - mu) * np.exp(-rho)
    return -.5*z*z - .5*np.log(2*np.pi) - rho - .5*np.log1p(x*x)


def objective(x, p):
    x, (mu, rho) = vector(x), parameters(p)
    z = (np.arcsinh(x) - mu) * np.exp(-rho)
    return float(-log_density(x, p).mean()), np.array([-z.mean()*np.exp(-rho), 1-np.mean(z*z)])


def maximum_likelihood(x):
    y = np.arcsinh(vector(x))
    variance = y.var()
    if variance <= 1e-14:
        raise ValueError('A collapsed sample has no finite unconstrained scale MLE.')
    # This is the unconstrained analytic optimum, not a clipped estimate.
    return np.array([y.mean(), .5*np.log(variance)])


def cdf(x, p):
    x, (mu, rho) = vector(x), parameters(p)
    z = (np.arcsinh(x) - mu)*np.exp(-rho)
    return np.array([.5*(1+math.erf(v/np.sqrt(2))) for v in z])


def affine_log_density(x, matrix, shift):
    x, matrix, shift = np.asarray(x, float), np.asarray(matrix, float), np.asarray(shift, float)
    if x.shape != (2,) or matrix.shape != (2, 2) or shift.shape != (2,) or not all(np.all(np.isfinite(v)) for v in (x, matrix, shift)):
        raise ValueError('Expected finite 2D point, 2x2 matrix and shift.')
    sign, logabsdet = np.linalg.slogdet(matrix)
    if sign == 0:
        raise ValueError('The generating map must be invertible.')
    z = np.linalg.solve(matrix, x-shift)
    return float(-.5*z@z-np.log(2*np.pi)-logabsdet)


def square_density(x):
    x = vector(x)
    if np.any(x <= 0):
        raise ValueError('This two-branch formula requires x > 0; density diverges at zero.')
    return np.exp(-x/2)/np.sqrt(2*np.pi*x)


def demo():
    x = generate(np.random.default_rng(1203).normal(size=128), [.45, -.2])
    p = np.zeros(2)
    start = objective(x, p)[0]
    for _ in range(300):
        p -= .08*objective(x, p)[1]
    return {'initial_nll': start, 'final_nll': objective(x, p)[0], 'fit': p.tolist(),
            'analytic_mle': maximum_likelihood(x).tolist(),
            'density_at_0': float(np.exp(log_density([0], p))[0]),
            'square_density_at_1': float(square_density([1])[0])}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
