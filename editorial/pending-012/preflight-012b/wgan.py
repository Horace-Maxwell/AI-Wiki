"""Original 1D transport/dual certificate and hard-versus-soft linear critic examples."""
import json
import numpy as np


def measure(support, weights):
    x, p = np.asarray(support, float), np.asarray(weights, float)
    if (x.ndim != 1 or not 1 <= x.size <= 64 or p.shape != x.shape
            or not np.isfinite(x).all() or not np.isfinite(p).all()
            or np.max(abs(x)) > 10 or np.any(p < 0) or abs(float(p.sum())-1) > 1e-12):
        raise ValueError('1..64 support points in [-10,10] and probability weights required.')
    unique, inverse = np.unique(x, return_inverse=True)
    merged = np.bincount(inverse, weights=p, minlength=len(unique))
    return unique, merged/p.sum()


def transport(x, p, y, q):
    """Greedy monotone coupling. Rows/columns refer to sorted, merged supports."""
    x, p = measure(x, p)
    y, q = measure(y, q)
    remaining_p, remaining_q = p.copy(), q.copy()
    coupling = np.zeros((len(p), len(q)))
    i = j = 0
    while i < len(p) and j < len(q):
        mass = min(remaining_p[i], remaining_q[j])
        coupling[i, j] += mass
        remaining_p[i] -= mass
        remaining_q[j] -= mass
        if remaining_p[i] <= 0:
            i += 1
        if remaining_q[j] <= 0:
            j += 1
    cost = float(np.sum(coupling*abs(x[:, None]-y)))
    return cost, coupling


def dual_certificate(x, p, y, q):
    x, p = measure(x, p)
    y, q = measure(y, q)
    grid = np.union1d(x, y)
    difference = np.zeros(len(grid))
    np.add.at(difference, np.searchsorted(grid, x), p)
    np.add.at(difference, np.searchsorted(grid, y), -q)
    cumulative = np.cumsum(difference)[:-1]
    intervals = np.diff(grid)
    potential = np.r_[0., np.cumsum(-np.sign(cumulative)*intervals)]
    return dict(grid=grid, potential=potential, cumulative=cumulative,
                cdf_cost=float(abs(cumulative)@intervals), dual=float(difference@potential))


def soft_linear_critic(theta=2., penalty=10.):
    """Exact optimum of -w*theta-lambda*(abs(w)-1)^2; theta must be positive."""
    if (not np.isfinite(theta) or not 0 < theta <= 10
            or not np.isfinite(penalty) or not .01 <= penalty <= 100):
        raise ValueError('Theta in (0,10] and penalty in [.01,100] required.')
    w = -(1+theta/(2*penalty))
    gap = -w*theta
    penalized = gap-penalty*(abs(w)-1)**2
    return dict(weight=float(w), gap=float(gap), penalized=float(penalized), true_w1=float(theta))


def train_linear(steps=100, rate=.05, critic_steps=5):
    if (isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= 1000
            or not np.isfinite(rate) or not 0 < rate <= .1
            or isinstance(critic_steps, bool) or not isinstance(critic_steps, int)
            or not 1 <= critic_steps <= 20):
        raise ValueError('Bounded integer iteration counts and rate in (0,.1] required.')
    theta, w = 2., 0.
    history = [[0, theta, w, -w*theta, abs(theta)]]
    for step in range(1, steps+1):
        for _ in range(critic_steps):
            w = float(np.clip(w-rate*theta, -1, 1))
        theta += rate*w  # generator minimizes -w*theta with w fixed
        history.append([step, theta, w, -w*theta, abs(theta)])
    return history


def demo():
    x, p, y, q = [-1., 1.], [.5, .5], [0.], [1.]
    cost, coupling = transport(x, p, y, q)
    certificate = dual_certificate(x, p, y, q)
    certificate = {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in certificate.items()}
    history = train_linear()
    return dict(same_mean_example=dict(w1=cost, coupling=coupling.tolist(), linear_gap=0., **certificate),
                soft_penalty=soft_linear_critic(),
                checkpoints=history[::10], minimum_lagging_gap=min(r[3] for r in history))


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
