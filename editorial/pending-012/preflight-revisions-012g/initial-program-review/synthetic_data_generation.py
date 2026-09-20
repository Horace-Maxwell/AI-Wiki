"""Original synthetic table: dependencies, sampling priors and held-out utility."""
import itertools
import json
import numpy as np

STATES = np.array(list(itertools.product([0, 1], repeat=3)))


def table(x):
    x = np.asarray(x)
    if x.ndim != 2 or x.shape[1] != 3 or not 1 <= len(x) <= 100000 or x.dtype.kind not in 'iu' or not np.isin(x, [0, 1]).all():
        raise ValueError('Expected nonempty binary integer rows (a,b,y)')
    return x


def prob(p):
    p = np.asarray(p, dtype=float)
    if p.shape != (8,) or not np.isfinite(p).all() or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=1e-12, rtol=0):
        raise ValueError('Expected normalized eight-state distribution')
    return p


def fit(x):
    x = table(x); return np.bincount(x @ [4, 2, 1], minlength=8)/len(x)


def independent(p):
    p = prob(p); marginal = p @ STATES
    return np.prod(np.where(STATES, marginal, 1-marginal), axis=1)


def change_prior(p, prior):
    p = prob(p).reshape(2, 4); prior = np.asarray(prior, dtype=float)
    if prior.shape != (2,) or not np.isfinite(prior).all() or np.any(prior < 0) or not np.isclose(prior.sum(), 1) or np.any(p.sum(axis=1) == 0):
        raise ValueError('Both conditions must be represented; specify a valid prior')
    return (p/p.sum(axis=1, keepdims=True)*prior[:, None]).ravel()


def sample(p, count, seed):
    p = prob(p)
    if type(count) is not int or not 1 <= count <= 100000: raise ValueError('Invalid count')
    return STATES[np.random.default_rng(seed).choice(8, size=count, p=p)].copy()


def classifier(p):
    return prob(p).reshape(4, 2).argmax(axis=1)


def accuracy(pred, test):
    pred = np.asarray(pred); test = table(test)
    if pred.shape != (4,) or not np.isin(pred, [0, 1]).all(): raise ValueError('Invalid classifier')
    return float(np.mean(pred[test[:, :2] @ [2, 1]] == test[:, 2]))


def expected_accuracy(pred, truth):
    pred = np.asarray(pred); truth = prob(truth)
    if pred.shape != (4,) or not np.isin(pred, [0, 1]).all(): raise ValueError('Invalid classifier')
    return float(truth[pred[STATES[:, :2] @ [2, 1]] == STATES[:, 2]].sum())


def demo():
    counts = np.array([36, 4, 4, 36, 1, 9, 9, 1]); training = np.repeat(STATES, counts, axis=0)
    truth = counts/counts.sum(); learned = fit(training); test = sample(truth, 10000, 29)
    log_prior = np.log1p([80, 20]); log_prior /= log_prior.sum()
    models = dict(joint=learned, independent=independent(learned),
                  balanced=change_prior(learned, [.5, .5]), log_prior=change_prior(learned, log_prior))
    results = {}
    for i, (name, p) in enumerate(models.items()):
        synthetic = sample(p, 4096, 40+i); pred = classifier(fit(synthetic))
        results[name] = dict(distribution=p.tolist(), marginal=(p @ STATES).tolist(),
                             total_variation=float(abs(p-truth).sum()/2), classifier=pred.tolist(),
                             population_accuracy=expected_accuracy(pred, truth), heldout_accuracy=accuracy(pred, test),
                             exact_training_row_fraction=float(np.mean([np.any(np.all(training == row, axis=1)) for row in synthetic])))
    return dict(training_counts=counts.tolist(), training_rows=len(training), synthetic_rows=4096, test_rows=len(test),
                models=results, independent_population_classifier=classifier(models['independent']).tolist(),
                independent_population_accuracy=expected_accuracy(classifier(models['independent']), truth),
                majority_accuracy=accuracy(np.zeros(4, dtype=int), test), log_condition_prior=log_prior.tolist(),
                scope='Count-fitted artificial binary table; no CTGAN or language-model training, real-person data or privacy guarantee.')


if __name__ == '__main__': print(json.dumps(demo(), indent=2))
