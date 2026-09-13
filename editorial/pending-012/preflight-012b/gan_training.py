"""Original bilinear min-max game; local stability illustration, not an image GAN."""
import json
import numpy as np


def update_matrix(method, rate=.1, damping=1.):
    if (not np.isfinite(rate) or not 0 < rate <= 3
            or not np.isfinite(damping) or not 0 <= damping <= 5):
        raise ValueError('Rate in (0,3] and damping in [0,5] required.')
    if method == 'simultaneous':
        return np.array([[1., -rate], [rate, 1.]])
    if method == 'alternating':
        return np.array([[1., -rate], [rate, 1-rate**2]])
    if method == 'damped':
        return np.array([[1., -rate], [rate, 1-rate*damping]])
    raise ValueError('Choose simultaneous, alternating, or damped.')


def trajectory(method, steps=100, rate=.1, damping=1., initial=(1., 0.)):
    if isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 1000:
        raise ValueError('Integer steps in [0,1000] required.')
    state = np.asarray(initial, float)
    if state.shape != (2,) or not np.isfinite(state).all() or np.max(abs(state)) > 10:
        raise ValueError('Two finite initial coordinates bounded by 10 required.')
    matrix = update_matrix(method, rate, damping)
    states = [state.copy()]
    for _ in range(steps):
        state = matrix@state
        if not np.isfinite(state).all() or np.max(abs(state)) > 1e100:
            raise ValueError('Trajectory exceeds the teaching model numerical range.')
        states.append(state.copy())
    return np.array(states)


def logit_losses(t):
    t = np.asarray(t, float)
    if t.size > 256 or not np.isfinite(t).all() or np.any(abs(t) > 100):
        raise ValueError('At most 256 finite logits in [-100,100] required.')
    sigmoid = np.exp(-np.logaddexp(0., -t))
    complement = np.exp(-np.logaddexp(0., t))
    return (-np.logaddexp(0., t), np.logaddexp(0., -t), -sigmoid, -complement)


def mode_diagnostics(real, generated, scores, draws=16):
    """Known finite modes only: sample validity, coverage, and frozen-D best response."""
    p, q, d = [np.asarray(a, float) for a in (real, generated, scores)]
    if (p.ndim != 1 or not 1 <= p.size <= 64 or q.shape != p.shape or d.shape != p.shape
            or not all(np.isfinite(a).all() for a in (p, q, d))
            or np.any(p < 0) or np.any(q < 0) or abs(p.sum()-1) > 1e-12
            or abs(q.sum()-1) > 1e-12 or np.any(d <= 0) or np.any(d >= 1)
            or isinstance(draws, bool) or not isinstance(draws, int) or not 1 <= draws <= 1000):
        raise ValueError('Aligned probability vectors, D scores in (0,1), integer draws in [1,1000].')
    real_modes = p > 0
    best = np.zeros_like(q)
    best[np.argmax(d)] = 1.  # one optimizer; tied maxima allow mixtures too
    miss = (1-q)**draws
    return dict(valid_mass=float(q[real_modes].sum()),
                population_coverage=float(np.mean(q[real_modes] > 0)),
                expected_sample_coverage=float(np.mean(1-miss[real_modes])),
                miss_probability=miss.tolist(), non_saturating_loss=float(-q@np.log(d)),
                best_response=best.tolist(), best_response_loss=float(-best@np.log(d)))


def demo():
    runs = {}
    for method in ['simultaneous', 'alternating', 'damped']:
        states = trajectory(method)
        runs[method] = dict(final=states[-1].tolist(),
                            final_radius=float(np.linalg.norm(states[-1])),
                            spectral_radius=float(max(abs(np.linalg.eigvals(update_matrix(method))))),
                            checkpoints=states[::20].tolist())
    mm, ns, dmm, dns = logit_losses(np.array([-12., 0., 12.]))
    modes = {name: mode_diagnostics([.5, .5, 0], q, [.9, .6, .1])
             for name, q in [('matched', [.5, .5, 0]), ('collapsed', [1., 0, 0]),
                             ('rare_mode', [.99, .01, 0])]}
    return dict(runs=runs, modes=modes, logits=[-12., 0., 12.], minimax_loss=mm.tolist(),
                non_saturating_loss=ns.tolist(), minimax_derivative=dmm.tolist(),
                non_saturating_derivative=dns.tolist())


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
