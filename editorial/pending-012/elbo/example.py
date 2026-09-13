"""Exact, bounded ELBO examples; natural logarithms, not a data benchmark."""
import json
import numpy as np


def discrete(joint, q):
    """joint is p(x,z) for one fixed discrete observation x."""
    joint, q = np.asarray(joint, float), np.asarray(q, float)
    if (joint.ndim != 1 or joint.shape != q.shape or not 1 <= joint.size <= 64
            or not np.isfinite(joint).all() or not np.isfinite(q).all()
            or (joint < 0).any() or (q < 0).any()
            or not np.isclose(q.sum(), 1, atol=1e-12, rtol=0)
            or not 0 < joint.sum() <= 1):
        raise ValueError('Expected finite joint masses and normalized q, with positive evidence <= 1.')
    evidence = float(joint.sum())
    active = q > 0
    if np.any(joint[active] == 0):
        return dict(log_evidence=float(np.log(evidence)), elbo=None, gap=None,
                    reason='ELBO is -infinity and KL is +infinity: q puts mass on impossible z.')
    terms = np.log(joint[active]) - np.log(q[active])
    bound = float(q[active] @ terms)
    kl = float(q[active] @ (np.log(q[active]) - np.log(joint[active] / evidence)))
    return dict(log_evidence=float(np.log(evidence)), elbo=bound, gap=kl,
                single_sample_terms=terms.tolist())


def gaussian(x=1., mean=0., variance=1., noise_variance=.25):
    """z~N(0,1), x|z~N(z,tau²), q=N(mean,variance); densities may exceed 1."""
    values = np.array([x, mean, variance, noise_variance])
    if (not np.isfinite(values).all() or max(abs(x), abs(mean)) > 20
            or not 1e-6 <= variance <= 100 or not 1e-6 <= noise_variance <= 100):
        raise ValueError('Use bounded means and strictly positive, bounded variances.')
    tau = noise_variance
    posterior_mean, posterior_variance = x / (1 + tau), tau / (1 + tau)
    reconstruction = -.5 * (np.log(2 * np.pi * tau) + ((x - mean)**2 + variance) / tau)
    kl_prior = .5 * (mean**2 + variance - 1 - np.log(variance))
    bound = reconstruction - kl_prior
    log_evidence = -.5 * (np.log(2 * np.pi * (1 + tau)) + x*x / (1 + tau))
    kl_posterior = .5 * (np.log(posterior_variance / variance)
                        + (variance + (mean - posterior_mean)**2) / posterior_variance - 1)
    return dict(elbo=float(bound), log_evidence=float(log_evidence),
                reconstruction=float(reconstruction), kl_prior=float(kl_prior),
                gap=float(kl_posterior), posterior_mean=posterior_mean,
                posterior_variance=posterior_variance)


def demo():
    return dict(loose=discrete([.1, .4], [.5, .5]), tight=discrete([.1, .4], [.2, .8]),
                restricted=discrete([.1, .4], [1, 0]),
                impossible=discrete([0, .5], [.5, .5]),
                gaussian_loose=gaussian(), gaussian_tight=gaussian(mean=.8, variance=.2))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
