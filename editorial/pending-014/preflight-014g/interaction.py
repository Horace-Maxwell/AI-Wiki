"""Learn among three fixed policies through a synthetic environment interface."""
import json
import math
import random


class Arcade:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.state = 2

    def reset(self):
        self.state = 0
        return self.state

    def step(self, action):
        if type(action) is not int or action not in (0, 1) or self.state == 2:
            raise ValueError('valid action and a nonterminal state required')
        if self.state == 0:
            self.state, reward = (2, 2.0) if action == 0 else (1, 0.0)
        elif action == 0:
            self.state, reward = 2, 4.0
        else:
            u = self.rng.random()
            self.state = 0 if u < .4 else 1 if u < .8 else 2
            reward = 1.6
        return self.state, reward, self.state == 2


def rollout(env, policy, gamma=.9, horizon=100):
    if len(policy) != 2 or any(type(a) is not int or a not in (0, 1) for a in policy):
        raise ValueError('one deterministic action for each nonterminal state')
    if not math.isfinite(gamma) or not 0 <= gamma < 1:
        raise ValueError('discount must be in [0, 1)')
    if type(horizon) is not int or horizon < 1:
        raise ValueError('positive integer horizon required')
    state, total, weight, trace = env.reset(), 0.0, 1.0, []
    for _ in range(horizon):
        action = policy[state]
        next_state, reward, terminated = env.step(action)
        trace.append([state, action, reward, next_state])
        total += weight * reward
        weight *= gamma
        state = next_state
        if terminated:
            break
    return dict(return_=total, steps=len(trace), terminated=terminated,
                truncated=not terminated, trace=trace)


def search(env, policies, episodes_per_policy=200):
    if not policies or type(episodes_per_policy) is not int or episodes_per_policy < 1:
        raise ValueError('candidate policies and a positive sample count required')
    means, counts = [0.0]*len(policies), [0]*len(policies)
    steps, truncated, history = 0, 0, []
    for round_ in range(episodes_per_policy):
        for i, policy in enumerate(policies):
            sample = rollout(env, policy)
            counts[i] += 1
            means[i] += (sample['return_']-means[i])/counts[i]
            steps += sample['steps']
            truncated += sample['truncated']
        if round_+1 in (1, 5, 20, 50, episodes_per_policy):
            history.append(dict(episodes_per_policy=round_+1, means=means.copy()))
    best = max(range(len(policies)), key=lambda i: (means[i], -i))
    return dict(selected=best, means=means, counts=counts, environment_steps=steps,
                truncated_episodes=truncated, history=history)


def demo():
    policies = [[0, 0], [1, 0], [1, 1]]
    learned = search(Arcade(41), policies)
    test_env = Arcade(43)
    samples = [rollout(test_env, policies[learned['selected']]) for _ in range(2000)]
    return dict(policies=policies, training=learned,
                heldout_seed_mean=sum(x['return_'] for x in samples)/len(samples),
                heldout_truncated=sum(x['truncated'] for x in samples),
                example_trajectory=rollout(Arcade(17), policies[2]),
                # Model-derived reference kept outside the learning function.
                model_reference=[2.0, 3.6, .9*1.6/(1-.4*.9-.4*.9**2)],
                max_100_step_omitted_return=4*.9**100/(1-.9))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
