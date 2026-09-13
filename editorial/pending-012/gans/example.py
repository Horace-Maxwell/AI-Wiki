"""Original five-parameter continuous GAN and a separate finite-distribution theorem check."""
import json
from functools import lru_cache
import numpy as np


def probability(p):
    p = np.asarray(p, float)
    if (p.ndim != 1 or not 1 <= p.size <= 128 or not np.isfinite(p).all()
            or np.any(p < 0) or abs(float(p.sum())-1) > 1e-12):
        raise ValueError('A finite probability vector of length 1..128 summing to one required.')
    return p


def optimal_discriminator(p, q):
    p, q = probability(p), probability(q)
    if p.shape != q.shape:
        raise ValueError('Distributions must use the same support.')
    d = np.full(p.shape, .5)
    np.divide(p, p+q, out=d, where=p+q > 0)
    return d


def finite_game(p, q):
    p, q = probability(p), probability(q)
    d = optimal_discriminator(p, q)
    # Avoid 0*log(0); use q/(p+q), not 1-d, to avoid cancellation.
    ip, iq = p > 0, q > 0
    value = np.sum(p[ip]*np.log(d[ip])) + np.sum(q[iq]*np.log(q[iq]/(p+q)[iq]))
    m = (p+q)/2
    js = .5*(np.sum(p[ip]*np.log(p[ip]/m[ip]))+np.sum(q[iq]*np.log(q[iq]/m[iq])))
    return float(value), float(js)


@lru_cache(maxsize=8)
def quadrature(order=32):
    if isinstance(order, bool) or not isinstance(order, int) or not 4 <= order <= 128:
        raise ValueError('Integer quadrature order in [4,128] required.')
    z, weights = np.polynomial.legendre.leggauss(order)
    z.setflags(write=False)
    weights = weights/2
    weights.setflags(write=False)
    return z, weights


def parameters(generator, discriminator):
    g, d = np.asarray(generator, float), np.asarray(discriminator, float)
    if (g.shape != (2,) or d.shape != (3,) or not np.isfinite(g).all()
            or not np.isfinite(d).all() or np.max(abs(g)) > 10 or np.max(abs(d)) > 10):
        raise ValueError('Two generator and three discriminator parameters bounded by 10 required.')
    return g, d


def features(x):
    return np.column_stack((x, x*x, np.ones_like(x)))


def discriminator_objective(generator, discriminator, order=32):
    """Maximize this value with G fixed. Quadrature is approximate for logistic integrands."""
    g, d = parameters(generator, discriminator)
    z, w = quadrature(order)
    real, fake = features(1.2*z+.5), features(g[0]*z+g[1])
    tr, tf = real@d, fake@d
    real_complement = np.exp(-np.logaddexp(0., tr))
    df = np.exp(-np.logaddexp(0., -tf))
    value = w@(-np.logaddexp(0., -tr)-np.logaddexp(0., tf))
    gradient = (w*real_complement)@real - (w*df)@fake
    return float(value), gradient


def generator_objective(generator, discriminator, mode='non-saturating', order=32):
    """Minimize with D fixed; differentiate through continuous affine G."""
    g, d = parameters(generator, discriminator)
    z, w = quadrature(order)
    fake = g[0]*z+g[1]
    t = features(fake)@d
    df = np.exp(-np.logaddexp(0., -t))
    if mode == 'non-saturating':
        loss, dt = np.logaddexp(0., -t), -np.exp(-np.logaddexp(0., t))
    elif mode == 'minimax':
        loss, dt = -np.logaddexp(0., t), -df
    else:
        raise ValueError('Choose non-saturating or minimax.')
    dx = dt*(d[0]+2*d[1]*fake)
    return float(w@loss), np.array([w@(dx*z), w@dx])


def train(steps=2000, discriminator_steps=5):
    if (isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 4000
            or isinstance(discriminator_steps, bool) or not isinstance(discriminator_steps, int)
            or not 1 <= discriminator_steps <= 10):
        raise ValueError('Integer steps in [0,4000] and D steps in [1,10] required.')
    g, d = np.array([.4, -.4]), np.zeros(3)
    history = []
    for step in range(steps+1):
        if step % 100 == 0 or step == steps:
            history.append([step, float(g[1]), float(g[0]**2/3),
                            discriminator_objective(g, d)[0], generator_objective(g, d)[0]])
        if step < steps:
            for _ in range(discriminator_steps):
                d += .1*discriminator_objective(g, d)[1]
            g -= .03*generator_objective(g, d)[1]
    return g, d, history


def demo():
    g, d, history = train()
    cases = {}
    for name, p, q in [('matched', [.5, .5], [.5, .5]), ('disjoint', [1., 0.], [0., 1.]),
                       ('missing_mode', [.5, 0., 0., .5], [1., 0., 0., 0.])]:
        value, js = finite_game(p, q)
        cases[name] = dict(discriminator=optimal_discriminator(p, q).tolist(), value=value, js=js)
    return dict(generator=g.tolist(), discriminator=d.tolist(), target_mean=.5, target_variance=.48,
                final_mean=float(g[1]), final_variance=float(g[0]**2/3),
                checkpoints=history, finite_cases=cases, quadrature_order=32)


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
