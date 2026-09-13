"""Original scalar VQ-VAE: explicit straight-through surrogate, not a hard derivative."""
import json
import numpy as np

DATA = np.array([-1.3, -1.1, -.9, .7, .9, 1.1])
INITIAL = np.array([.8, .1, 1., 0., -1., 0., 1.])  # a,b,c,d,e0,e1,e2


def inputs(params, x, beta):
    p, x = np.asarray(params, float), np.asarray(x, float)
    if (p.shape != (7,) or x.ndim != 1 or not 1 <= x.size <= 128
            or not np.isfinite(p).all() or not np.isfinite(x).all()
            or np.max(abs(p)) > 10 or np.max(abs(x)) > 4
            or not np.isscalar(beta) or not np.isfinite(beta) or not 0 <= beta <= 10):
        raise ValueError('Seven bounded parameters, 1..128 inputs in [-4,4], beta in [0,10].')
    return p, x


def forward(params, x=DATA, beta=.25):
    p, x = inputs(params, x, beta)
    a, b, c, d = p[:4]
    ze = a*x+b
    k = np.argmin((ze[:, None]-p[4:])**2, axis=1)  # first index wins ties
    zq = p[4:][k]
    error = c*zq+d-x
    reconstruction = float(.5*np.mean(error**2))
    codebook = float(np.mean((ze-zq)**2))
    commitment = beta*codebook
    return dict(ze=ze, codes=k, quantized=zq, reconstruction=reconstruction,
                codebook=codebook, commitment=commitment,
                loss=float(reconstruction+codebook+commitment))


def objective(params, x=DATA, beta=.25):
    p, x = inputs(params, x, beta)
    out = forward(p, x, beta)
    ze, zq, k = out['ze'], out['quantized'], out['codes']
    error = p[2]*zq+p[3]-x
    dze = p[2]*error+2*beta*(ze-zq)
    gradient = np.zeros(7)
    gradient[:4] = [np.mean(dze*x), np.mean(dze), np.mean(error*zq), np.mean(error)]
    np.add.at(gradient[4:], k, 2*(zq-ze)/x.size)
    return out['loss'], gradient


def surrogate(params, anchor, x=DATA, beta=.25):
    """Freeze stop-gradient operands AND assignments at anchor for finite differences."""
    p, x = inputs(params, x, beta)
    fixed = forward(anchor, x, beta)
    ze = p[0]*x+p[1]
    z_st = ze+fixed['quantized']-fixed['ze']
    reconstruction = .5*np.mean((p[2]*z_st+p[3]-x)**2)
    codebook = np.mean((fixed['ze']-p[4:][fixed['codes']])**2)
    commitment = beta*np.mean((ze-fixed['quantized'])**2)
    return float(reconstruction+codebook+commitment)


def code_prior(codes):
    k = np.asarray(codes)
    if (k.ndim != 1 or not 1 <= k.size <= 128 or k.dtype.kind not in 'iu'
            or np.any(k < 0) or np.any(k > 2)):
        raise ValueError('1..128 integer code indices in [0,2] required.')
    p = np.bincount(k, minlength=3)/k.size
    positive = p[p > 0]
    return p, float(np.exp(-np.sum(positive*np.log(positive))))


def train(steps=400, rate=.02):
    if (isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 2000
            or not np.isfinite(rate) or not 0 < rate <= .1):
        raise ValueError('Integer steps in [0,2000] and rate in (0,.1] required.')
    p = INITIAL.copy()
    history = []
    for step in range(steps+1):
        loss, gradient = objective(p)
        history.append([step, loss, forward(p)['reconstruction']])
        if step < steps:
            p -= rate*gradient
    return p, history


def demo():
    p, history = train()
    out = forward(p)
    prior, perplexity = code_prior(out['codes'])
    return dict(initial_loss=history[0][1], final_loss=history[-1][1],
                initial_reconstruction=history[0][2], final_reconstruction=history[-1][2],
                parameters=p.tolist(), codes=out['codes'].tolist(), prior=prior.tolist(),
                perplexity=perplexity, uniform_prior_kl=float(np.log(3)),
                decoded_codebook=(p[2]*p[4:]+p[3]).tolist(),
                checkpoints=history[::100])


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
