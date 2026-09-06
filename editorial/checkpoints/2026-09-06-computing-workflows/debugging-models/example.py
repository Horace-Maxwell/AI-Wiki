import math
import numpy as np


def data(x, y):
    for a in (x, y):
        if type(a) is not np.ndarray or a.ndim != 1 or a.dtype != np.dtype('float64'):
            raise ValueError('one-dimensional float64 arrays required')
        if not np.isfinite(a).all():
            raise ValueError('finite data required')
    if x.shape != y.shape or not 1 <= len(x) <= 64:
        raise ValueError('matching nonempty arrays of at most 64 rows required')
    if np.any(np.abs(x) > 2) or np.any(np.abs(y) > 10):
        raise ValueError('teaching data bounds exceeded')
    return np.column_stack((np.ones(len(x)), x)), y.copy()


def fit_probe(x, y, steps=40, rate=.2, apply_update=True):
    a, target = data(x, y)
    if type(steps) is not int or not 0 <= steps <= 64:
        raise ValueError('steps must be an integer in [0,64]')
    if type(rate) not in (int, float) or not math.isfinite(rate) or not 0 <= rate <= 1:
        raise ValueError('rate must lie in [0,1]')
    if type(apply_update) is not bool:
        raise ValueError('apply_update must be bool')
    w = np.zeros(2)
    history = []
    for step in range(steps):
        residual = a @ w - target
        loss = float(residual @ residual / (2 * len(a)))
        gradient = a.T @ residual / len(a)
        proposal = -rate * gradient
        before = w.copy()
        if apply_update:
            w = w + proposal
        after_residual = a @ w - target
        history.append({'step': step,
            'loss_before': loss,
            'gradient_norm': float(np.linalg.norm(gradient)),
            'proposed_update_norm': float(np.linalg.norm(proposal)),
            'actual_update_norm': float(np.linalg.norm(w - before)),
            'loss_after': float(after_residual @ after_residual / (2 * len(a)))})
    residual = a @ w - target
    return {'weights': w, 'loss': float(residual @ residual / (2 * len(a))),
            'history': history, 'steps': steps}


def evaluate(weights, x, y):
    a, target = data(x, y)
    if type(weights) is not np.ndarray or weights.shape != (2,) or weights.dtype != np.dtype('float64'):
        raise ValueError('float64 intercept/slope pair required')
    if not np.isfinite(weights).all() or np.any(np.abs(weights) > 1e50):
        raise ValueError('finite bounded weights required')
    residual = a @ weights - target
    return float(residual @ residual / (2 * len(a)))


if __name__ == '__main__':
    x = np.array([-2.,-1.,1.,2.])
    y = 1 + 2*x
    hold_x = np.array([-1.5,.5])
    hold_y = 1 + 2*hold_x
    good = fit_probe(x, y)
    print('initial loss:', evaluate(np.zeros(2), x, y))
    print('good weights:', np.round(good['weights'], 6).tolist())
    print('good training loss:', round(good['loss'], 8))
    print('good held-out loss:', round(evaluate(good['weights'], hold_x, hold_y), 6))
    stalled = fit_probe(x, y, steps=1, apply_update=False)['history'][0]
    zero_rate = fit_probe(x, y, steps=1, rate=0)['history'][0]
    print('missing-update proposal / actual:', round(stalled['proposed_update_norm'], 6), stalled['actual_update_norm'])
    print('zero-rate gradient / proposal:', round(zero_rate['gradient_norm'], 6), zero_rate['proposed_update_norm'])
    high = fit_probe(x, y, steps=3, rate=1)
    print('large-rate losses:', [round(r['loss_after'], 6) for r in high['history']])
    reversed_labels = fit_probe(x, y[::-1])
    print('misaligned training / held-out:', round(reversed_labels['loss'], 8), round(evaluate(reversed_labels['weights'], hold_x, hold_y), 6))
    constant_feature = fit_probe(np.zeros_like(x), y)
    print('constant-feature training loss:', round(constant_feature['loss'], 6))
