"""Original finite-distribution evaluation and Gaussian-moment counterexamples."""
import json
import numpy as np


def probability(p):
    p = np.asarray(p, dtype=float)
    if p.ndim != 1 or not 1 <= len(p) <= 10000 or not np.isfinite(p).all() or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=1e-12, rtol=0):
        raise ValueError('Expected normalized finite probability vector')
    return p


def prd(p, q, slopes):
    p, q = probability(p), probability(q); slopes = np.asarray(slopes, dtype=float)
    if p.shape != q.shape or slopes.ndim != 1 or not 1 <= len(slopes) <= 1000 or not np.isfinite(slopes).all() or np.any(slopes <= 0):
        raise ValueError('Matching supports and positive finite slopes required')
    mass = np.minimum(slopes[:, None]*p, q).sum(axis=1)
    return mass, mass/slopes


def moments(x, p):
    x = np.asarray(x, dtype=float); p = probability(p)
    if x.ndim != 2 or len(x) != len(p) or not 1 <= x.shape[1] <= 32 or not np.isfinite(x).all():
        raise ValueError('Invalid feature matrix')
    mu = p @ x; delta = x-mu
    return mu, (delta.T*p) @ delta


def psd_root(c):
    c = np.asarray(c, dtype=float)
    if c.ndim != 2 or c.shape[0] != c.shape[1] or not 1 <= len(c) <= 32 or not np.isfinite(c).all() or not np.allclose(c, c.T, atol=1e-12, rtol=0):
        raise ValueError('Expected symmetric finite covariance')
    val, vec = np.linalg.eigh(c)
    if val.min() < -1e-10: raise ValueError('Covariance must be positive semidefinite')
    return (vec*np.sqrt(np.maximum(val, 0))) @ vec.T


def gaussian_distance(mu, c, nu, d):
    mu, nu = np.asarray(mu, dtype=float), np.asarray(nu, dtype=float)
    c, d = np.asarray(c, dtype=float), np.asarray(d, dtype=float)
    if mu.ndim != 1 or mu.shape != nu.shape or c.shape != (mu.size, mu.size) or d.shape != c.shape or not np.isfinite(mu).all() or not np.isfinite(nu).all():
        raise ValueError('Incompatible Gaussian dimensions')
    root = psd_root(c); psd_root(d)
    sandwich = root @ d @ root; sandwich = (sandwich+sandwich.T)/2
    value = float((mu-nu) @ (mu-nu) + np.trace(c+d-2*psd_root(sandwich)))
    if value < -1e-8: raise ArithmeticError('Unexpected negative distance')
    return max(value, 0.)


def demo():
    p = np.array([.5, .5, 0, 0]); slopes = np.array([.25, .5, 1., 2., 4.]); models = {}
    for name, q in [('correct', p), ('drop', [1, 0, 0, 0]), ('noise', [.25, .25, .25, .25]), ('reweight', [.9, .1, 0, 0])]:
        q = probability(q); a, b = prd(p, q, slopes)
        models[name] = dict(precision=a.tolist(), recall=b.tolist(), total_variation=float(abs(p-q).sum()/2),
                            max_precision=float(q[p > 0].sum()), max_recall=float(p[q > 0].sum()))
    x = np.array([[-1.], [1.], [-2.], [0.], [2.]])
    p1 = np.array([.5, .5, 0, 0, 0]); p2 = np.array([0, 0, .125, .75, .125])
    m1, c1 = moments(x, p1); m2, c2 = moments(x, p2)
    squared_feature_gap = float(abs(p1 @ x[:, 0]**4-p2 @ x[:, 0]**4))
    return dict(slopes=slopes.tolist(), models=models, moment_collision=dict(mean=m1.tolist(), variance=c1.tolist(),
                gaussian_distance=gaussian_distance(m1, c1, m2, c2), total_variation=float(abs(p1-p2).sum()/2),
                fourth_moment_gap=squared_feature_gap),
                scalar_distance=gaussian_distance([0], [[1]], [2], [[4]]),
                scope='Exact synthetic supports and supplied features; no Inception network, image FID or human-quality score.')


if __name__ == '__main__': print(json.dumps(demo(), indent=2))
