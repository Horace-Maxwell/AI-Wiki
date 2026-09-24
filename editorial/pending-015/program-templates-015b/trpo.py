"""Small exact-distribution TRPO update for a shared-feature contextual bandit.

No trajectory importance correction, neural network, or benchmark claim.
The candidate is accepted only after measuring old||new KL and surrogate gain.
"""
import json
import math

FEATURES = ((1., -1.), (1., 0.25), (1., 1.))
WEIGHTS = (0.3, 0.4, 0.3)
REWARDS = ((1., 0.), (0., 1.), (0., 1.))


def dot(a, b):
    if len(a) != len(b):
        raise ValueError('vector dimensions differ')
    return sum(x*y for x, y in zip(a, b))


def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))


def softplus(x):
    return max(x, 0.)+math.log1p(math.exp(-abs(x)))


def old_new_kl(old_logit, new_logit):
    # KL(Bernoulli(sigmoid(old)) || Bernoulli(sigmoid(new))).
    p = sigmoid(old_logit)
    sigmoid(new_logit)  # Validate finite input.
    return softplus(new_logit)-softplus(old_logit)-p*(new_logit-old_logit)


def batch(theta):
    rows = []
    for x, w, (r0, r1) in zip(FEATURES, WEIGHTS, REWARDS):
        old_logit = dot(theta, x)
        p = sigmoid(old_logit)
        value = (1-p)*r0+p*r1
        rows.append((x, w, old_logit, r0-value, r1-value))
    return tuple(rows)


def surrogate(theta, rows):
    return sum(w*((1-sigmoid(dot(theta, x)))*a0+sigmoid(dot(theta, x))*a1)
               for x, w, _, a0, a1 in rows)


def mean_kl(theta, rows):
    return sum(w*old_new_kl(old, dot(theta, x)) for x, w, old, _, _ in rows)


def gradient(rows):
    n = len(rows[0][0])
    return [sum(w*sigmoid(old)*(1-sigmoid(old))*(a1-a0)*x[j]
                for x, w, old, a0, a1 in rows) for j in range(n)]


def fisher_product(vector, rows, damping=0.01):
    if not math.isfinite(damping) or damping < 0:
        raise ValueError('nonnegative finite damping required')
    result = [damping*v for v in vector]
    for x, w, old, _, _ in rows:
        p = sigmoid(old)
        scale = w*p*(1-p)*dot(x, vector)
        result = [r+scale*xi for r, xi in zip(result, x)]
    return result


def conjugate_gradient(product, b, max_iter=20, tolerance=1e-12):
    if max_iter < 1 or not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError('positive iteration count and tolerance required')
    if not b or not all(math.isfinite(x) for x in b):
        raise ValueError('nonempty finite right hand side required')
    x, r, p = [0.]*len(b), list(b), list(b)
    rr = dot(r, r)
    if rr <= tolerance**2:
        return x
    for _ in range(max_iter):
        hp = product(p)
        curvature = dot(p, hp)
        if not math.isfinite(curvature) or curvature <= 0:
            raise ValueError('nonpositive or nonfinite search curvature')
        alpha = rr/curvature
        x = [xi+alpha*pi for xi, pi in zip(x, p)]
        r = [ri-alpha*hi for ri, hi in zip(r, hp)]
        new_rr = dot(r, r)
        if new_rr <= tolerance**2:
            return x
        p = [ri+new_rr/rr*pi for ri, pi in zip(r, p)]
        rr = new_rr
    return x


def trust_step(theta, rows, limit=0.01, damping=0.01, backtracks=12):
    if not math.isfinite(limit) or limit <= 0 or backtracks < 0:
        raise ValueError('positive finite KL limit and nonnegative backtracks required')
    if not rows or any(len(x) != len(theta) or abs(old-dot(theta, x)) > 1e-12
                       for x, _, old, _, _ in rows):
        raise ValueError('rows must describe this old policy')
    g = gradient(rows)
    if dot(g, g) < 1e-24:
        return list(theta), {'accepted': False, 'reason': 'zero_gradient', 'kl': 0., 'gain': 0.}
    product = lambda v: fisher_product(v, rows, damping)
    direction = conjugate_gradient(product, g)
    quadratic = dot(direction, product(direction))
    if not math.isfinite(quadratic) or quadratic <= 0:
        raise ValueError('invalid quadratic model')
    scale = math.sqrt(2*limit/quadratic)
    old_objective = surrogate(theta, rows)
    for index in range(backtracks):
        fraction = 0.5**index
        candidate = [old+fraction*scale*d for old, d in zip(theta, direction)]
        kl = mean_kl(candidate, rows)
        gain = surrogate(candidate, rows)-old_objective
        if math.isfinite(kl) and math.isfinite(gain) and kl <= limit and gain > 0:
            return candidate, {'accepted': True, 'fraction': fraction, 'kl': kl, 'gain': gain}
    return list(theta), {'accepted': False, 'reason': 'line_search_failed', 'kl': 0., 'gain': 0.}


def expected_return(theta):
    return sum(w*((1-sigmoid(dot(theta, x)))*r0+sigmoid(dot(theta, x))*r1)
               for x, w, (r0, r1) in zip(FEATURES, WEIGHTS, REWARDS))


def main():
    theta, history = [0., 0.], []
    for _ in range(12):
        theta, info = trust_step(theta, batch(theta))
        history.append(dict(info, value=expected_return(theta), logits=list(theta)))
    rare = old_new_kl(0., math.log(99.))
    print(json.dumps({'initial_return': 0.5, 'history': history,
                     'rare_state': {'mean_kl': 0.001*rare, 'max_kl': rare},
                     'direction': {'old_0_8_new_0_5': old_new_kl(math.log(4.), 0.),
                                   'old_0_5_new_0_8': old_new_kl(0., math.log(4.))}}, indent=2))


if __name__ == '__main__':
    main()
