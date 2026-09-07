"""Original NumPy DenseNet teaching preflight; not a trained DenseNet-121.

HWC single-image inputs, cross-correlation, bias-free convolutions,
inference BN with supplied zero means/unit variances, and floor pooling.
The classifier executes two small BC blocks; imagenet_plan only counts
paper configurations and does not allocate or run those full models.
"""
import math
import numpy as np


def positive(n):
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError('expected a positive integer')
    return int(n)


def image(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 3 or min(x.shape) < 1 or not np.isfinite(x).all():
        raise ValueError('expected finite nonempty HWC input')
    return x


def conv(x, w):
    x, w = image(x), np.asarray(w, dtype=float)
    if (w.ndim != 4 or min(w.shape) < 1 or w.shape[0] != w.shape[1]
            or w.shape[0] % 2 != 1 or w.shape[2] != x.shape[2]
            or not np.isfinite(w).all()):
        raise ValueError('expected finite odd square KH-KW-Cin-Cout weights')
    k, _, _, out = w.shape
    z = np.pad(x, ((k//2, k//2), (k//2, k//2), (0, 0)))
    y = np.empty((*x.shape[:2], out))
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            y[i, j] = np.einsum('abc,abcd->d', z[i:i+k, j:j+k], w)
    return y


def bn_relu(x, gamma, beta, mean, variance, eps=1e-5):
    x = image(x)
    vectors = [np.asarray(v, dtype=float) for v in (gamma, beta, mean, variance)]
    if any(v.shape != (x.shape[2],) or not np.isfinite(v).all() for v in vectors):
        raise ValueError('BN vectors must match channels')
    if not np.isfinite(eps) or eps <= 0 or (vectors[3] < 0).any():
        raise ValueError('invalid BN variance or epsilon')
    g, b, mu, var = vectors
    return np.maximum(g * (x-mu) / np.sqrt(var+eps) + b, 0)


def avg_pool(x):
    x = image(x)
    h, w, c = x.shape
    if min(h, w) < 2:
        raise ValueError('pooling needs at least 2 by 2')
    return x[:h//2*2, :w//2*2].reshape(h//2, 2, w//2, 2, c).mean(axis=(1, 3))


def compressed(channels, theta):
    channels = positive(channels)
    if not np.isfinite(theta) or not 0 < theta <= 1:
        raise ValueError('compression must be in (0, 1]')
    result = math.floor(channels * theta)
    if result == 0:
        raise ValueError('compression would remove every channel')
    return result


def block(x, layers):
    state = image(x).copy()
    for first, second, norm1, norm2 in layers:
        added = conv(bn_relu(conv(bn_relu(state, *norm1), first), *norm2), second)
        state = np.concatenate((state, added), axis=2)
    return state


def transition(x, w, norm):
    if np.asarray(w).ndim != 4 or w.shape[:2] != (1, 1):
        raise ValueError('transition convolution must be 1 by 1')
    return avg_pool(conv(bn_relu(x, *norm), w))


def make_layers(channels, count, growth, rng):
    channels, count, growth = map(positive, (channels, count, growth))
    layers = []
    for i in range(count):
        m, b = channels + i*growth, 4*growth
        layers.append((rng.normal(0, .1, (1, 1, m, b)),
                       rng.normal(0, .1, (3, 3, b, growth)),
                       norm(m), norm(b)))
    return layers


def norm(channels):
    channels = positive(channels)
    return (np.ones(channels), np.zeros(channels), np.zeros(channels), np.ones(channels))


def imagenet_plan(counts=(6, 12, 24, 16), growth=32, theta=.5, classes=1000):
    counts = tuple(positive(n) for n in counts)
    growth, classes = positive(growth), positive(classes)
    if len(counts) != 4:
        raise ValueError('this ImageNet plan requires four blocks')
    m = 2*growth
    compressed(m, theta)
    # Stem conv and BN affine parameters. Running means/variances are buffers.
    params, macs, side = 7*7*3*m + 2*m, 112*112*7*7*3*m, 56
    widths = []
    for j, count in enumerate(counts):
        for _ in range(count):
            b = 4*growth
            weights = m*b + 9*b*growth
            params += weights + 2*m + 2*b
            macs += side*side*weights
            m += growth
        widths.append(m)
        if j < 3:
            out = compressed(m, theta)
            params += 2*m + m*out
            macs += side*side*m*out
            m, side = out, side//2
    params += 2*m + m*classes + classes
    macs += m*classes
    return dict(widths=widths, depth=1+2*sum(counts)+3+1,
                parameters=params, convolution_and_linear_macs=macs)


def tiny_classifier(x, seed=9):
    x = image(x)
    if x.shape[2] != 3 or min(x.shape[:2]) < 2:
        raise ValueError('classifier expects RGB input with sides at least 2')
    rng = np.random.default_rng(seed)
    state = conv(x, rng.normal(0, .1, (3, 3, 3, 4)))
    state = block(state, make_layers(4, 2, 2, rng))
    state = transition(state, rng.normal(0, .1, (1, 1, 8, 4)), norm(8))
    state = block(state, make_layers(4, 2, 2, rng))
    features = bn_relu(state, *norm(8)).mean(axis=(0, 1))
    scores = features @ rng.normal(0, .1, (8, 3))
    probabilities = np.exp(scores-scores.max())
    return probabilities/probabilities.sum()


if __name__ == '__main__':
    print(imagenet_plan())
    x = np.arange(8*8*3, dtype=float).reshape(8, 8, 3)/(8*8*3)
    print('tiny probabilities:', np.round(tiny_classifier(x), 6).tolist())
