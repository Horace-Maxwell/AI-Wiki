"""Original finite attention/visibility experiment; NumPy only, no LM training."""
import json
import numpy as np


def positions(value, name):
    a = np.asarray(value)
    if a.ndim != 1 or not a.size or a.size > 128 or a.dtype.kind not in 'iu':
        raise ValueError(name + ' must be a nonempty bounded integer vector')
    return a


def causal_mask(query_positions, key_positions, key_valid=None):
    q, k = positions(query_positions, 'queries'), positions(key_positions, 'keys')
    allowed = k[None, :] <= q[:, None]
    if key_valid is not None:
        valid = np.asarray(key_valid)
        if valid.dtype != bool or valid.shape != k.shape:
            raise ValueError('key_valid must be a matching boolean vector')
        allowed &= valid[None, :]
    return allowed


def attention(q, k, v, allowed):
    q, k, v = [np.asarray(x, dtype=float) for x in (q, k, v)]
    mask = np.asarray(allowed)
    if any(x.ndim != 2 or not x.size or max(x.shape) > 128 or not np.isfinite(x).all() for x in (q, k, v)):
        raise ValueError('finite bounded matrices required')
    if q.shape[1] != k.shape[1] or k.shape[0] != v.shape[0] or mask.dtype != bool or mask.shape != (len(q), len(k)):
        raise ValueError('incompatible attention shapes or mask')
    if not mask.any(axis=1).all():
        raise ValueError('every active query needs an allowed key')
    scores = np.where(mask, q @ k.T / np.sqrt(q.shape[1]), -np.inf)
    weights = np.exp(scores - scores.max(axis=1, keepdims=True))
    weights /= weights.sum(axis=1, keepdims=True)
    return weights @ v, weights


def stack(x, allowed, layers=2):
    if not isinstance(layers, int) or not 1 <= layers <= 8:
        raise ValueError('layers must be 1..8')
    h = np.asarray(x, dtype=float)
    for _ in range(layers):
        h = np.tanh(h + attention(h, h, h, allowed)[0])
    return h


def demo():
    rng = np.random.default_rng(17)
    x = rng.normal(size=(5, 3)); changed = x.copy(); changed[3:] += 4
    mask = causal_mask(np.arange(5), np.arange(5))
    prefix_delta = float(np.max(np.abs(stack(x, mask)[:3] - stack(changed, mask)[:3])))
    full_delta = float(np.max(np.abs(stack(x, np.ones((5, 5), bool))[:3] - stack(changed, np.ones((5, 5), bool))[:3])))
    correct = causal_mask([3, 4], np.arange(5))
    wrong = np.tril(np.ones((2, 5), dtype=bool))
    rectangular = attention(x[3:], x, x, correct)[0]
    full = attention(x, x, x, mask)[0]
    # A residual can copy an unshifted label even when attention is strictly causal.
    seq = np.array([0, 1, 0, 1]); copied = seq.copy()
    shifted = np.r_[2, seq[:-1]]  # BOS=2 is distinct from both labels.
    return dict(causal_prefix_change=prefix_delta, unmasked_prefix_change=full_delta,
                allowed_rectangular=correct.astype(int).tolist(), wrong_local_triangle=wrong.astype(int).tolist(),
                cached_chunk_error=float(np.max(np.abs(rectangular - full[3:]))),
                unshifted_copy_accuracy=float(np.mean(copied == seq)),
                shifted_copy_accuracy=float(np.mean(shifted == seq)),
                row_sums=attention(x, x, x, mask)[1].sum(axis=1).tolist())


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
