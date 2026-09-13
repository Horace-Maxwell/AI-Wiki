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


def demo():
    runs = {}
    for method in ['simultaneous', 'alternating', 'damped']:
        states = trajectory(method)
        runs[method] = dict(final=states[-1].tolist(),
                            final_radius=float(np.linalg.norm(states[-1])),
                            spectral_radius=float(max(abs(np.linalg.eigvals(update_matrix(method))))),
                            checkpoints=states[::20].tolist())
    mm, ns, dmm, dns = logit_losses(np.array([-12., 0., 12.]))
    return dict(runs=runs, logits=[-12., 0., 12.], minimax_loss=mm.tolist(),
                non_saturating_loss=ns.tolist(), minimax_derivative=dmm.tolist(),
                non_saturating_derivative=dns.tolist())


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
