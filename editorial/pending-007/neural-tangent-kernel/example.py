import numpy as np


def value_jacobian(theta, x):
    theta, x = np.asarray(theta, dtype=float), np.asarray(x, dtype=float)
    if theta.shape != (6,) or x.ndim != 1 or not 1 <= len(x) <= 16 or not np.isfinite(np.r_[theta, x]).all():
        raise ValueError('Use six finite parameters and 1 to 16 scalar inputs.')
    a, w, b = theta[:2], theta[2:4], theta[4:]
    hidden = np.tanh(x[:, None] * w + b)
    local = (1 - hidden ** 2) * a / np.sqrt(2)
    value = hidden @ a / np.sqrt(2)
    jac = np.column_stack((hidden / np.sqrt(2), local * x[:, None], local))
    return value, jac


def initial():
    return np.array([0.5, -0.8, 0.7, -1.0, 0.1, -0.2]), np.array([-1.0, 0.0, 1.0]), np.array([-1.0, 0.2, 1.0])


def train(steps=20, rate=0.2):
    if type(steps) is not int or not 0 <= steps <= 200 or not np.isfinite(rate) or not 0 < rate <= 1:
        raise ValueError('Use a bounded step count and positive learning rate at most 1.')
    theta0, x, y = initial()
    f0, j0 = value_jacobian(theta0, x)
    kernel = j0 @ j0.T
    delta, prediction, theta = np.zeros(6), f0.copy(), theta0.copy()
    trace = []
    for _ in range(steps):
        linear = f0 + j0 @ delta
        delta -= rate * j0.T @ (linear - y) / len(x)
        prediction -= rate * kernel @ (prediction - y) / len(x)
        nonlinear, jac = value_jacobian(theta, x)
        theta -= rate * jac.T @ (nonlinear - y) / len(x)
        actual, current_jac = value_jacobian(theta, x)
        trace.append((float(np.mean((prediction-y)**2)/2), float(np.mean((actual-y)**2)/2)))
    actual, current_jac = value_jacobian(theta, x)
    return f0 + j0 @ delta, prediction, actual, kernel, current_jac @ current_jac.T, trace


if __name__ == '__main__':
    linear, kernel_prediction, nonlinear, k0, kt, trace = train()
    print('initial kernel eigenvalues', np.linalg.eigvalsh(k0).round(9).tolist())
    print('linearized / kernel discrepancy', float(np.max(np.abs(linear - kernel_prediction))))
    print('linearized predictions', linear.round(9).tolist(), 'nonlinear predictions', nonlinear.round(9).tolist())
    print('20-step losses: linearized / nonlinear', [round(v, 9) for v in trace[-1]])
    print('kernel relative drift', round(float(np.linalg.norm(kt-k0)/np.linalg.norm(k0)), 9))
