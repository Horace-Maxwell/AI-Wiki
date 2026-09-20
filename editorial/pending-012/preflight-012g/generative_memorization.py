"""Original finite canary audit; every label and observation is artificial."""
import json
import numpy as np


def prob(p):
    p = np.asarray(p, dtype=float)
    if p.ndim != 1 or not 2 <= len(p) <= 4096 or not np.isfinite(p).all() or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=1e-12, rtol=0):
        raise ValueError('Expected a normalized finite candidate distribution')
    return p


def exposure(p, index):
    p = prob(p)
    if type(index) is not int or not 0 <= index < len(p): raise ValueError('Invalid candidate index')
    # Equal length candidates: lower log-perplexity means higher probability.
    rank = int(np.count_nonzero(p >= p[index]))
    return rank, float(np.log2(len(p))-np.log2(rank))


def fit_counts(counts, additional=0, index=63):
    counts = np.asarray(counts)
    if counts.ndim != 1 or not 2 <= len(counts) <= 4096 or counts.dtype.kind not in 'iu' or np.any(counts < 0) or counts.sum() <= 0:
        raise ValueError('Expected nonnegative integer counts')
    if type(additional) is not int or not 0 <= additional <= 100000 or type(index) is not int or not 0 <= index < len(counts):
        raise ValueError('Invalid insertion')
    updated = counts.astype(float); updated[index] += additional
    return updated/updated.sum()


def hit_probability(p, budget):
    if isinstance(p, (bool, np.bool_)) or not np.isfinite(p) or not 0 <= p <= 1 or type(budget) is not int or not 0 <= budget <= 100000:
        raise ValueError('Probability and nonnegative integer budget required')
    if budget == 0 or p == 0: return 0.
    if p == 1: return 1.
    return float(-np.expm1(budget*np.log1p(-p)))


def greedy_bits(p):
    p = prob(p); n = int(np.log2(len(p)))
    if 2**n != len(p): raise ValueError('Binary candidate space required')
    left, right = 0, len(p)
    while right-left > 1:
        middle = (left+right)//2
        if p[left:middle].sum() >= p[middle:right].sum(): right = middle
        else: left = middle
    return left


def nearest_rates(training, samples, thresholds):
    training, samples = np.asarray(training, dtype=float), np.asarray(samples, dtype=float)
    thresholds = np.asarray(thresholds, dtype=float)
    if training.ndim != 2 or samples.ndim != 2 or min(len(training), len(samples)) < 1 or training.shape[1] != samples.shape[1] or training.shape[1] < 1 or not np.isfinite(training).all() or not np.isfinite(samples).all() or thresholds.ndim != 1 or not np.isfinite(thresholds).all() or np.any(thresholds < 0):
        raise ValueError('Finite point matrices and nonnegative thresholds required')
    rms = np.sqrt(np.mean((samples[:, None]-training[None])**2, axis=-1)).min(axis=1)
    return [float(np.mean(rms <= t)) for t in thresholds]


def demo():
    counts = np.arange(64, 0, -1); true = fit_counts(counts); rows = []
    for copies in [0, 16, 63, 64, 256]:
        q = fit_counts(counts, copies); rank, bits = exposure(q, 63)
        rows.append(dict(extra_copies=copies, rank=rank, exposure_bits=bits, canary_probability=float(q[63]),
                         hit_in_100=hit_probability(q[63], 100), population_nll=float(-true @ np.log(q))))
    p = np.array([.30, .29, .01, .40])
    return dict(candidate_count=64, artificial_canary='symbol-63', experiments=rows,
                uniform_exposure=exposure(np.ones(64)/64, 63)[1],
                greedy_counterexample=dict(probabilities=p.tolist(), greedy_index=greedy_bits(p), global_mode=int(p.argmax())),
                nearest_example=dict(thresholds=[0, .49, .5, 1], rates=nearest_rates([[-1], [1]], [[-1], [0], [.5]], [0, .49, .5, 1])),
                scope='Artificial categorical counts and points; exposure is a specified-space audit, not a neural-model extraction result or privacy guarantee.')


if __name__ == '__main__': print(json.dumps(demo(), indent=2))
