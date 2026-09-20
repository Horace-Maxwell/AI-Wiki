"""Original two-head self-attention with full explicit parameter gradients."""
import itertools
import json
import numpy as np


def data():
    values = np.array(list(itertools.product([-1., 1.], repeat=4)))
    x = np.zeros((16, 2, 4)); x[:, 0, 0] = 1; x[:, 1, 1] = 1
    x[:, :, 2:] = values.reshape(16, 2, 2)
    return x


def heads(x):
    b, n, _ = x.shape
    return x.reshape(b, n, 2, 2).transpose(0, 2, 1, 3)


def merge(x):
    b, _, n, _ = x.shape
    return x.transpose(0, 2, 1, 3).reshape(b, n, 4)


def forward(theta, x, mask=None):
    theta, x = np.asarray(theta, dtype=float), np.asarray(x, dtype=float)
    if theta.shape != (64,) or not np.isfinite(theta).all() or x.ndim != 3 or x.shape[-1] != 4 or not 1 <= x.shape[0] <= 128 or not 1 <= x.shape[1] <= 32 or not np.isfinite(x).all():
        raise ValueError('Expected64 parameters and finite BxNx4 inputs')
    n = x.shape[1]
    if mask is None: mask = np.ones((n, n), dtype=bool)
    mask = np.asarray(mask)
    if mask.dtype != np.bool_ or mask.shape != (n, n) or not mask.any(axis=1).all():
        raise ValueError('Boolean NxN mask needs at least one valid key in every row')
    wq, wk, wv, wo = theta.reshape(4, 4, 4)
    q, k, v = [heads(x @ w) for w in [wq, wk, wv]]
    logits = q @ k.swapaxes(-2, -1)/np.sqrt(2)
    logits = np.where(mask, logits, -np.inf); logits -= logits.max(axis=-1, keepdims=True)
    p = np.exp(logits); p /= p.sum(axis=-1, keepdims=True)
    c = merge(p @ v)
    return c @ wo, (x, q, k, v, p, c, wo)


def objective(theta, x, target, mask=None):
    y, cache = forward(theta, x, mask); target = np.asarray(target, dtype=float)
    if target.shape != y.shape or not np.isfinite(target).all(): raise ValueError('Invalid targets')
    x, q, k, v, p, c, wo = cache; error = y-target; g = error/error.size
    grad_o = np.einsum('bni,bnj->ij', c, g)
    dz = heads(g @ wo.T); dv = p.swapaxes(-2, -1) @ dz
    dp = dz @ v.swapaxes(-2, -1); ds = p*(dp-(p*dp).sum(axis=-1, keepdims=True))
    dq = ds @ k/np.sqrt(2); dk = ds.swapaxes(-2, -1) @ q/np.sqrt(2)
    grads = [np.einsum('bni,bnj->ij', x, merge(d)) for d in [dq, dk, dv]]
    return float(.5*np.mean(error**2)), np.stack(grads+[grad_o]).ravel()


def teacher():
    w = np.zeros((4, 4, 4))
    w[0, :2, 0] = 1; w[0, :2, 2] = 1
    w[1, :2, 0] = [4, -4]; w[1, :2, 2] = [-4, 4]
    w[2, 2, [0, 2]] = 1; w[2, 3, [1, 3]] = 1
    w[3] = np.eye(4)
    return w.ravel()


def permute_heads(theta):
    w = np.asarray(theta, dtype=float).reshape(4, 4, 4).copy(); order = [2, 3, 0, 1]
    w[:3] = w[:3, :, order].transpose(1, 2, 0) if False else w[:3][:, :, order]
    w[3] = w[3, order, :]
    return w.ravel()


def train(updates=1600):
    if type(updates) is not int or not 0 <= updates <= 3000: raise ValueError('Invalid updates')
    x = data(); target = forward(teacher(), x)[0]
    theta = np.random.default_rng(9).normal(0, .4, 64); history = []
    for step in range(updates+1):
        loss, grad = objective(theta, x, target)
        if step % 200 == 0 or step == updates: history.append(loss)
        if step < updates: theta -= .5*grad
    return theta, history


def demo():
    x = data(); target, cache = forward(teacher(), x); theta, history = train()
    average = x[:, :, 2:].mean(axis=1); design = np.c_[np.ones(16), average]
    baseline = design @ np.linalg.lstsq(design, target[:, 0], rcond=None)[0]
    rng = np.random.default_rng(101); held = x.copy(); held[:, :, 2:] = rng.uniform(-1, 1, (16, 2, 2))
    y = forward(theta, held)[0]; truth = forward(teacher(), held)[0]
    return dict(parameter_count=64, training_half_mse=history,
                heldout_mse=float(np.mean((y-truth)**2)), teacher_weights=cache[4][0].tolist(),
                mean_pool_readout_mse=float(np.mean((baseline-target[:, 0])**2)),
                head_permutation_error=float(abs(forward(theta, x)[0]-forward(permute_heads(theta), x)[0]).max()),
                causal_weights=forward(theta, x, np.tril(np.ones((2, 2), dtype=bool)))[1][4][0].tolist(),
                scope='Two heads, width4,64 trained weights on synthetic teacher outputs; no full Transformer or universal single-head impossibility result.')


if __name__ == '__main__': print(json.dumps(demo(), indent=2))
