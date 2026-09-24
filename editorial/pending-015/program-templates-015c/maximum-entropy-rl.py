"""Exact finite-action soft control; all rewards and transitions are synthetic."""
import json
import math


def soft_value(q, alpha):
    if not q or not math.isfinite(alpha) or alpha <= 0 or not all(math.isfinite(v) for v in q):
        raise ValueError('nonempty finite Q and positive finite temperature required')
    m = max(q)
    return m + alpha*math.log(sum(math.exp((v-m)/alpha) for v in q))


def policy(q, alpha):
    soft_value(q, alpha)  # Validate the same contract.
    m = max(q)
    weights = [math.exp((v-m)/alpha) for v in q]
    return [v/sum(weights) for v in weights]


def entropy(p):
    if not p or any(not math.isfinite(x) or x < 0 for x in p) or not math.isclose(sum(p), 1.0, abs_tol=1e-12):
        raise ValueError('probabilities must be finite, nonnegative and sum to one')
    return -sum(x*math.log(x) for x in p if x > 0)


# State 0: stay for reward .2, or enter state 1 for reward 0.
# State 1: either action gives .4 and returns to state 0.
REWARDS = ((0.2, 0.0), (0.4, 0.4))
NEXT = ((0, 1), (0, 0))


def backup(v, alpha, gamma=0.9):
    if len(v) != 2 or not 0 <= gamma < 1:
        raise ValueError('two states and discount in [0,1) required')
    q = [[REWARDS[s][a]+gamma*v[NEXT[s][a]] for a in range(2)] for s in range(2)]
    return [soft_value(row, alpha) for row in q], q


def solve(alpha, gamma=0.9, tolerance=1e-11):
    if not 0 <= gamma < 1 or not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError('invalid discount/tolerance')
    v = [0.0, 0.0]
    for iterations in range(1, 100001):
        nv, _ = backup(v, alpha, gamma)
        residual = max(abs(a-b) for a, b in zip(v, nv))
        v = nv
        if residual <= tolerance:
            break
    else:
        raise RuntimeError('iteration limit')
    nv, q = backup(v, alpha, gamma)
    return {'alpha':alpha, 'value':v, 'policy':[policy(row, alpha) for row in q],
            'residual':max(abs(a-b) for a,b in zip(v,nv)), 'iterations':iterations}


if __name__ == '__main__':
    print(json.dumps([solve(a) for a in (0.01, 0.1, 0.5, 1.0)], sort_keys=True))
