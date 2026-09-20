"""Original sinusoidal/additive-position experiment; no length generalization claim."""
import json
import numpy as np


def sinusoidal(positions, width=8, base=10000.):
    p = np.asarray(positions, dtype=float)
    if p.ndim != 1 or not 1 <= p.size <= 128 or not np.isfinite(p).all():
        raise ValueError('bounded finite position vector required')
    if not isinstance(width, int) or width < 2 or width > 128 or width % 2 or not np.isfinite(base) or base <= 1:
        raise ValueError('even width 2..128 and finite base>1 required')
    f = base ** (-np.arange(0, width, 2) / width)
    out = np.empty((len(p), width));out[:, 0::2] = np.sin(p[:, None] * f);out[:, 1::2] = np.cos(p[:, None] * f)
    return out


def attention(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or not x.size or max(x.shape) > 128 or not np.isfinite(x).all():
        raise ValueError('finite bounded matrix required')
    scores = x @ x.T / np.sqrt(x.shape[1]);p = np.exp(scores - scores.max(axis=1, keepdims=True));p /= p.sum(axis=1, keepdims=True)
    return p @ x


def shift_matrix(offset, width=8, base=10000.):
    # For column [sin(tw), cos(tw)], the shift has clockwise block convention.
    sinusoidal([offset], width, base)
    f = base ** (-np.arange(0, width, 2) / width)
    c, s = np.cos(offset * f), np.sin(offset * f);m = np.zeros((width, width))
    for i in range(width // 2):m[2*i:2*i+2, 2*i:2*i+2] = [[c[i], s[i]], [-s[i], c[i]]]
    return m


def demo():
    rng = np.random.default_rng(8);x = rng.normal(size=(5, 8));order = np.array([2, 0, 4, 1, 3]);p = sinusoidal(np.arange(5))
    shifted = sinusoidal(np.arange(5) + 7);pure0 = p @ p.T;pure7 = shifted @ shifted.T
    added0 = (x+p) @ (x+p).T;added7 = (x+shifted) @ (x+shifted).T
    # An exact fit on four positions need not extrapolate even with defined features.
    train = sinusoidal(np.arange(4));target = np.arange(4, dtype=float)
    coef = np.linalg.lstsq(train, target, rcond=None)[0]
    future = np.arange(4, 12);pred = sinusoidal(future) @ coef
    return dict(no_position_permutation_error=float(np.max(np.abs(attention(x[order])-attention(x)[order]))),
                fixed_position_permutation_gap=float(np.max(np.abs(attention(x[order]+p)-attention(x+p)[order]))),
                sinusoid_shift_error=float(np.max(np.abs(p @ shift_matrix(7).T-shifted))),
                pure_position_dot_shift_error=float(np.max(np.abs(pure0-pure7))),
                additive_content_dot_shift_gap=float(np.max(np.abs(added0-added7))),
                position_norms=np.linalg.norm(p,axis=1).tolist(),train_mse=float(np.mean((train @ coef-target)**2)),
                future_mse=float(np.mean((pred-future)**2)),future_positions=future.tolist(),future_predictions=pred.tolist(),
                first_frequency_pairs=p[:, :2].tolist())


if __name__ == '__main__':print(json.dumps(demo(),indent=2))
