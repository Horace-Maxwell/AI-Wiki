"""PPO-Clip on a sampled Bernoulli bandit with a fixed old-policy batch.

Known value p_old supplies the baseline, isolating the policy update mechanics.
Exact KL stopping is a teaching convenience; an overshoot is not rolled back.
"""
import json
import math
import random


def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))


def softplus(x):
    return max(x, 0.)+math.log1p(math.exp(-abs(x)))


def log_probability(theta, action):
    if action not in (0, 1):
        raise ValueError('binary action required')
    sigmoid(theta)
    return -softplus(-theta) if action else -softplus(theta)


def clipped_term(ratio, advantage, epsilon=0.2):
    if not math.isfinite(ratio) or ratio < 0 or not math.isfinite(advantage) or not 0 < epsilon < 1:
        raise ValueError('finite nonnegative ratio, finite advantage and epsilon in (0,1) required')
    clipped = max(1-epsilon, min(1+epsilon, ratio))
    return min(ratio*advantage, clipped*advantage)


def objective_gradient(theta, rows, epsilon=0.2):
    """Rows are (action, old log-probability, fixed advantage).

At the clipping kink this chooses the slope from the unclipped side.
It does not differentiate through the old policy or the advantage.
"""
    if not rows:
        raise ValueError('nonempty on-policy batch required')
    p, total, grad = sigmoid(theta), 0., 0.
    for action, old_logp, advantage in rows:
        if not math.isfinite(old_logp) or old_logp > 0:
            raise ValueError('finite nonpositive old log-probability required')
        ratio = math.exp(log_probability(theta, action)-old_logp)
        total += clipped_term(ratio, advantage, epsilon)
        flat = (advantage > 0 and ratio > 1+epsilon) or (advantage < 0 and ratio < 1-epsilon)
        if not flat:
            grad += advantage*ratio*(action-p)
    return total/len(rows), grad/len(rows)


def collect(theta, rng, size=64):
    if size < 1:
        raise ValueError('positive batch size required')
    p = sigmoid(theta)
    return tuple((action, log_probability(theta, action), action-p)
                 for action in (int(rng.random() < p) for _ in range(size)))


def old_new_kl(old, new):
    p = sigmoid(old)
    sigmoid(new)
    return softplus(new)-softplus(old)-p*(new-old)


def update(old, rows, epochs=10, lr=1., epsilon=0.2, target_kl=0.02):
    if epochs < 0 or not math.isfinite(lr) or lr <= 0 or not math.isfinite(target_kl) or target_kl <= 0:
        raise ValueError('nonnegative epochs, positive finite learning rate and KL target required')
    if any(abs(log_probability(old, a)-lp) > 1e-12 for a, lp, _ in rows):
        raise ValueError('batch old probabilities do not match the old policy')
    theta, steps = old, 0
    for _ in range(epochs):
        if old_new_kl(old, theta) > target_kl:
            break
        _, grad = objective_gradient(theta, rows, epsilon)
        theta += lr*grad
        steps += 1
    ratios = [math.exp(log_probability(theta, a)-lp) for a, lp, _ in rows]
    return theta, {'steps': steps, 'kl': old_new_kl(old, theta),
                   'min_ratio': min(ratios), 'max_ratio': max(ratios)}


def train(seed=0, cycles=30):
    if cycles < 0:
        raise ValueError('nonnegative cycles required')
    rng, theta, history = random.Random(seed), 0., []
    for _ in range(cycles):
        old = theta
        rows = collect(old, rng)
        theta, report = update(old, rows)
        history.append(report)
    return {'seed': seed, 'return': sigmoid(theta), 'logit': theta,
            'overshoot_cycles': sum(row['kl'] > 0.02 for row in history),
            'last_batch': history[-1] if history else None}


def main():
    runs = [train(seed) for seed in range(8)]
    theta, overshoot = update(0., ((1, -math.log(2.), 1.),), lr=10., epochs=10)
    print(json.dumps({'initial_return': 0.5, 'runs': runs,
                     'failures_below_0_9': [r['seed'] for r in runs if r['return'] < 0.9],
                     'one_step_overshoot': dict(overshoot, logit=theta),
                     'sign_cases': {str(a): [clipped_term(r, a) for r in (0.7, 1., 1.3)]
                                    for a in (-2., 0., 2.)}}, indent=2))


if __name__ == '__main__':
    main()
