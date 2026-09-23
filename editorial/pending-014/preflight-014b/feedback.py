"""Rocchio and a fixed-background mixture EM; original finite fixtures."""
import json
import numpy as np


def rocchio(query, relevant, irrelevant, alpha=1., beta=.75, gamma=.25):
    q = np.asarray(query, float)
    if q.ndim != 1 or not np.isfinite(q).all() or not all(np.isfinite(x) and x >= 0 for x in (alpha,beta,gamma)):
        raise ValueError('invalid query or weights')
    out = alpha*q
    for group, weight in [(relevant, beta), (irrelevant, -gamma)]:
        if len(group):
            x = np.asarray(group, float)
            if x.ndim != 2 or x.shape[1] != q.size or not np.isfinite(x).all():
                raise ValueError('invalid feedback vectors')
            out = out+weight*x.mean(axis=0)
    return np.maximum(out, 0.)


def mixture(counts, background, noise=.5, steps=100):
    c = np.asarray(counts, float); b = np.asarray(background, float)
    if c.ndim != 1 or c.shape != b.shape or not np.isfinite(c).all() or not np.isfinite(b).all() or (c < 0).any() or c.sum() <= 0 or (b <= 0).any() or not np.isclose(b.sum(), 1):
        raise ValueError('counts and positive normalized background required')
    if not np.isfinite(noise) or not 0 <= noise < 1 or not isinstance(steps, int) or steps < 0:
        raise ValueError('invalid EM controls')
    theta = np.ones(c.size)/c.size
    positive = c > 0
    def likelihood(t):
        # Zero-count terms contribute zero, including the limit 0 * log(0).
        return float(c[positive]@np.log(((1-noise)*t+noise*b)[positive]))
    history = [likelihood(theta)]
    for _ in range(steps):
        numerator = (1-noise)*theta
        denominator = numerator+noise*b
        responsibility = np.divide(numerator, denominator, out=np.zeros_like(theta), where=denominator>0)
        expected = c*responsibility
        theta = expected/expected.sum()
        history.append(likelihood(theta))
    return theta, history


def ranking(q, docs):
    q = np.asarray(q, float); docs = np.asarray(docs, float)
    denom = np.linalg.norm(q)*np.linalg.norm(docs, axis=1)
    scores = np.divide(docs@q, denom, out=np.zeros(len(docs)), where=denom>0)
    return sorted(range(len(docs)), key=lambda i: (-scores[i], i))


def demo():
    # Coordinates: ambiguous name, animal habitat, engine. Feedback and test docs differ.
    q = np.array([1.,0.,0.]); positive = [[1,1,0]]; negative = [[1,0,1]]
    explicit = rocchio(q, positive, negative)
    wrong = rocchio(q, negative, [], beta=2)
    heldout = [[0,1,0], [0,0,1], [.2,1,0]]
    theta, history = mixture([8,6,6], [.8,.1,.1])
    return dict(original=q.tolist(), explicit=explicit.tolist(), pseudo_wrong=wrong.tolist(),
                heldout_orders=[ranking(x,heldout) for x in [q,explicit,wrong]],
                topic=theta.tolist(), empirical=[.4,.3,.3], likelihood=[history[0],history[-1]])


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
