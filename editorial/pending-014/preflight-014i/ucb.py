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


class UCB1:
    def __init__(self, arms):
        integer(arms, 'arms', 1)
        self.counts = [0] * arms; self.values = [0.] * arms

    def scores(self):
        n = sum(self.counts)
        if not all(self.counts): raise ValueError('initialize every arm before computing finite scores')
        return [q + math.sqrt(2 * math.log(n) / count) for q, count in zip(self.values, self.counts)]

    def select(self):
        for a, count in enumerate(self.counts):
            if not count: return a
        scores = self.scores()
        return max(range(len(scores)), key=scores.__getitem__)

    def observe(self, action, reward):
        integer(action, 'action'); reward = finite(reward, 'reward', 0, 1)
        if action >= len(self.values): raise ValueError('unknown action')
        self.counts[action] += 1; self.values[action] += (reward - self.values[action]) / self.counts[action]


def regret_bound(means, horizon):
    means = probabilities(means); integer(horizon, 'horizon', len(means))
    gaps = [max(means) - x for x in means]
    return 8 * math.log(horizon) * sum(1 / g for g in gaps if g > 0) + (1 + math.pi**2 / 3) * sum(gaps)


def run(seed, steps=800):
    integer(steps, 'steps', 3); means = [.25, .45, .7]; env = Bernoulli(means, seed)
    agent = UCB1(3); loss = 0.; rows = []
    for t in range(steps):
        scores = agent.scores() if all(agent.counts) else None
        a = agent.select(); r = env.pull(a)
        if t < 12: rows.append(dict(completed=t, counts=list(agent.counts), means=list(agent.values), scores=scores, action=a, reward=r))
        agent.observe(a, r); loss += max(means) - means[a]
    return dict(counts=agent.counts, estimates=agent.values, pseudoregret=loss, early=rows)


def demo():
    runs = [run(s) for s in range(30)]; n = 100
    means = [.55, .4]; counts = [90, 10]
    return dict(horizon=800, seeds=list(range(30)), pseudoregret=summary([x['pseudoregret'] for x in runs]),
                theorem_expected_bound=regret_bound([.25, .45, .7], 800), trivial_path_bound=800 * .45,
                index_example=dict(completed=n, counts=counts, estimates=means,
                                   radii=[math.sqrt(2 * math.log(n) / c) for c in counts],
                                   scores=[q + math.sqrt(2 * math.log(n) / c) for q, c in zip(means, counts)]),
                single_seed=runs[0])


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
