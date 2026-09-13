"""Original NumPy RNN: shifted teacher inputs, masked token NLL and full BPTT.

Tokens 0/1 are invented symbols; EOS=2, BOS=3 and PAD=4. This is a
small unconditional language model, not a reproduction of a translation model.
"""
import json
import numpy as np

EOS, BOS, PAD = 2, 3, 4


def integer(value, low, high):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or not low <= value <= high:
        raise ValueError(f'Expected an integer in [{low}, {high}]')
    return int(value)


def initialize(hidden=3, seed=7):
    hidden = integer(hidden, 1, 16)
    rng = np.random.default_rng(integer(seed, 0, 2**32-1))
    return dict(E=rng.normal(0, .25, (5, hidden)), W=rng.normal(0, .25, (hidden, hidden)),
                V=rng.normal(0, .25, (3, hidden)), b=np.zeros(hidden), c=np.zeros(3))


def parameters(p):
    if set(p) != {'E', 'W', 'V', 'b', 'c'}:
        raise ValueError('Expected E, W, V, b and c')
    p = {k: np.asarray(v, dtype=float) for k, v in p.items()}
    if p['b'].ndim != 1:
        raise ValueError('b must be a vector')
    h = integer(len(p['b']), 1, 16)
    shapes = dict(E=(5,h), W=(h,h), V=(3,h), b=(h,), c=(3,))
    if any(p[k].shape != shape or not np.isfinite(p[k]).all() or (abs(p[k]) > 100).any()
           for k, shape in shapes.items()):
        raise ValueError('Invalid shape, nonfinite parameter or magnitude above 100')
    return p


def pack(sequences, pad_to=None):
    integer(len(sequences), 1, 32)
    sequences = [list(s) for s in sequences]
    for s in sequences:
        integer(len(s), 0, 63)
        for token in s:
            integer(token, 0, 1)
    width = max(len(s)+1 for s in sequences)
    width = width if pad_to is None else integer(pad_to, width, 64)
    x = np.full((len(sequences), width), PAD, dtype=int)
    y = np.full_like(x, -1)
    mask = np.zeros(x.shape, dtype=bool)
    for row, s in enumerate(sequences):
        n = len(s)+1
        x[row,:n], y[row,:n], mask[row,:n] = [BOS]+s, s+[EOS], True
    return x, y, mask


def batch(x, y, mask):
    x, y, mask = np.asarray(x), np.asarray(y), np.asarray(mask)
    if x.ndim != 2 or x.shape != y.shape or x.shape != mask.shape:
        raise ValueError('Batch arrays must have the same two-dimensional shape')
    integer(x.shape[0], 1, 32); integer(x.shape[1], 1, 64)
    if x.dtype.kind not in 'iu' or y.dtype.kind not in 'iu' or mask.dtype.kind != 'b':
        raise ValueError('Integer tokens and a boolean mask are required')
    for a, b, m in zip(x, y, mask):
        n = int(m.sum())
        if n < 1 or not m[:n].all() or m[n:].any():
            raise ValueError('Only nonempty contiguous valid prefixes are supported')
        if a[0] != BOS or b[n-1] != EOS or ((b[:n-1]<0)|(b[:n-1]>1)).any():
            raise ValueError('Use BOS, content symbols and one final EOS')
        if not np.array_equal(a[1:n], b[:n-1]) or (a[n:] != PAD).any() or (b[n:] != -1).any():
            raise ValueError('Inputs must be shifted targets followed by padding')
    return x, y, mask


def logsoftmax(logits):
    shifted = logits - np.max(logits)
    return shifted - np.log(np.exp(shifted).sum())


def loss_grad(p, x, y, mask, detach_history=False):
    """Token-mean loss; detach_history is an intentionally truncated-gradient control."""
    p = parameters(p); x, y, mask = batch(x, y, mask)
    if not isinstance(detach_history, bool):
        raise ValueError('detach_history must be boolean')
    grad = {k: np.zeros_like(v) for k,v in p.items()}
    probs = np.zeros((*x.shape, 3)); total = int(mask.sum()); loss = 0.
    for row in range(len(x)):
        states = [np.zeros(len(p['b']))]
        n = int(mask[row].sum())
        for t in range(n):
            h = np.tanh(p['E'][x[row,t]] + p['W'] @ states[-1] + p['b'])
            lp = logsoftmax(p['V'] @ h + p['c'])
            probs[row,t] = np.exp(lp); loss -= lp[y[row,t]]
            states.append(h)
        carry = np.zeros(len(p['b']))
        for t in range(n-1, -1, -1):
            dz = probs[row,t].copy(); dz[y[row,t]] -= 1; dz /= total
            grad['V'] += np.outer(dz, states[t+1]); grad['c'] += dz
            dh = p['V'].T @ dz + carry
            da = dh * (1-states[t+1]**2)
            grad['E'][x[row,t]] += da; grad['W'] += np.outer(da, states[t]); grad['b'] += da
            carry = np.zeros_like(carry) if detach_history else p['W'].T @ da
    return float(loss/total), grad, probs


def generate(p, max_steps=16):
    """Greedy decoding; the cap returns a truncated prefix, never a fabricated EOS."""
    p = parameters(p); max_steps = integer(max_steps, 1, 64)
    h = np.zeros(len(p['b'])); token = BOS; output = []; logp = 0.
    for _ in range(max_steps):
        h = np.tanh(p['E'][token] + p['W'] @ h + p['b'])
        lp = logsoftmax(p['V'] @ h + p['c']); token = int(np.argmax(lp))
        output.append(token); logp += float(lp[token])
        if token == EOS:
            return dict(tokens=output, terminated=True, log_probability=logp)
    return dict(tokens=output, terminated=False, log_probability=logp)


def demo():
    p = initialize(); x,y,m = pack([[0,1,0], [1,0,1]])
    before, full, _ = loss_grad(p,x,y,m)
    _, truncated, _ = loss_grad(p,x,y,m,detach_history=True)
    difference = float(np.linalg.norm(full['E']-truncated['E']))
    for _ in range(400):
        _,g,_ = loss_grad(p,x,y,m)
        p = {k:v-.2*g[k] for k,v in p.items()}
    after,_,_ = loss_grad(p,x,y,m)
    return dict(symbols={'EOS':EOS,'BOS':BOS,'PAD':PAD}, teacher_inputs=x.tolist(),
                targets=y.tolist(), valid_tokens=int(m.sum()), initial_token_nll=before,
                final_token_nll=after, full_vs_detached_embedding_gradient_l2=difference,
                greedy=generate(p), steps=400, seed=7)


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2, allow_nan=False))
