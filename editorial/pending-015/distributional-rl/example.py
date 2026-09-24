"""Original small categorical return projection and logit learning, not full C51 training."""
import math
import numpy as np


def checked_distribution(atoms, probabilities):
    z, p = np.asarray(atoms, dtype=float), np.asarray(probabilities, dtype=float)
    if z.ndim != 1 or len(z) < 2 or p.shape != z.shape or not np.isfinite(z).all() or not np.isfinite(p).all():
        raise ValueError('Matching finite atom and probability vectors required')
    with np.errstate(over='ignore', invalid='ignore'):
        gaps = np.diff(z)
    if not np.isfinite(gaps).all() or np.any(gaps <= 0) or not np.allclose(gaps, gaps[0], rtol=1e-12, atol=0):
        raise ValueError('Strictly increasing equally spaced support required')
    if np.any(p < 0) or not math.isclose(float(p.sum()), 1., rel_tol=0, abs_tol=1e-12):
        raise ValueError('Nonnegative unit probability mass required')
    return z, p


def project(atoms, probabilities, reward, gamma, terminated=False):
    z, p = checked_distribution(atoms, probabilities)
    if not math.isfinite(reward) or not math.isfinite(gamma) or not 0 <= gamma <= 1 or type(terminated) is not bool:
        raise ValueError('Finite reward, valid discount and boolean terminal flag required')
    with np.errstate(over='ignore', invalid='ignore'):
        transformed = reward + (0. if terminated else gamma) * z
    if not np.isfinite(transformed).all():
        raise ValueError('Transformed support is not representable')
    clipped = np.clip(transformed, z[0], z[-1])
    positions = np.clip((clipped - z[0]) / (z[1] - z[0]), 0., len(z) - 1)
    out = np.zeros_like(p)
    for mass, b in zip(p, positions):
        lower = int(np.floor(b))
        upper = min(lower + 1, len(z) - 1)
        fraction = b - lower
        out[lower] += mass * (1 - fraction)
        out[upper] += mass * fraction
    return out


def loss_gradient(logits, target):
    logits, target = np.asarray(logits, dtype=float), np.asarray(target, dtype=float)
    if logits.ndim != 1 or not len(logits) or target.shape != logits.shape or not np.isfinite(logits).all():
        raise ValueError('Matching finite logit vector required')
    if not np.isfinite(target).all() or np.any(target < 0) or not math.isclose(float(target.sum()), 1., rel_tol=0, abs_tol=1e-12):
        raise ValueError('Unit target distribution required')
    with np.errstate(over='ignore', invalid='ignore'):
        shifted = logits - logits.max()
    if not np.isfinite(shifted).all():
        raise ValueError('Logit differences are not representable')
    logp = shifted - np.log(np.exp(shifted).sum())
    probabilities = np.exp(logp)
    return float(-target @ logp), probabilities - target, probabilities


def statistics(atoms, probabilities):
    z, p = checked_distribution(atoms, probabilities)
    mean = float(z @ p)
    return dict(mean=mean, variance=float(((z - mean) ** 2) @ p))


def demo():
    z = np.arange(-2., 3.)
    spread = np.array([.5, 0., 0., 0., .5])
    point = np.array([0., 0., 1., 0., 0.])
    shifted = project(z, spread, .5, .5)
    terminal = project(z, spread, 0., .9, terminated=True)
    clipped = project(z, spread, 3., .5)
    logits = np.zeros(5)
    first = loss_gradient(logits, shifted)[0]
    for _ in range(1000):
        _, gradient, _ = loss_gradient(logits, shifted)
        logits -= .1 * gradient
    loss, _, fitted = loss_gradient(logits, shifted)
    return dict(atoms=z.tolist(), spread=spread.tolist(), point=point.tolist(),
                spread_stats=statistics(z, spread), point_stats=statistics(z, point),
                projected=shifted.tolist(), projected_stats=statistics(z, shifted),
                transformed_unprojected_mean=.5, transformed_unprojected_variance=1.,
                terminal=terminal.tolist(), clipped=clipped.tolist(), clipped_stats=statistics(z, clipped),
                unclipped_mean=3., initial_cross_entropy=first, final_cross_entropy=loss,
                fitted_probabilities=fitted.tolist(), training_steps=1000,
                scope='Five-atom projection and fixed-target logit optimization; no Atari policy training or Bayesian parameter posterior.')


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
