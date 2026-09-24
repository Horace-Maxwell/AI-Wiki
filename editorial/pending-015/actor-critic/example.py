"""Finite episodic tabular actor-critic; not the Konda convergence algorithm."""
import json
import math
import random


def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))


def td_error(reward, value, next_value, terminated, gamma=0.9):
    if not all(math.isfinite(x) for x in (reward, value, next_value, gamma)) or not 0 <= gamma <= 1:
        raise ValueError('finite values and gamma in [0,1] required')
    return reward + (0. if terminated else gamma*next_value) - value


def collect(theta, values, rng):
    """Freeze both tables throughout the two-step episode."""
    p0 = sigmoid(theta[0])
    a0 = int(rng.random() < p0)
    branch = 1+a0
    p1 = sigmoid(theta[branch])
    a1 = int(rng.random() < p1)
    d0 = td_error(-0.1*a0, values[0], values[branch], False)
    d1 = td_error(float(a1) if a0 else 0.4*(1-a1), values[branch], 0., True)
    return [(0, a0-p0, d0), (branch, a1-p1, d1)]


def train(seed=0, episodes=6000, actor_lr=0.08, critic_lr=0.15):
    if episodes < 0 or not all(math.isfinite(x) and x > 0 for x in (actor_lr, critic_lr)):
        raise ValueError('nonnegative episodes and positive finite rates required')
    theta, values, rng = [0., 0., 0.], [0., 0., 0.], random.Random(seed)
    for _ in range(episodes):
        updates = collect(theta, values, rng)
        for t, (state, score, delta) in enumerate(updates):
            theta[state] += actor_lr*0.9**t*score*delta
            # Semi-gradient TD: target and actor advantage are not differentiated.
            values[state] += critic_lr*delta
    p0, left, right = map(sigmoid, theta)
    value = (1-p0)*0.9*0.4*(1-left)+p0*(-0.1+0.9*right)
    exact_v = [value, 0.4*(1-left), right]
    return {'seed': seed, 'return': value, 'logits': theta, 'critic': values,
            'exact_values': exact_v, 'critic_max_error': max(abs(x-y) for x, y in zip(values, exact_v))}


def main():
    runs = [train(seed) for seed in range(8)]
    print(json.dumps({'initial_return': 0.265, 'optimal_return': 0.8, 'runs': runs,
                     'failures_below_0_7': [r['seed'] for r in runs if r['return'] < 0.7],
                     'boundary': {'terminal': td_error(2., 0.4, 10., True),
                                  'time_limit': td_error(2., 0.4, 10., False)}}, indent=2))


if __name__ == '__main__':
    main()
