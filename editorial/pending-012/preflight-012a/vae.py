"""Six-parameter linear Gaussian VAE. Exact quadratic quadrature, optional fixed-noise MC."""
import json
import numpy as np

DATA = np.array([-2., -1., -.4, .4, 1., 2.])
INITIAL = np.array([.5, 0., .2, 0., -.2, 0.])  # a,c,w,b,r,s
TAU2 = .25


def inputs(params, x):
    params, x = np.asarray(params, float), np.asarray(x, float)
    if (params.shape != (6,) or x.ndim != 1 or not 1 <= x.size <= 128
            or not np.isfinite(params).all() or not np.isfinite(x).all()
            or np.max(abs(params)) > 10 or np.max(abs(x)) > 4):
        raise ValueError('Six bounded parameters and 1..128 scalar observations in [-4,4] required.')
    a, c, w, b, r, s = params
    mu, lv = w*x+b, r+s*x
    if np.max(abs(lv)) > 8:
        raise ValueError('Encoder log variance must remain in [-8,8].')
    return params, x, mu, lv


def objective(params, x=DATA, eps=None):
    params, x, mu, lv = inputs(params, x)
    a, c, w, b, r, s = params
    if eps is None:
        eps = np.broadcast_to([-1., 1.], (x.size, 2))
    eps = np.asarray(eps, float)
    if (eps.ndim != 2 or eps.shape[0] != x.size or not 1 <= eps.shape[1] <= 256
            or not np.isfinite(eps).all() or np.max(abs(eps)) > 20):
        raise ValueError('Noise must have shape (observations, 1..256), finite and bounded by 20.')
    std = np.exp(.5*lv)
    z = mu[:, None] + std[:, None]*eps
    residual = a*z+c-x[:, None]
    reconstruction = .5 * (np.log(2*np.pi*TAU2) + np.mean(residual**2, axis=1)/TAU2)
    kl = .5 * (mu**2 + np.exp(lv) - 1 - lv)
    error = residual/TAU2
    dmu = a*error.mean(axis=1) + mu
    dlv = np.mean(a*error*.5*std[:, None]*eps, axis=1) + .5*(np.exp(lv)-1)
    gradient = np.array([np.mean(error*z), np.mean(error), np.mean(dmu*x),
                         np.mean(dmu), np.mean(dlv), np.mean(dlv*x)])
    return float(np.mean(reconstruction+kl)), gradient


def analytic(params, x=DATA):
    """Independent closed-form expectation and true marginal/posterior."""
    params, x, mu, lv = inputs(params, x)
    a, c = params[:2]; v = np.exp(lv)
    reconstruction = .5*(np.log(2*np.pi*TAU2) + ((a*mu+c-x)**2 + a*a*v)/TAU2)
    kl = .5*(mu*mu+v-1-lv)
    marginal_variance = a*a+TAU2
    marginal_nll = .5*(np.log(2*np.pi*marginal_variance)+(x-c)**2/marginal_variance)
    post_mu, post_v = a*(x-c)/marginal_variance, TAU2/marginal_variance
    gap = .5*(np.log(post_v/v)+(v+(mu-post_mu)**2)/post_v-1)
    return dict(negative_elbo=float(np.mean(reconstruction+kl)),
                reconstruction_nll=float(reconstruction.mean()), kl_prior=float(kl.mean()),
                marginal_nll=float(marginal_nll.mean()), posterior_kl=float(gap.mean()),
                posterior_mean=post_mu.tolist(), posterior_variance=float(post_v))


def fit(steps=1200, rate=.01):
    if isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 5000 or not 0 < rate <= .02:
        raise ValueError('Use 0..5000 integer steps and learning rate in (0,.02].')
    p = INITIAL.copy(); history = [objective(p)[0]]
    for i in range(steps):
        _, grad = objective(p)
        p -= rate*grad
        if (i+1) % 100 == 0 or i+1 == steps:
            history.append(objective(p)[0])
    return p, history


def demo():
    p, history = fit()
    noise = np.random.default_rng(12).normal(size=(len(DATA), 32))
    return dict(parameters=p.tolist(), exact_quadrature_loss=history,
                analytic=analytic(p), fixed_seed_mc_negative_elbo=objective(p, eps=noise)[0],
                setting='Six synthetic scalar observations; no held-out accuracy or paper reproduction.')


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
