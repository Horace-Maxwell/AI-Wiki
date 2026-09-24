"""Episodic REINFORCE with a baseline frozen before each sampled batch."""
import json
import math
import random


def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))


def expected_return(theta, gamma=0.9):
    p0, left, right = map(sigmoid, theta)
    return (1-p0)*gamma*0.4*(1-left)+p0*(-0.1+gamma*right)


def sample_episode(theta, rng):
    p = list(map(sigmoid, theta))
    a0 = int(rng.random() < p[0])
    branch = 1+a0
    a1 = int(rng.random() < p[branch])
    return [(0, a0, -0.1*a0), (branch, a1, float(a1) if a0 else 0.4*(1-a1))]


def episode_gradient(theta, episode, baseline, gamma=0.9):
    """Old policy and baseline are fixed for the complete episode."""
    g, returns, ret = [0., 0., 0.], [], 0.
    for _, _, reward in reversed(episode):
        ret = reward+gamma*ret
        returns.append(ret)
    returns.reverse()
    for t, ((state, action, _), ret) in enumerate(zip(episode, returns)):
        g[state] += gamma**t*(action-sigmoid(theta[state]))*(ret-baseline[state])
    return g, returns


def train(seed=0, iterations=400, batch_size=16, lr=0.4, use_baseline=True):
    if iterations < 0 or batch_size < 1 or not math.isfinite(lr) or lr <= 0:
        raise ValueError('nonnegative iterations, positive batch size and learning rate required')
    rng, theta, baseline = random.Random(seed), [0., 0., 0.], [0., 0., 0.]
    for _ in range(iterations):
        gradients, targets = [0., 0., 0.], [[], [], []]
        # Nothing updates until the entire on-policy batch has been collected.
        for _ in range(batch_size):
            episode = sample_episode(theta, rng)
            grad, returns = episode_gradient(theta, episode, baseline)
            gradients = [x+y for x, y in zip(gradients, grad)]
            for (state, _, _), ret in zip(episode, returns):
                targets[state].append(ret)
        theta = [x+lr*g/batch_size for x, g in zip(theta, gradients)]
        if use_baseline:
            for state, samples in enumerate(targets):
                if samples:
                    baseline[state] += 0.2*(sum(samples)/len(samples)-baseline[state])
    return {'seed': seed, 'return': expected_return(theta), 'logits': theta}


def bernoulli_gradient_moments(p, baseline):
    if not 0 < p < 1 or not math.isfinite(baseline):
        raise ValueError('p in (0,1) and finite baseline required')
    terms = [(1-p, (-p)*(-baseline)), (p, (1-p)*(1-baseline))]
    mean = sum(weight*g for weight, g in terms)
    return {'mean': mean, 'variance': sum(weight*(g-mean)**2 for weight, g in terms)}


def main():
    runs = {name: [train(seed, use_baseline=use) for seed in range(8)]
            for name, use in [('zero_baseline', False), ('learned_baseline', True)]}
    print(json.dumps({'initial_return': expected_return([0., 0., 0.]),
                     'optimal_return': 0.8, 'runs': runs,
                     'failures_below_0_7': {name: [r['seed'] for r in rows if r['return'] < 0.7]
                                          for name, rows in runs.items()},
                     'p_0_8_moments': {str(b): bernoulli_gradient_moments(0.8, b)
                                      for b in (0., 0.8, 0.2)}}, indent=2))


if __name__ == '__main__':
    main()
