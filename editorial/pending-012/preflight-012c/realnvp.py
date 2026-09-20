"""Original 20-parameter 2D affine-coupling density model. f maps data to noise."""
import json
import numpy as np

TEACHER = np.array([[.35, -.1, .32, 0, .05], [-.1, .05, -.12, .1, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]])


def checked(x, p):
    x, p = np.asarray(x, float), np.asarray(p, float)
    if x.ndim != 2 or x.shape[1] != 2 or not 1 <= len(x) <= 2048 or not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 16:
        raise ValueError('Expected 1..2048 finite 2D points of magnitude <= 16.')
    if p.shape != (4, 5) or not np.all(np.isfinite(p)) or np.max(np.abs(p)) > 3:
        raise ValueError('Expected finite 4x5 parameters of magnitude <= 3.')
    return x.copy(), p


def transform(x, p, inverse=False):
    h, p = checked(x, p)
    logdet = np.zeros(len(h))
    cache = []
    for layer in (range(3, -1, -1) if inverse else range(4)):
        axis, other = layer % 2, 1-layer % 2
        u, v = h[:, axis].copy(), h[:, other].copy()
        a, b, d, e, f = p[layer]
        q = np.tanh(a*u+b)
        s, t = .8*q, d*u*u+e*u+f
        h[:, other] = (v-t)*np.exp(-s) if inverse else v*np.exp(s)+t
        logdet += -s if inverse else s
        cache.append((layer, u, v, q, np.exp(s)))
        if not np.all(np.isfinite(h)) or np.max(np.abs(h)) > 1e6:
            raise ValueError('Intermediate result exceeds the teaching implementation range.')
    return h, logdet, cache


def objective(x, p):
    z, logdet, cache = transform(x, p)
    n = len(z)
    loss = np.mean(.5*np.sum(z*z, axis=1)+np.log(2*np.pi)-logdet)
    gradient = np.zeros((4, 5))
    upstream = z/n
    for layer, u, v, q, scale in reversed(cache):
        axis, other = layer % 2, 1-layer % 2
        a, _, d, e, _ = p[layer]
        gt = upstream[:, other].copy()
        gs = gt*v*scale-1/n
        gpre = gs*.8*(1-q*q)
        gradient[layer] = [gpre@u, gpre.sum(), gt@(u*u), gt@u, gt.sum()]
        upstream[:, axis] += gpre*a + gt*(2*d*u+e)
        upstream[:, other] = gt*scale
    return float(loss), gradient


def fit(x, steps=600):
    if not isinstance(steps, int) or not 0 <= steps <= 2000:
        raise ValueError('steps must be an integer in [0,2000].')
    p = np.zeros((4, 5))
    m, v = np.zeros_like(p), np.zeros_like(p)
    history = [objective(x, p)[0]]
    # Adam; no hidden gradient clipping, parameter clipping or validation selection.
    for step in range(1, steps+1):
        _, g = objective(x, p)
        m, v = .9*m+.1*g, .999*v+.001*g*g
        p -= .015*(m/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1e-8)
        if step % 100 == 0:
            history.append(objective(x, p)[0])
    return p, history


def demo():
    rng = np.random.default_rng(1204)
    train = transform(rng.normal(size=(128, 2)), TEACHER, inverse=True)[0]
    heldout = transform(rng.normal(size=(512, 2)), TEACHER, inverse=True)[0]
    p, history = fit(train)
    encoded, ld, _ = transform(train, p)
    restored, ild, _ = transform(encoded, p, inverse=True)
    return {'training_nll': history, 'heldout_nll_initial': objective(heldout, np.zeros((4, 5)))[0],
            'heldout_nll_final': objective(heldout, p)[0],
            'roundtrip_error': float(np.max(np.abs(restored-train))),
            'logdet_cancel_error': float(np.max(np.abs(ld+ild))), 'parameters': p.tolist()}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
