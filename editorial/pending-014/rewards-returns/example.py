"""Original return arithmetic and explicit reward-transformation boundaries."""
import json
import math


def discount_check(gamma):
    if not math.isfinite(gamma) or not 0 <= gamma <= 1:
        raise ValueError('gamma must be in [0, 1]')


def discounted(rewards, gamma, bootstrap=0.0):
    discount_check(gamma)
    rewards = list(rewards)
    if not all(math.isfinite(r) for r in rewards) or not math.isfinite(bootstrap):
        raise ValueError('finite rewards and bootstrap required')
    value = bootstrap
    for reward in reversed(rewards):
        value = reward + gamma*value
    return value


def tail_bound(max_reward, gamma, horizon):
    discount_check(gamma)
    if gamma == 1 or not math.isfinite(max_reward) or max_reward < 0:
        raise ValueError('bounded rewards and gamma < 1 required')
    if type(horizon) is not int or horizon < 0:
        raise ValueError('nonnegative integer horizon required')
    return max_reward*gamma**horizon/(1-gamma)


def shape(rewards, potentials, gamma):
    rewards, potentials = list(rewards), list(potentials)
    discount_check(gamma)
    if len(potentials) != len(rewards)+1 or not all(math.isfinite(x) for x in rewards+potentials):
        raise ValueError('one finite potential per visited state required')
    shaped = [r+gamma*potentials[i+1]-potentials[i] for i,r in enumerate(rewards)]
    return dict(rewards=shaped, original=discounted(rewards,gamma),
                shaped=discounted(shaped,gamma),
                boundary=gamma**len(rewards)*potentials[-1]-potentials[0])


def demo():
    short, long = [2.0], [0.0, 0.0, 3.0]
    return dict(discounts=[dict(gamma=g,short=discounted(short,g),long=discounted(long,g)) for g in (0,.5,.9,1)],
                shifted_minus_one=dict(short=discounted([r-1 for r in short],.9),long=discounted([r-1 for r in long],.9)),
                scaled_two=dict(short=discounted([2*r for r in short],.9),long=discounted([2*r for r in long],.9)),
                continuing_shift=-1/(1-.9),
                zero_terminal_potential=shape([0,4],[2,1,0],.9),
                nonzero_terminal_potential=shape([0,4],[2,1,5],.9),
                cutoff_with_bootstrap=discounted([0],.9,bootstrap=4),
                cutoff_without_bootstrap=discounted([0],.9),
                constant_reward_tail=dict(actual=.9**10/(1-.9),bound=tail_bound(1,.9,10)))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
