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


class BetaAgent:
    def __init__(self, arms, seed, prior=(1., 1.)):
        integer(arms, 'arms', 1); integer(seed, 'seed')
        if len(prior) != 2: raise ValueError('need two prior parameters')
        a, b = [finite(x, 'prior', 0) for x in prior]
        if min(a, b) <= 0: raise ValueError('prior parameters must be positive')
        self.alpha = [a] * arms; self.beta = [b] * arms; self.rng = random.Random(seed)

    def select(self, method='sample'):
        if method == 'sample': values = [self.rng.betavariate(a, b) for a, b in zip(self.alpha, self.beta)]
        elif method == 'mean': values = [a / (a + b) for a, b in zip(self.alpha, self.beta)]
        else: raise ValueError('unknown posterior decision rule')
        best = max(values)
        return self.rng.choice([i for i, v in enumerate(values) if v == best])

    def observe(self, action, reward):
        integer(action, 'action'); reward = finite(reward, 'Bernoulli reward', 0, 1)
        if action >= len(self.alpha) or reward not in (0., 1.): raise ValueError('need an existing arm and a binary reward')
        self.alpha[action] += reward; self.beta[action] += 1 - reward

    def moments(self):
        return [dict(mean=a / (a + b), variance=a * b / ((a + b)**2 * (a + b + 1))) for a, b in zip(self.alpha, self.beta)]


def run(seed, method='sample', steps=800):
    integer(steps, 'steps', 1); means = [.25, .45, .7]; env = Bernoulli(means, seed)
    agent = BetaAgent(3, seed + 1000003); counts = [0] * 3; loss = 0.
    for _ in range(steps):
        a = agent.select(method); r = env.pull(a); agent.observe(a, r)
        counts[a] += 1; loss += max(means) - means[a]
    return dict(counts=counts, alpha=agent.alpha, beta=agent.beta, moments=agent.moments(), pseudoregret=loss)


def demo():
    toy = BetaAgent(2, 51); toy.observe(0, 1)
    selected = [toy.select() for _ in range(20000)]
    comparisons = {name: summary([run(s, name)['pseudoregret'] for s in range(30)]) for name in ['sample', 'mean']}
    return dict(horizon=800, seeds=list(range(30)), comparisons=comparisons,
                posterior_example=dict(alpha=toy.alpha, beta=toy.beta, moments=toy.moments(),
                                       draws=20000, sampled_probability_arm0=selected.count(0) / len(selected),
                                       exact_probability_arm0=2 / 3), single_seed=run(0))


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
