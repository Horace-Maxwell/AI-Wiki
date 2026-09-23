import math
import random
import statistics


def integer(x, name, minimum=0):
    if isinstance(x, bool) or not isinstance(x, int) or x < minimum:
        raise ValueError(name + ' must be an integer >= ' + str(minimum))
    return x


def finite(x, name, low=None, high=None):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(name + ' must be finite')
    if (low is not None and x < low) or (high is not None and x > high):
        raise ValueError(name + ' is outside its domain')
    return float(x)


def probabilities(values):
    p = [finite(v, 'probability', 0, 1) for v in values]
    if not p:
        raise ValueError('at least one arm is required')
    return p


class Bernoulli:
    """The learner receives only pull(action), never the mean vector."""
    def __init__(self, means, seed):
        self._means = probabilities(means)
        integer(seed, 'seed')
        self._streams = [random.Random(seed + 104729 * a) for a in range(len(means))]

    def pull(self, action):
        integer(action, 'action')
        if action >= len(self._means):
            raise ValueError('unknown action')
        return int(self._streams[action].random() < self._means[action])


def summary(values):
    if len(values) < 2:
        raise ValueError('at least two independent runs are needed for an SE')
    return dict(mean=statistics.mean(values), se=statistics.stdev(values) / math.sqrt(len(values)))

import numpy as np


class LinUCB:
    def __init__(self, arms, features, alpha=1., ridge=1.):
        integer(arms, 'arms', 1); integer(features, 'features', 1)
        self.alpha = finite(alpha, 'alpha', 0); ridge = finite(ridge, 'ridge', 0)
        if ridge <= 0: raise ValueError('ridge must be positive')
        self.A = np.repeat((ridge * np.eye(features))[None, :, :], arms, axis=0)
        self.b = np.zeros((arms, features))

    def features(self, x):
        v = np.asarray(x, dtype=float)
        if v.shape != self.b.shape or not np.isfinite(v).all(): raise ValueError('one finite feature vector per arm required')
        return v

    def scores(self, x, explore=True):
        x = self.features(x); values = []
        for a, v in enumerate(x):
            theta = np.linalg.solve(self.A[a], self.b[a]); z = np.linalg.solve(self.A[a], v)
            variance = float(v @ z)
            if variance < -1e-10: raise ArithmeticError('positive-definite quadratic form failed')
            values.append(float(v @ theta) + (self.alpha * math.sqrt(max(0., variance)) if explore else 0.))
        return values

    def select(self, x, explore=True):
        return int(np.argmax(self.scores(x, explore)))

    def observe(self, action, x, reward):
        integer(action, 'action'); x = self.features(x); reward = finite(reward, 'reward', 0, 1)
        if action >= len(self.b): raise ValueError('unknown action')
        v = x[action]; self.A[action] += np.outer(v, v); self.b[action] += reward * v


def features(context):
    integer(context, 'context')
    if context not in (0, 1): raise ValueError('unknown context')
    v = [0., 0.]; v[context] = 1.
    return [list(v), list(v)]


def train(steps=2000, seed=0):
    integer(steps, 'steps', 1); integer(seed, 'seed')
    means = [[.8, .3], [.2, .9]]; contexts = random.Random(seed + 700001)
    envs = [Bernoulli(row, seed + 1009 * c) for c, row in enumerate(means)]
    learner = LinUCB(2, 2); loss = 0.; counts = [[0, 0], [0, 0]]
    for _ in range(steps):
        c = contexts.randrange(2); x = features(c); a = learner.select(x)
        learner.observe(a, x, envs[c].pull(a)); counts[c][a] += 1
        loss += max(means[c]) - means[c][a]
    policy = [learner.select(features(c), explore=False) for c in range(2)]
    return dict(policy=policy, counts=counts, pseudoregret=loss,
                A=learner.A.tolist(), b=learner.b.tolist(),
                predictions=[learner.scores(features(c), explore=False) for c in range(2)],
                known_model_policy_value=sum(means[c][policy[c]] for c in range(2)) / 2)


def logged_events(size, seed):
    integer(size, 'size'); integer(seed, 'seed')
    rng = random.Random(seed + 700001); logger = random.Random(seed + 900001)
    means = [[.8, .3], [.2, .9]]; envs = [Bernoulli(row, seed + c * 1009) for c, row in enumerate(means)]
    for _ in range(size):
        c = rng.randrange(2); a = logger.randrange(2)
        yield c, a, envs[c].pull(a)


def replay(policy, events, accepted_target):
    integer(accepted_target, 'accepted_target', 1)
    if len(policy) != 2: raise ValueError('need two binary actions')
    for a in policy:
        integer(a, 'policy action')
        if a not in (0, 1): raise ValueError('unknown policy action')
    accepted = 0; total = 0.; scans = 0
    for c, a, r in events:
        integer(c, 'context'); integer(a, 'action'); r = finite(r, 'reward', 0, 1)
        if c not in (0, 1) or a not in (0, 1): raise ValueError('invalid logged event')
        scans += 1
        if a == policy[c]:
            accepted += 1; total += r
            if accepted == accepted_target: return dict(accepted=accepted, scanned=scans, mean=total / accepted)
    raise RuntimeError(f'log exhausted after {scans} rows with only {accepted} matches')


def demo():
    runs = [train(seed=s) for s in range(12)]; policy = runs[0]['policy']
    # This is fresh uniform logging, independent of training and policy selection.
    evaluations = [replay(policy, logged_events(5000, 10000 + s), 400) for s in range(30)]
    return dict(horizon=2000, seeds=list(range(12)), pseudoregret=summary([r['pseudoregret'] for r in runs]),
                single_seed=runs[0], best_context_free_value=.6, context_oracle_value=.85,
                replay=dict(policy=policy, target=400, seeds=list(range(10000, 10030)),
                            reward=summary([r['mean'] for r in evaluations]),
                            scans=summary([r['scanned'] for r in evaluations])),
                biased_match_example=dict(target_value=.85, accepted_context_weights=[.9, .1], match_mean=.81))


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
