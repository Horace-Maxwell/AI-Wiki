"""Exact policy gradients in a finite two-decision MDP; standard library only."""
import itertools
import json
import math


def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))


def trajectories(theta, gamma=0.9):
    if len(theta) != 3 or not 0 <= gamma <= 1:
        raise ValueError('three logits and gamma in [0,1] required')
    p = [sigmoid(x) for x in theta]
    for a0, a1 in itertools.product((0, 1), repeat=2):
        branch = 1 + a0
        prob = (p[0] if a0 else 1-p[0]) * (p[branch] if a1 else 1-p[branch])
        r0, r1 = -0.1*a0, (float(a1) if a0 else 0.4*(1-a1))
        score0, score1 = [a0-p[0], 0., 0.], [0., 0., 0.]
        score1[branch] = a1-p[branch]
        yield prob, (r0, r1), (score0, score1)


def evaluate(theta, gamma=0.9, baseline=(0., 0.), outer_discount=True):
    """Baselines are fixed by time, independent of sampled actions and theta."""
    if len(baseline) != 2 or not all(math.isfinite(x) for x in baseline):
        raise ValueError('two finite time baselines required')
    value, gradient = 0., [0., 0., 0.]
    for prob, (r0, r1), scores in trajectories(theta, gamma):
        value += prob*(r0+gamma*r1)
        for t, ret in enumerate((r0+gamma*r1, r1)):
            weight = gamma**t if outer_discount else 1.
            for j in range(3):
                gradient[j] += prob*weight*scores[t][j]*(ret-baseline[t])
    return value, gradient


def finite_difference(theta, gamma=0.9, h=1e-5):
    if not math.isfinite(h) or h <= 0:
        raise ValueError('positive finite difference step required')
    result = []
    for j in range(3):
        plus, minus = list(theta), list(theta)
        plus[j] += h
        minus[j] -= h
        result.append((evaluate(plus, gamma)[0]-evaluate(minus, gamma)[0])/(2*h))
    return result


def main():
    theta = [0.2, -0.4, 0.7]
    value, gradient = evaluate(theta)
    print(json.dumps({'objective': 'E[r0 + 0.9*r1]', 'theta': theta,
                     'value': value, 'score_gradient': gradient,
                     'finite_difference': finite_difference(theta),
                     'missing_outer_discount': evaluate(theta, outer_discount=False)[1],
                     'with_time_baseline': evaluate(theta, baseline=(0.3, 0.7))[1]}, indent=2))


if __name__ == '__main__':
    main()
