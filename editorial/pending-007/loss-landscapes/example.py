import numpy as np


def loss(point):
    a, b = np.asarray(point, dtype=float)
    return float((a * b - 1) ** 2 / 2)


def gradient(point):
    a, b = np.asarray(point, dtype=float)
    return (a * b - 1) * np.array([b, a])


def hessian(point):
    a, b = np.asarray(point, dtype=float)
    return np.array([[b * b, 2 * a * b - 1], [2 * a * b - 1, a * a]])


def rescale(point, scale):
    point = np.asarray(point, dtype=float)
    if point.shape != (2,) or not np.isfinite(point).all() or not np.isfinite(scale) or not 0.01 <= scale <= 100:
        raise ValueError('Use two finite parameters and a positive bounded scale.')
    return point * np.array([scale, 1 / scale])


def surface(point, axis, relative=False):
    point, axis = np.asarray(point, dtype=float), np.asarray(axis, dtype=float)
    if point.shape != (2,) or axis.ndim != 1 or not 1 <= len(axis) <= 65 or not np.isfinite(np.r_[point, axis]).all():
        raise ValueError('Use a finite point and 1 to 65 slice coordinates.')
    scales = np.abs(point) if relative else np.ones(2)
    return np.array([[loss(point + scales * [u, v]) for u in axis] for v in axis])


if __name__ == '__main__':
    base, stretched = np.array([1.0, 1.0]), rescale([1, 1], 10)
    axis = np.linspace(-0.1, 0.1, 9)
    for point in (base, stretched):
        print('parameters', point.tolist(), 'product', float(np.prod(point)),
              'Hessian eigenvalues', np.linalg.eigvalsh(hessian(point)).round(9).tolist())
        print('absolute b perturbation loss', round(loss(point + [0, 0.1]), 9),
              'relative b perturbation loss', round(loss(point + [0, 0.1 * abs(point[1])]), 9))
    print('relative surface difference', float(np.max(np.abs(surface(base, axis, True) - surface(stretched, axis, True)))))
    tangent = np.array([1.0, -1.0])
    print('zero-curvature tangent: t=0.1 loss', round(loss(base + 0.1 * tangent), 9))
