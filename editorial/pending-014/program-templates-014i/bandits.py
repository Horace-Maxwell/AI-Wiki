

class RunningMeans:
    def __init__(self, arms):
        integer(arms, 'arms', 1)
        self.counts = [0] * arms; self.values = [0.] * arms

    def observe(self, action, reward):
        integer(action, 'action'); reward = finite(reward, 'reward', 0, 1)
        if action >= len(self.values): raise ValueError('unknown action')
        self.counts[action] += 1
        self.values[action] += (reward - self.values[action]) / self.counts[action]


def audit(actions, rewards, means):
    means = probabilities(means)
    if len(actions) != len(rewards): raise ValueError('unaligned feedback')
    counts = [0] * len(means); gaps = [max(means) - x for x in means]
    total = 0.; selected_expectation = 0.; path = []
    for a, r in zip(actions, rewards):
        integer(a, 'action'); r = finite(r, 'reward', 0, 1)
        if a >= len(means): raise ValueError('unknown action')
        counts[a] += 1; total += r; selected_expectation += means[a]
        path.append(dict(action=a, observed=r, gap=gaps[a]))
    pseudo = math.fsum(n * gap for n, gap in zip(counts, gaps))
    noise = total - selected_expectation
    return dict(counts=counts, reward=total, selected_mean_sum=selected_expectation,
                pseudoregret=pseudo, observed_shortfall=len(actions) * max(means) - total,
                reward_noise=noise, path=path)


def demo():
    means = [.25, .45, .7]; actions = [0, 1, 2, 2, 0, 2]
    rewards = [1, 0, 1, 1, 0, 1]; estimator = RunningMeans(3)
    for a, r in zip(actions, rewards): estimator.observe(a, r)
    lucky = audit([2] * 3, [1] * 3, means)
    traces = []
    for seed in range(40):
        env = Bernoulli(means, seed); seq = [i % 3 for i in range(600)]
        traces.append(audit(seq, [env.pull(a) for a in seq], means))
    return dict(hand=audit(actions, rewards, means), estimates=estimator.values,
                lucky=lucky, horizon=600, seeds=list(range(40)),
                observed_shortfall=summary([x['observed_shortfall'] for x in traces]),
                pseudoregret=summary([x['pseudoregret'] for x in traces]))
