"""Original finite examples: recoverable context deviation and scheduled sampling.

The Markov states describe current context, NOT an all-correct historical prefix.
No real-language benchmark or universal error-growth law is claimed.
"""
import json
import math
import numpy as np


def probability(x):
    if isinstance(x, (bool, np.bool_)) or not np.isscalar(x):
        raise ValueError('Expected a numeric probability')
    try:
        value = float(x)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError('Expected a numeric probability') from exc
    if isinstance(x, (str, bytes, complex)) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError('Probability must be finite and in [0,1]')
    return value


def deviation(epsilon, recovery, steps=20, initial=0.):
    """P(bad at t), including t=0; exact two-state distribution propagation."""
    epsilon, recovery, initial = map(probability, (epsilon,recovery,initial))
    if isinstance(steps,(bool,np.bool_)) or not isinstance(steps,(int,np.integer)) or not 0 <= steps <= 10000:
        raise ValueError('Use 0..10000 integer steps')
    values = [initial]
    for _ in range(steps):
        e = values[-1]
        values.append((1-e)*epsilon + e*(1-recovery))
    return np.asarray(values)


def scheduled_joint(model_prefix_probability):
    """Joint(input prefix, original target) for fair data with x2=x1.

    r is the probability of a fresh fair model prefix independent of the pair.
    q1 is fixed at the true fair marginal; only q2 is optimized. Sampling,
    not greedy argmax, is assumed. The supervised target is never rewritten.
    """
    r = probability(model_prefix_probability)
    joint = np.zeros((2,2))
    for original in (0,1):
        joint[original,original] += .5*(1-r)
        for replacement in (0,1):
            joint[replacement,original] += .5*r*.5
    return joint


def conditional_fit(joint):
    a = np.asarray(joint,dtype=float)
    if a.shape != (2,2) or not np.isfinite(a).all() or (a<0).any() or not np.isclose(a.sum(),1,rtol=0,atol=1e-12):
        raise ValueError('Expected a normalized 2 by 2 joint distribution')
    mass = a.sum(1,keepdims=True)
    if (mass == 0).any():
        raise ValueError('A zero-mass prefix has no identified conditional')
    return a/mass


def cross_entropy(joint, conditional):
    """Second-token NLL; zero assigned mass to an observed outcome gives infinity."""
    conditional_fit(joint)  # Validate, but do not replace the supplied model.
    a = np.asarray(joint,dtype=float); q = np.asarray(conditional,dtype=float)
    if q.shape != (2,2) or not np.isfinite(q).all() or (q<0).any() or not np.allclose(q.sum(1),1,rtol=0,atol=1e-12):
        raise ValueError('Conditional rows must sum to one')
    present = a > 0
    if (q[present] == 0).any():
        return math.inf
    return float(-np.sum(a[present]*np.log(q[present])))


def prefix_comparison(data_prefix, model_prefix, errors):
    """Expectation of the SAME bounded conditional error under two prefix laws.

    A ratio with zero data-prefix error is undefined, including 0/0.
    This is a finite diagnostic, not the paper's language-generation metric.
    """
    d = np.asarray(data_prefix,dtype=float); m = np.asarray(model_prefix,dtype=float)
    errors = np.asarray(errors,dtype=float)
    if d.ndim != 1 or not 1 <= len(d) <= 64 or m.shape != d.shape or errors.shape != d.shape:
        raise ValueError('Use 1..64 corresponding prefix states')
    for a in (d,m):
        if not np.isfinite(a).all() or (a<0).any() or not np.isclose(a.sum(),1,rtol=0,atol=1e-12):
            raise ValueError('Prefix probabilities must sum to one')
    if not np.isfinite(errors).all() or ((errors<0)|(errors>1)).any():
        raise ValueError('Conditional errors must be in [0,1]')
    baseline = float(d@errors); rollout = float(m@errors)
    return dict(data_error=baseline, model_error=rollout, gap=rollout-baseline,
                ratio=None if baseline==0 else rollout/baseline,
                ratio_status='undefined_zero_denominator' if baseline==0 else 'defined')


def demo():
    schedules = []
    gold = scheduled_joint(0)
    for r in (0,.25,.5,.75,1):
        joint = scheduled_joint(r); q = conditional_fit(joint)
        schedules.append(dict(model_prefix_probability=r, training_joint=joint.tolist(),
            q2=q.tolist(), correct_pair_probability=float(.5*np.trace(q)),
            gold_second_token_nll=cross_entropy(gold,q),
            perturbed_second_token_nll=cross_entropy(joint,q)))
    return dict(epsilon=.1, steps=20,
        no_recovery=deviation(.1,0).tolist(), recovery_point_four=deviation(.1,.4).tolist(),
        periodic_boundary=deviation(1,1,steps=6).tolist(), schedules=schedules,
        diagnostic=prefix_comparison([1,0],[.8,.2],[.1,.9]),
        zero_denominator=prefix_comparison([1,0],[.8,.2],[0,.9]))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
