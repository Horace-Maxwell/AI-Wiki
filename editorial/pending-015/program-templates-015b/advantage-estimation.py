"""Finite GAE with separate bootstrap and trace-continuation masks."""
import json
import math


def gae(rewards, values, next_values, terminated, truncated, gamma=0.9, lam=0.8):
    n = len(rewards)
    if not all(len(x) == n for x in (values, next_values, terminated, truncated)):
        raise ValueError('transition arrays must have equal lengths')
    if not 0 <= gamma <= 1 or not 0 <= lam <= 1:
        raise ValueError('gamma and lambda must lie in [0,1]')
    if not all(math.isfinite(x) for seq in (rewards, values, next_values) for x in seq):
        raise ValueError('finite rewards and values required')
    if not all(type(x) is bool for seq in (terminated, truncated) for x in seq):
        raise ValueError('termination flags must be booleans')
    deltas = [r+(0. if end else gamma*nv)-v
              for r, v, nv, end in zip(rewards, values, next_values, terminated)]
    advantages, carry = [0.]*n, 0.
    for t in reversed(range(n)):
        continuation = not (terminated[t] or truncated[t])
        carry = deltas[t] + (gamma*lam*carry if continuation else 0.)
        advantages[t] = carry
    return {'deltas': deltas, 'advantages': advantages,
            'value_targets': [a+v for a, v in zip(advantages, values)]}


def main():
    args = ([1., 2., 3.], [0.2, 0.4, 0.6], [0.4, 0.6, 0.8], [False]*3, [False, False, True])
    print(json.dumps({'fragment': gae(*args), 'lambda_one': gae(*args, lam=1.),
                     'terminal': gae([2.], [0.4], [10.], [True], [False]),
                     'time_limit': gae([2.], [0.4], [10.], [False], [True]),
                     'reset_boundary': gae([1., 100.], [0., 0.], [2., 0.],
                                           [False, True], [True, False])}, indent=2))


if __name__ == '__main__':
    main()
