"""Two-layer deterministic causal attention; fixed inputs, no training or GPU timing."""
import json
import numpy as np


def softmax(x):
    z = np.exp(x-np.max(x, axis=-1, keepdims=True))
    return z/z.sum(axis=-1, keepdims=True)


def setup(seed=17, length=6, width=4):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(length, width))
    weights = rng.normal(scale=.3, size=(2, 3, width, width))
    return x, weights


def full(x, weights):
    h = np.asarray(x, dtype=float)
    for wq, wk, wv in weights:
        q, k, v = h@wq, h@wk, h@wv
        scores = q@k.T/np.sqrt(k.shape[-1])
        scores[np.triu_indices(len(h), 1)] = -np.inf
        h = np.tanh(h+softmax(scores)@v)
    return h


def incremental(x, weights, window=None):
    if window is not None and (type(window) is not int or window < 1):
        raise ValueError('Positive integer cache window required')
    caches = [(np.zeros((0, x.shape[1])), np.zeros((0, x.shape[1]))) for _ in weights]
    outputs = []
    for row in x:
        h = row.copy()
        for layer, (wq, wk, wv) in enumerate(weights):
            q, k, v = h@wq, h@wk, h@wv
            oldk, oldv = caches[layer]
            keys, values = np.vstack([oldk, k]), np.vstack([oldv, v])
            if window is not None:
                keys, values = keys[-window:], values[-window:]
            caches[layer] = keys, values
            h = np.tanh(h+softmax(q@keys.T/np.sqrt(len(k)))@values)
        outputs.append(h)
    return np.array(outputs), caches


def cache_bytes(batch, layers, tokens, kv_heads, head_dim, bytes_per_value):
    args = [batch, layers, tokens, kv_heads, head_dim, bytes_per_value]
    if any(type(x) is not int or x < 1 for x in args):
        raise ValueError('Positive integer dimensions required')
    return int(2*np.prod(args, dtype=object))


def main():
    x, w = setup()
    dense = full(x, w)
    cached, stores = incremental(x, w)
    evicted, _ = incremental(x, w, 3)
    print(json.dumps(dict(max_error=float(np.max(abs(dense-cached))),
                         evicted_last_error=float(np.max(abs(dense[-1]-evicted[-1]))),
                         eviction_vs_recomputed_suffix=float(np.max(abs(evicted[-1]-full(x[-3:], w)[-1]))),
                         cache_shapes=[list(k.shape) for k,v in stores],
                         logical_bytes=cache_bytes(1,32,4096,32,128,2),
                         projected_positions=dict(recompute=sum(range(1,len(x)+1))*len(w),
                                                  cached=len(x)*len(w)),
                         outputs=cached.tolist())))


if __name__ == '__main__':
    main()
