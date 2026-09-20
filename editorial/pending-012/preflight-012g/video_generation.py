"""Original finite video model: one moving pixel on a five-cell ring."""
import itertools
import json
import numpy as np


def clips(direction=None):
    if direction is not None and (type(direction) is not int or direction not in (-1, 1)):
        raise ValueError('Direction must be None, -1 or 1')
    return np.array([[(s + d*t) % 5 for t in range(4)]
                     for s in range(5) for d in ((-1, 1) if direction is None else (direction,))])


def sequences():
    return np.array(list(itertools.product(range(5), repeat=4)))


def validate(x):
    x = np.asarray(x)
    if x.ndim != 2 or x.shape[1] != 4 or not 1 <= len(x) <= 10000:
        raise ValueError('Expected 1..10000 clips with four positions')
    if x.dtype.kind not in 'iu' or np.any((x < 0) | (x >= 5)):
        raise ValueError('Positions must be integers 0..4')
    return x


def normalize_rows(a):
    totals = a.sum(axis=-1, keepdims=True)
    return np.divide(a, totals, out=np.full_like(a, 1/a.shape[-1]), where=totals > 0)


def fit(x):
    x = validate(x)
    marginal = np.stack([np.bincount(x[:, t], minlength=5)/len(x) for t in range(4)])
    one = np.zeros((5, 5)); two = np.zeros((5, 5, 5)); initial = np.zeros((5, 5))
    np.add.at(initial, (x[:, 0], x[:, 1]), 1)
    for t in range(1, 4): np.add.at(one, (x[:, t-1], x[:, t]), 1)
    for t in range(2, 4): np.add.at(two, (x[:, t-2], x[:, t-1], x[:, t]), 1)
    return marginal, normalize_rows(one), normalize_rows(two), initial/len(x)


def distribution(x, model, learned):
    x = validate(x); marginal, one, two, initial = learned
    if model == 'independent': return np.prod(marginal[np.arange(4), x], axis=1)
    if model == 'first':
        return marginal[0, x[:, 0]] * np.prod(one[x[:, :-1], x[:, 1:]], axis=1)
    if model == 'second':
        return initial[x[:, 0], x[:, 1]] * np.prod(two[x[:, :-2], x[:, 1:-1], x[:, 2:]], axis=1)
    raise ValueError('Unknown model')


def coherent(x):
    delta = np.diff(validate(x), axis=1) % 5
    return np.all(delta == 1, axis=1) | np.all(delta == 4, axis=1)


def sample(model='second', count=1000, seed=23):
    if type(count) is not int or not 1 <= count <= 10000: raise ValueError('Invalid count')
    x = sequences(); p = distribution(x, model, fit(clips()))
    return x[np.random.default_rng(seed).choice(len(x), size=count, p=p)]


def demo():
    x = sequences(); learned = fit(clips()); valid = coherent(x); models = {}
    for name in ['independent', 'first', 'second']:
        q = distribution(x, name, learned)
        marginals = [[float(q[x[:, t] == j].sum()) for j in range(5)] for t in range(4)]
        models[name] = dict(total=float(q.sum()), coherent_mass=float(q[valid].sum()),
                            nll=float(-np.log(distribution(clips(), name, learned)).mean()),
                            marginals=marginals, sample_coherence=float(coherent(sample(name)).mean()))
    model = distribution(x, 'second', learned)
    reversed_q = distribution(x[:, ::-1], 'second', learned)
    return dict(clips=clips().tolist(), models=models,
                reverse_tv=float(abs(model-reversed_q).sum()/2),
                given_start_mean=np.eye(5)[clips()[0:2]].mean(axis=0).tolist(),
                scope='Finite count-fitted position chains; no video diffusion network or FVD computation.')


if __name__ == '__main__': print(json.dumps(demo(), indent=2))
