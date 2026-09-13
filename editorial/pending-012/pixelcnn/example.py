"""Original two-layer binary PixelCNN: 2x3 images, 61 stored parameters, exact population training."""
import itertools
import json
import numpy as np

MASK_A = np.array([[1, 1, 1], [1, 0, 0], [0, 0, 0]], float)
MASK_B = MASK_A.copy(); MASK_B[1, 1] = 1
IMAGES = np.array(list(itertools.product([0., 1.], repeat=6))).reshape(64, 2, 3)


def sigmoid(x):
    return np.exp(-np.logaddexp(0, -np.asarray(x, float)))


def unpack(p):
    p = np.asarray(p, float)
    if p.shape != (61,) or not np.isfinite(p).all() or np.max(abs(p)) > 20:
        raise ValueError('Expected 61 finite parameters with absolute value <= 20.')
    return p[:18].reshape(3, 3, 1, 2), p[18:20], p[20:56].reshape(3, 3, 2, 2), p[56:58], p[58:60], p[60]


def patches(x):
    n, h, w, c = x.shape
    pad = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))
    return np.stack([pad[:, i:i+h, j:j+w] for i in range(3) for j in range(3)], axis=3).reshape(n, h, w, 3, 3, c)


def convolution(x, weight, bias, mask):
    patch = patches(x)
    return np.einsum('nxyijc,ijco->nxyo', patch, weight*mask[:, :, None, None])+bias, patch


def backward(delta, patch, weight, mask):
    n, h, w = delta.shape[:3]; c = weight.shape[2]
    dw = np.einsum('nxyijc,nxyo->ijco', patch, delta)*mask[:, :, None, None]
    dp = np.zeros((n, h+2, w+2, c))
    for i in range(3):
        for j in range(3):
            dp[:, i:i+h, j:j+w] += np.einsum('nxyo,co->nxyc', delta, weight[i, j]*mask[i, j])
    return dp[:, 1:-1, 1:-1], dw, delta.sum(axis=(0, 1, 2))


def forward(p, x=IMAGES):
    x = np.asarray(x, float)
    if (x.ndim != 3 or x.shape[1:] != (2, 3) or not 1 <= len(x) <= 256
            or not np.isin(x, [0, 1]).all()):
        raise ValueError('Expected 1..256 binary images of shape (2,3).')
    wa, ba, wb, bb, wo, bo = unpack(p)
    first, pa = convolution((2*x-1)[..., None], wa, ba, MASK_A)
    h1 = np.tanh(first)
    second, pb = convolution(h1, wb, bb, MASK_B)
    h2 = np.tanh(second)
    return h2 @ wo + bo, (h1, h2, pa, pb)


def objective(p, x=IMAGES, weights=None):
    logits, (h1, h2, pa, pb) = forward(p, x)
    x = np.asarray(x, float)
    if weights is None:
        weights = np.ones(len(x))/len(x)
    weights = np.asarray(weights, float)
    if (weights.shape != (len(x),) or not np.isfinite(weights).all()
            or (weights < 0).any() or not np.isclose(weights.sum(), 1, rtol=0, atol=1e-12)):
        raise ValueError('Expected nonnegative normalized image weights.')
    per_image = (np.logaddexp(0, logits)-x*logits).sum(axis=(1, 2))
    delta = (sigmoid(logits)-x)*weights[:, None, None]
    wa, ba, wb, bb, wo, bo = unpack(p)
    dwo, dbo = np.einsum('nxy,nxyc->c', delta, h2), delta.sum()
    dh1, dwb, dbb = backward(delta[..., None]*wo*(1-h2*h2), pb, wb, MASK_B)
    _, dwa, dba = backward(dh1*(1-h1*h1), pa, wa, MASK_A)
    grad = np.concatenate((dwa.ravel(), dba, dwb.ravel(), dbb, dwo, [dbo]))
    return float(weights @ per_image), grad


def density(p):
    logits, _ = forward(p)
    return np.exp(-(np.logaddexp(0, logits)-IMAGES*logits).sum(axis=(1, 2)))


def target_density():
    logits = np.zeros_like(IMAGES)
    logits[:, :, 1:] += 2*(2*IMAGES[:, :, :-1]-1)
    logits[:, 1:, :] += .8*(2*IMAGES[:, :-1, :]-1)
    return np.exp(-(np.logaddexp(0, logits)-IMAGES*logits).sum(axis=(1, 2)))


def initial():
    return np.random.default_rng(12).normal(0, .15, 61)


def fit(steps=400, rate=.1):
    if isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 2000 or not 0 < rate <= .2:
        raise ValueError('Use 0..2000 integer steps and rate in (0,.2].')
    p = initial(); weights = target_density(); history = [objective(p, weights=weights)[0]]
    for i in range(steps):
        _, grad = objective(p, weights=weights)
        p -= rate*grad
        if (i+1) % 100 == 0 or i+1 == steps:
            history.append(objective(p, weights=weights)[0])
    return p, history


def sample(p, count=8, seed=12):
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 256:
        raise ValueError('Sample count must be an integer in 1..256.')
    rng = np.random.default_rng(seed); x = np.zeros((count, 2, 3))
    for i in range(6):
        row, col = divmod(i, 3)
        logits, _ = forward(p, x)
        x[:, row, col] = rng.random(count) < sigmoid(logits[:, row, col])
    return x.astype(int)


def receptive(depth=2, location=(4, 1), shape=(5, 5)):
    """Backward reachability: B hidden layers followed by one A input layer."""
    if isinstance(depth, bool) or not isinstance(depth, int) or not 1 <= depth <= 20:
        raise ValueError('Depth must be an integer in 1..20.')
    if (len(shape) != 2 or len(location) != 2 or
            any(not isinstance(v, int) for v in (*shape, *location)) or
            not all(1 <= v <= 20 for v in shape) or
            not all(0 <= location[k] < shape[k] for k in range(2))):
        raise ValueError('Use a valid location within a grid of at most 20x20.')
    nodes = {location}
    for layer in range(depth):
        mask = MASK_A if layer == depth-1 else MASK_B
        nodes = {(r+u-1, c+v-1) for r, c in nodes for u, v in np.argwhere(mask)
                 if 0 <= r+u-1 < shape[0] and 0 <= c+v-1 < shape[1]}
    return sorted((int(r), int(c)) for r, c in nodes)


def demo():
    p, history = fit(); weights = target_density()
    return dict(nats_per_image=history, bits_per_pixel=[v/(6*np.log(2)) for v in history],
                target_entropy_nats=float(-weights @ np.log(weights)), mass=float(density(p).sum()),
                samples=sample(p).tolist(), reachable_depth_8=receptive(8),
                setting='Binary 2x3 synthetic population; basic A/B masks, no RGB, gates, dual stacks or PixelCNN++.')


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
