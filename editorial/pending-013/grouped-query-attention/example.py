"""Mean-pool KV projections, exposing conversion error before any uptraining."""
import json
import numpy as np


def pool(weights, groups):
    heads = weights.shape[0]
    if type(groups) is not int or groups < 1 or heads % groups:
        raise ValueError('Groups must divide the positive number of query heads')
    return weights.reshape(groups,heads//groups,*weights.shape[1:]).mean(axis=1)


def attention(q,k,v):
    h,t,d=q.shape;g,s,kd=k.shape
    if g < 1 or h%g or kd!=d or v.shape[:2]!=(g,s) or t!=s or t<1:
        raise ValueError('Incompatible equal-length grouped causal attention shapes')
    out=[];weights=[]
    for head in range(h):
        group=head//(h//g)
        scores=q[head]@k[group].T/np.sqrt(d)
        scores[np.triu_indices(t,1)]=-np.inf
        p=np.exp(scores-scores.max(axis=-1,keepdims=True));p/=p.sum(axis=-1,keepdims=True)
        out.append(p@v[group]);weights.append(p)
    return np.array(out),np.array(weights)


def example(seed=31):
    rng=np.random.default_rng(seed);x=rng.normal(size=(5,4))
    wq,wk,wv=rng.normal(scale=.5,size=(3,4,4,2))
    return x,wq,wk,wv


def converted(x,wq,wk,wv,groups):
    q=np.einsum('td,hdk->htk',x,wq)
    k=np.einsum('td,gdk->gtk',x,pool(wk,groups))
    v=np.einsum('td,gdk->gtk',x,pool(wv,groups))
    return attention(q,k,v)


def main():
    args=example();reference=converted(*args,4)[0]
    results=[]
    for g in [1,2,4]:
        out,p=converted(*args,g)
        results.append(dict(groups=g,head_to_group=[h//(4//g) for h in range(4)],
                            cache_elements=2*g*5*2,
                            rmse_to_unconverted=float(np.sqrt(np.mean((out-reference)**2))),
                            outputs_last=out[:,-1].tolist()))
    print(json.dumps(dict(results=results,uptraining_steps=0,
                         claim='Averaging projections does not preserve arbitrary attention outputs')))


if __name__ == '__main__':
    main()
