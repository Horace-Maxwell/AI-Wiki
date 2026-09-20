"""Original shared-KV attention; broadcasting is mathematical, not physical cache duplication."""
import json
import numpy as np


def attention(q, k, v):
    if q.ndim != 3 or k.ndim != 2 or v.ndim != 2 or q.shape[-1] != k.shape[-1] or len(k) != len(v):
        raise ValueError('Expected Q[H,T,d], K[S,d], V[S,v]')
    if q.shape[1] != len(k) or len(k) == 0:
        raise ValueError('This example uses equal nonempty causal lengths')
    scores = np.einsum('htd,sd->hts', q, k)/np.sqrt(k.shape[-1])
    scores = np.where(np.tril(np.ones((len(k),len(k)),dtype=bool)), scores, -np.inf)
    p = np.exp(scores-scores.max(axis=-1,keepdims=True))
    p /= p.sum(axis=-1,keepdims=True)
    return np.einsum('hts,sv->htv',p,v), p


def example():
    rng = np.random.default_rng(23)
    x = rng.normal(size=(5,4))
    wq = rng.normal(scale=.5,size=(4,4,2))
    wk, wv = rng.normal(scale=.5,size=(2,4,2))
    return np.einsum('td,hdk->htk',x,wq), x@wk, x@wv


def main():
    q,k,v=example();out,p=attention(q,k,v)
    print(json.dumps(dict(heads=4,kv_heads=1,weights_last=p[:,-1].tolist(),
                         outputs_last=out[:,-1].tolist(),
                         cache_elements_shared=k.size+v.size,
                         cache_elements_expanded=4*(k.size+v.size),
                         head_weight_difference=float(np.max(abs(p[0]-p[1]))),
                         pair_scores=q.shape[0]*len(k)*len(k))))


if __name__ == '__main__':
    main()
