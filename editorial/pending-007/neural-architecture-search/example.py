import numpy as np


def fit(width, activation, seed, steps=300):
    if width not in (1, 2, 4) or activation not in ('tanh', 'relu') or type(steps) is not int or not 0 <= steps <= 500:
        raise ValueError('Choose a declared width, activation and bounded training budget.')
    rng = np.random.default_rng(seed)
    a, w, b, c = rng.normal(0, 0.5, width), rng.normal(0, 0.5, width), rng.normal(0, 0.2, width), 0.0
    x = np.linspace(-1, 1, 16); y = x ** 2
    for _ in range(steps):
        pre = x[:, None] * w + b
        hidden = np.tanh(pre) if activation == 'tanh' else np.maximum(pre, 0)
        derivative = 1 - hidden ** 2 if activation == 'tanh' else (pre > 0)
        residual = (hidden @ a + c - y) / len(x)
        local = residual[:, None] * a * derivative
        ga, gw, gb, gc = hidden.T @ residual, (local * x[:, None]).sum(axis=0), local.sum(axis=0), residual.sum()
        a -= 0.1 * ga; w -= 0.1 * gw; b -= 0.1 * gb; c -= 0.1 * gc
    return (a, w, b, c, activation)


def predict(model, x):
    a, w, b, c, activation = model
    pre = np.asarray(x)[:, None] * w + b
    hidden = np.tanh(pre) if activation == 'tanh' else np.maximum(pre, 0)
    return hidden @ a + c


def search():
    valid_x = np.array([-0.9, -0.6, -0.3, 0.1, 0.4, 0.7, 0.95])
    records = []
    for width in (1, 2, 4):
        for activation in ('tanh', 'relu'):
            models = [fit(width, activation, seed) for seed in (7, 11)]
            scores = [float(np.mean((predict(model, valid_x) - valid_x ** 2) ** 2)) for model in models]
            records.append(dict(width=width, activation=activation, parameters=3*width+1,
                                validation_mean=float(np.mean(scores)), scores=scores, model=models[0]))
    winner = min(records, key=lambda r: (r['validation_mean'], r['parameters'], r['activation']))
    return winner, records


if __name__ == '__main__':
    winner, records = search()
    for row in records:
        print(row['width'], row['activation'], 'parameters', row['parameters'],
              'two-seed validation MSE', round(row['validation_mean'], 9))
    # Evaluate the selected architecture's predeclared seed-7 model once.
    test_x = np.linspace(-0.97, 0.97, 31)
    print('winner', winner['width'], winner['activation'], 'locked test MSE',
          round(float(np.mean((predict(winner['model'], test_x) - test_x**2)**2)), 9))
    train_x = np.linspace(-1, 1, 16)
    baseline = np.linalg.lstsq(np.column_stack((train_x, np.ones(16))), train_x**2, rcond=None)[0]
    print('linear baseline validation MSE', round(float(np.mean((baseline[0]*np.array([-0.9,-0.6,-0.3,0.1,0.4,0.7,0.95])+baseline[1]-np.array([-0.9,-0.6,-0.3,0.1,0.4,0.7,0.95])**2)**2)), 9))
    print('search cost: 6 architectures × 2 seeds × 300 updates = 3600 updates; per-update costs differ')
