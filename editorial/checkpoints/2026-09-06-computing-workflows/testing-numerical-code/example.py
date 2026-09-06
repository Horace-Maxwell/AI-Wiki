import math
import numpy as np


def finite_array(value, ndim):
    if type(value) is not np.ndarray or value.ndim != ndim or value.dtype != np.dtype('float64'):
        raise ValueError('expected a float64 ndarray of the stated rank')
    if not np.isfinite(value).all():
        raise ValueError('nonfinite values are outside this contract')
    return value.copy()


def tolerances(atol, rtol):
    for value in (atol, rtol):
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError('finite nonnegative tolerances required')


def assert_result(actual, reference, atol, rtol):
    tolerances(atol, rtol)
    a = finite_array(actual, 1)
    b = finite_array(reference, 1)
    if a.shape != b.shape:
        raise ValueError('shape mismatch')
    np.testing.assert_allclose(a, b, atol=atol, rtol=rtol, equal_nan=False)


def binary_loss_gradient(theta, x, y):
    w, a, target = finite_array(theta, 1), finite_array(x, 2), finite_array(y, 1)
    n, d = a.shape
    if not 1 <= n <= 64 or not 1 <= d <= 16 or w.shape != (d,) or target.shape != (n,):
        raise ValueError('incompatible or oversized teaching arrays')
    if np.any(np.abs(a) > 1000) or np.any(np.abs(w) > 10) or not np.isin(target, [0., 1.]).all():
        raise ValueError('coordinate, parameter or binary-label domain violation')
    sign = 2 * target - 1
    margin = sign * (a @ w)
    # exp(-abs(margin)) cannot overflow; underflow is allowed here.
    with np.errstate(under='ignore'):
        e = np.exp(-np.abs(margin))
        probability_wrong = np.where(margin >= 0, e / (1 + e), 1 / (1 + e))
        loss = np.logaddexp(0, -margin).mean()
    gradient = ((-sign * probability_wrong) @ a) / n
    return float(loss), gradient


def check_gradient(value_gradient, point, step, atol=1e-8, rtol=1e-6):
    w = finite_array(point, 1)
    tolerances(atol, rtol)
    if not 1 <= len(w) <= 16 or np.any(np.abs(w) > 1e6):
        raise ValueError('small finite parameter vector required')
    if type(step) not in (int, float) or not math.isfinite(step) or not 0 < step <= 1:
        raise ValueError('step must lie in (0,1]')
    def evaluate(v):
        loss, gradient = value_gradient(v.copy())
        if type(loss) not in (int, float) or not math.isfinite(loss):
            raise ValueError('callback loss must be a finite Python number')
        g = finite_array(gradient, 1)
        if g.shape != w.shape:
            raise ValueError('callback gradient shape mismatch')
        return float(loss), g
    _, analytic = evaluate(w)
    numeric = np.empty_like(w)
    for j in range(len(w)):
        plus, minus = w.copy(), w.copy()
        plus[j] += step
        minus[j] -= step
        if plus[j] == w[j] or minus[j] == w[j]:
            raise ValueError('step does not change this floating-point coordinate')
        high, _ = evaluate(plus)
        low, _ = evaluate(minus)
        numeric[j] = (high - low) / (2 * step)
    if not np.isfinite(numeric).all():
        raise ValueError('nonfinite finite-difference estimate')
    errors = np.abs(analytic - numeric)
    return {'analytic': analytic, 'numeric': numeric, 'absolute_error': errors,
            'passed': bool(np.all(errors <= atol + rtol * np.abs(numeric))),
            'evaluations': 1 + 2 * len(w)}


if __name__ == '__main__':
    x = np.array([[1,0],[0,1],[1,1],[-1,1]], dtype=np.float64)
    y = np.array([1,0,1,0], dtype=np.float64)
    f = lambda w: binary_loss_gradient(w, x, y)
    loss, gradient = f(np.zeros(2))
    print('zero loss:', round(loss, 12))
    print('zero gradient:', gradient.tolist())
    point = np.array([.25,-.5])
    print('step checks:', [check_gradient(f, point, h)['passed'] for h in (1e-4,1e-6)])
    def faulty(w):
        loss, gradient = f(w)
        return loss, -gradient
    print('sign mutant passes:', check_gradient(faulty, point, 1e-5)['passed'])
    print('callback evaluations:', check_gradient(f, point, 1e-5)['evaluations'])
    try:
        check_gradient(f, point, 1e-20)
    except ValueError:
        print('invisible step: rejected')
    large = binary_loss_gradient(np.array([1.]), np.array([[1000.]]), np.array([0.]))
    print('large wrong margin:', large[0], large[1].tolist())
    try:
        assert_result(np.ones(2), np.ones(1), 1e-8, 1e-6)
    except ValueError:
        print('broadcastable wrong shape: rejected')
    try:
        assert_result(np.array([np.nan]), np.array([np.nan]), 1e-8, 1e-6)
    except ValueError:
        print('matching NaNs: rejected')
