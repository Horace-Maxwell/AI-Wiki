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


def action_probabilities(estimates, epsilon):
    q = [finite(x, 'estimate') for x in estimates]
    epsilon = finite(epsilon, 'epsilon', 0, 1)
    if not q:
        raise ValueError('empty estimates')
    best = max(q); winners = [a for a, value in enumerate(q) if value == best]
    return [epsilon / len(q) + ((1 - epsilon) / len(winners) if a in winners else 0) for a in range(len(q))]


def schedule(name, step):
    integer(step, 'step', 1)
    if name == 'greedy': return 0.0
    if name == 'constant': return 0.1
    if name == 'slow': return 1 / math.sqrt(step)
    if name == 'fast': return 1 / step**2
    raise ValueError('unknown schedule')


def run(name, steps=800, seed=0):
    integer(steps, 'steps', 3); integer(seed, 'seed')
    means = [.25, .45, .7]; env = Bernoulli(means, seed)
    rng = random.Random(seed + 1000003); counts = [0] * 3; q = [0.] * 3
    loss = 0.; reward = 0; curve = []
    for t in range(1, steps + 1):
        eps = schedule(name, t)
        a = t - 1 if t <= 3 else rng.choices(range(3), weights=action_probabilities(q, eps))[0]
        r = env.pull(a); counts[a] += 1; q[a] += (r - q[a]) / counts[a]
        reward += r; loss += max(means) - means[a]
        if t in [3, 20, 100, 400, steps]: curve.append(dict(step=t, pseudoregret=loss))
    return dict(counts=counts, estimates=q, reward=reward, pseudoregret=loss, curve=curve)


def demo():
    comparisons = {}
    for name in ['greedy', 'constant', 'slow', 'fast']:
        runs = [run(name, seed=s) for s in range(30)]
        comparisons[name] = dict(pseudoregret=summary([r['pseudoregret'] for r in runs]), reward=summary([r['reward'] for r in runs]))
    # Separate authored path: deterministic arm .4, better Bernoulli .8 fails on first try.
    q = [.4, 0.]; counts = [1, 1]; actions = []
    for _ in range(20):
        a = max(range(2), key=q.__getitem__); actions.append(a)
        counts[a] += 1; q[a] += (.4 - q[a]) / counts[a]
    return dict(horizon=800, seeds=list(range(30)), comparisons=comparisons,
                policy=action_probabilities([.2, .5, .5], .3),
                constant_exploration_floor=.1 / 3 * (.7 - .25 + .7 - .45),
                lock=dict(actions=actions, estimates=q, counts=counts, initial_bad_event_probability=.2),
                single_seed=run('constant', seed=0))


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
