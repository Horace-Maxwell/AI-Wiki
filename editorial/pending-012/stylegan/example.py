"""Original 61-parameter styled 1D generator, not an image GAN reproduction.

Two channels, resolutions 4 and 8, explicit backpropagation. The optional fit
is supervised synthetic regression; it has no discriminator or GAN objective.
"""
import json
import numpy as np

EPS = 1e-5


def unpack(p):
    p = np.asarray(p, float)
    if p.shape != (61,) or not np.all(np.isfinite(p)) or np.max(np.abs(p)) > 10:
        raise ValueError('Expected 61 finite parameters of magnitude <= 10.')
    return (p[:4].reshape(2, 2), p[4:6], p[6:14].reshape(2, 4),
            p[14:22].reshape(2, 4), p[22:26], p[26:34].reshape(2, 4), p[34:38],
            p[38:50].reshape(2, 2, 3), p[50:54].reshape(2, 2),
            p[54:58].reshape(2, 2), p[58:60], p[60])


def initial(seed=7):
    p = np.random.default_rng(seed).normal(0, .25, 61)
    p[6:14] = np.array([-.8, -.1, .3, .9, .6, -.5, .7, -.2])
    p[22:24] += 1
    p[34:36] += 1
    return p


def noise(seed, n):
    rng = np.random.default_rng(seed)
    return (rng.normal(size=(n, 1, 4)), rng.normal(size=(n, 1, 8)))


def adain(x, style):
    centered = x-x.mean(axis=2, keepdims=True)
    std = np.sqrt(np.mean(centered*centered, axis=2, keepdims=True)+EPS)
    unit = centered/std
    return unit*style[:, :2, None]+style[:, 2:, None], (unit, std, style)


def adain_backward(dy, cache):
    unit, std, style = cache
    du = dy*style[:, :2, None]
    dx = (du-du.mean(axis=2, keepdims=True)-unit*np.mean(du*unit, axis=2, keepdims=True))/std
    ds = np.concatenate([np.sum(dy*unit, axis=2), dy.sum(axis=2)], axis=1)
    return dx, ds


def forward(p, za, zb, noises, psi=1., anchor=(0., 0.)):
    mapping, bias, constant, wa, ba, wb, bb, kernel, gains, biases, readout, intercept = unpack(p)
    za, zb, anchor = np.asarray(za, float), np.asarray(zb, float), np.asarray(anchor, float)
    if za.ndim != 2 or za.shape[1] != 2 or zb.shape != za.shape or not 1 <= len(za) <= 256:
        raise ValueError('Expected matching nonempty Nx2 latent arrays, N <= 256.')
    if anchor.shape != (2,) or not np.isfinite(psi) or not 0 <= psi <= 1:
        raise ValueError('Expected finite two-vector anchor and psi in [0,1].')
    if len(noises) != 2:
        raise ValueError('Two noise maps are required.')
    noises = tuple(np.asarray(v, float) for v in noises)
    values = (za, zb, anchor, *noises)
    if not all(np.all(np.isfinite(v)) and np.max(np.abs(v)) <= 20 for v in values):
        raise ValueError('Inputs must be finite, magnitude <= 20.')
    if noises[0].shape != (len(za), 1, 4) or noises[1].shape != (len(za), 1, 8):
        raise ValueError('Noise maps must be Nx1x4 and Nx1x8.')
    blocks, maps = [], []
    h = np.broadcast_to(constant, (len(za), 2, 4)).copy()
    first = None
    for layer, (z, weight, offset) in enumerate(((za, wa, ba), (zb, wb, bb))):
        pre = z@mapping+bias
        w = anchor+psi*(np.where(pre >= 0, pre, .2*pre)-anchor)
        maps.append((z, pre, w))
        if layer:
            up = np.repeat(h, 2, axis=2)
            h = sum(np.einsum('oi,nil->nol', kernel[:, :, k], np.roll(up, k-1, axis=2)) for k in range(3))
        hpre = h+gains[layer][None, :, None]*noises[layer]+biases[layer][None, :, None]
        activated = np.where(hpre >= 0, hpre, .2*hpre)
        h, acache = adain(activated, w@weight+offset)
        blocks.append((hpre, acache))
        if layer == 0:
            first = h.copy()
    output = np.einsum('c,ncl->nl', readout, h)+intercept
    return output, {'maps': maps, 'blocks': blocks, 'first': first, 'last': h,
                    'up': up, 'noise': noises, 'psi': psi}


def objective(p, za, zb, noises, target):
    output, cache = forward(p, za, zb, noises)
    target = np.asarray(target, float)
    if target.shape != output.shape or not np.all(np.isfinite(target)):
        raise ValueError('Target must match the finite Nx8 output.')
    delta = output-target
    loss = .5*np.mean(delta*delta)
    dy = delta/delta.size
    grad = np.zeros(61)
    mapping, _, _, wa, _, wb, _, kernel, _, _, readout, _ = unpack(p)
    grad[58:60] = np.einsum('nl,ncl->c', dy, cache['last'])
    grad[60] = dy.sum()
    dh = dy[:, None, :]*readout[None, :, None]
    for layer in (1, 0):
        hpre, acache = cache['blocks'][layer]
        z, pre, w = cache['maps'][layer]
        dh, ds = adain_backward(dh, acache)
        dh *= np.where(hpre >= 0, 1., .2)
        grad[50+2*layer:52+2*layer] = np.sum(dh*cache['noise'][layer], axis=(0, 2))
        grad[54+2*layer:56+2*layer] = dh.sum(axis=(0, 2))
        start = 14+12*layer
        grad[start:start+8] = (w.T@ds).ravel()
        grad[start+8:start+12] = ds.sum(axis=0)
        dw = ds@(wb if layer else wa).T
        dpre = dw*np.where(pre >= 0, 1., .2)
        grad[:4] += (z.T@dpre).ravel()
        grad[4:6] += dpre.sum(axis=0)
        if layer:
            up = cache['up']
            dk = np.stack([np.einsum('nol,nil->oi', dh, np.roll(up, k-1, axis=2)) for k in range(3)], axis=2)
            grad[38:50] = dk.ravel()
            dup = sum(np.roll(np.einsum('oi,nol->nil', kernel[:, :, k], dh), 1-k, axis=2) for k in range(3))
            dh = dup.reshape(len(za), 2, 4, 2).sum(axis=3)
        else:
            grad[6:14] = dh.sum(axis=0).ravel()
    return float(loss), grad


def demodulated_weights(weight, style):
    weight, style = np.asarray(weight, float), np.asarray(style, float)
    if weight.shape != (2, 2, 3) or style.shape != (2,) or not all(np.all(np.isfinite(v)) and np.max(np.abs(v)) <= 20 for v in (weight, style)):
        raise ValueError('Expected finite 2x2x3 weights and 2-vector styles of magnitude <= 20.')
    modulated = weight*style[None, :, None]
    return modulated/np.sqrt(np.sum(modulated**2, axis=(1, 2), keepdims=True)+EPS)


def demo():
    rng = np.random.default_rng(1205)
    za, zb = rng.normal(size=(8, 2)), rng.normal(size=(8, 2))
    fixed = noise(10, 8)
    teacher = initial(19)
    target = forward(teacher, za, zb, fixed)[0]
    p = initial()
    history = [objective(p, za, zb, fixed, target)[0]]
    for step in range(120):
        p -= .04*objective(p, za, zb, fixed, target)[1]
        if (step+1) % 30 == 0:
            history.append(objective(p, za, zb, fixed, target)[0])
    ordinary, a = forward(p, za, za, fixed)
    mixed, b = forward(p, za, zb, fixed)
    anchor = np.array([.1, -.2])
    zero_a = forward(p, za, za, fixed, psi=0, anchor=anchor)[0]
    zero_b = forward(p, zb, zb, fixed, psi=0, anchor=anchor)[0]
    return {'supervised_mse_half': history, 'mix_first_stage_error': float(np.max(np.abs(a['first']-b['first']))),
            'mix_output_change': float(np.linalg.norm(ordinary-mixed)),
            'psi_zero_fixed_noise_error': float(np.max(np.abs(zero_a-zero_b))),
            'noise_change': float(np.linalg.norm(zero_a-forward(p, za, za, noise(11, 8), psi=0, anchor=anchor)[0]))}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
