import numpy as np


def risk_given_design(x, full_beta, sigma):
    x, full_beta = np.asarray(x, dtype=float), np.asarray(full_beta, dtype=float)
    if x.ndim != 2 or full_beta.ndim != 1 or not all(1 <= d <= 64 for d in x.shape) or len(full_beta) < x.shape[1] or len(full_beta) > 64:
        raise ValueError('Use a small design and a coefficient vector covering all visible features.')
    if not np.isfinite(x).all() or not np.isfinite(full_beta).all() or not np.isfinite(sigma) or sigma < 0:
        raise ValueError('Use finite inputs and nonnegative noise deviation.')
    _, singular, vt = np.linalg.svd(x, full_matrices=False)
    keep = singular > max(x.shape) * np.finfo(float).eps * (singular[0] if len(singular) else 0)
    singular, vt = singular[keep], vt[keep]
    p = x.shape[1]
    beta = full_beta[:p]
    omitted = float(full_beta[p:] @ full_beta[p:])
    residual = beta - vt.T @ (vt @ beta)
    bias = float(residual @ residual)
    variance = float((sigma ** 2 + omitted) * np.sum(1 / singular ** 2))
    return omitted, bias, variance, int(keep.sum())


def fit_minimum_norm(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 2 or y.shape != (len(x),) or not all(1 <= d <= 64 for d in x.shape) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Use a small finite design and matching response vector.')
    return np.linalg.lstsq(x, y, rcond=None)[0]


def experiment(repeats=128):
    if type(repeats) is not int or not 1 <= repeats <= 256:
        raise ValueError('Use 1 to 256 independent designs per width.')
    rng = np.random.default_rng(17)
    beta = np.r_[np.full(4, 0.5), np.zeros(44)]
    rows = []
    for width in (1, 2, 3, 4, 6, 8, 10, 11, 12, 13, 14, 16, 20, 24, 32, 48):
        risks, train_expectations = [], []
        for _ in range(repeats):
            x = rng.normal(size=(12, width))
            omitted, bias, variance, rank = risk_given_design(x, beta, 0.7)
            risks.append(omitted + bias + variance)
            train_expectations.append((0.7 ** 2 + omitted) * (12 - rank) / 12)
        rows.append(dict(width=width, quartiles=np.quantile(risks, [.25, .5, .75]).tolist(),
                         expected_training_mse=float(np.mean(train_expectations))))
    return rows


if __name__ == '__main__':
    print('12 training rows; 128 Gaussian designs per width; conditional risks, not test-response noise')
    for row in experiment():
        if row['width'] in (1, 4, 12, 24, 48):
            print('width', row['width'], 'risk quartiles', [round(v, 6) for v in row['quartiles']],
                  'expected training MSE', round(row['expected_training_mse'], 6))
    print('zero-predictor excess risk', 1.0)
    x = np.array([[1., 0., 1.], [0., 1., 1.]])
    fitted = fit_minimum_norm(x, [1., -1.])
    print('tiny actual minimum-norm fit', fitted.round(9).tolist(), 'training MSE', round(float(np.mean((x @ fitted - [1., -1.]) ** 2)), 12))
