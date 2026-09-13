"""Compare gradient estimators for a scalar Gaussian quadratic, plus a discrete failure."""
import itertools
import json
import numpy as np


def estimates(eps, mu=.7, rho=-.3, target=-.2, baseline=0.):
    eps = np.asarray(eps, float)
    if (eps.ndim != 1 or not 1 <= eps.size <= 100000 or not np.isfinite(eps).all()
            or np.max(np.abs(eps)) > 20 or not np.isfinite([mu, rho, target, baseline]).all()
            or max(abs(mu), abs(target), abs(baseline)) > 100 or abs(rho) > 5):
        raise ValueError('Expected bounded finite parameters and 1..100000 bounded noise values.')
    sigma = np.exp(rho)
    residual = mu + sigma * eps - target
    f = residual**2
    path = np.column_stack((2 * residual, 2 * residual * sigma * eps))
    score = np.column_stack(((f - baseline) * eps / sigma, (f - baseline) * (eps**2 - 1)))
    return f, path, score


def exact(mu=.7, rho=-.3, target=-.2):
    estimates([0], mu, rho, target)  # same domain
    d, s = mu - target, np.exp(rho)
    return dict(objective=float(d*d + s*s), gradient=[2*d, 2*s*s],
                path_variance=[4*s*s, 4*d*d*s*s + 8*s**4],
                score_variance=[d**4/s**2 + 14*d*d + 15*s*s,
                                2*d**4 + 60*d*d*s*s + 74*s**4],
                mean_baseline_score_variance=[8*d*d + 10*s*s, 40*d*d*s*s + 56*s**4])


def quadrature(mu=.7, rho=-.3, target=-.2, baseline=0.):
    """16-point Gauss-Hermite: exact polynomial moments here, not random draws."""
    nodes, weights = np.polynomial.hermite.hermgauss(16)
    weights = weights / np.sqrt(np.pi)
    f, path, score = estimates(np.sqrt(2) * nodes, mu, rho, target, baseline)
    result = dict(objective=float(weights @ f))
    for name, values in [('path', path), ('score', score)]:
        mean = weights @ values
        result[name+'_mean'] = mean.tolist()
        result[name+'_variance'] = (weights @ (values - mean)**2).tolist()
    return result


def bernoulli(p=.3):
    """Derivative is with respect to p, not the logit. f(b)=b."""
    if not np.isfinite(p) or not 1e-6 <= p <= 1-1e-6:
        raise ValueError('p must be strictly interior, at least 1e-6 from either endpoint.')
    b = np.array([0., 1.]); weights = np.array([1-p, p])
    score = b/p - (1-b)/(1-p)
    same_batch = 0.
    for pair in itertools.product([0, 1], repeat=2):
        v = b[list(pair)]
        same_batch += float(np.prod(weights[list(pair)]) * np.mean((v - v.mean()) * score[list(pair)]))
    return dict(true_derivative_p=1., naive_path_derivative_almost_everywhere=0.,
                score_expectation=float(weights @ (b*score)),
                fixed_baseline_expectation=float(weights @ ((b-p)*score)),
                same_batch_mean_baseline_expectation=same_batch)


def demo():
    truth = exact()
    return dict(exact=truth, quadrature=quadrature(),
                fixed_mean_baseline=quadrature(baseline=truth['objective']), discrete=bernoulli())


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
