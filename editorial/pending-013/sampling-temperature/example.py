"""Finite-logit temperature distributions, entropy and a declared wrong-top-token example."""
import json
import numpy as np


def probabilities(logits,temperature):
    z=np.asarray(logits,dtype=float)
    if z.ndim!=1 or not len(z) or not np.isfinite(z).all():raise ValueError('Finite nonempty logits required')
    if not np.isfinite(temperature) or temperature<=0:raise ValueError('Temperature must be finite and positive')
    # Normally shift first. If opposite extreme signs overflow subtraction,
    # divide those entries first; their scaled difference cannot be inf-inf.
    with np.errstate(over='ignore',under='ignore'):
        delta=z-z.max();scaled=delta/temperature
        overflow=~np.isfinite(delta)
        scaled[overflow]=z[overflow]/temperature-z.max()/temperature
        e=np.exp(scaled)
    return e/e.sum()


def zero_limit(logits):
    z=np.asarray(logits,dtype=float)
    if z.ndim!=1 or not len(z) or not np.isfinite(z).all():raise ValueError('Finite nonempty logits required')
    keep=(z==z.max()).astype(float)
    return keep/keep.sum()


def entropy(p):
    a=np.asarray(p,dtype=float);a=a[a>0]
    return float(-np.sum(a*np.log(a)))


def derivatives(logits,t):
    z=np.asarray(logits,dtype=float);p=probabilities(z,t);mean=float(p@z)
    variance=float(p@((z-mean)**2))
    return dict(dp=(p*(mean-z)/t**2).tolist(),dH=variance/t**3)


def demo():
    z=np.log([6.,3.,1.]);rows=[]
    for t in [.25,.5,1.,2.,4.]:
        p=probabilities(z,t)
        rows.append(dict(temperature=t,probabilities=p.tolist(),entropy=entropy(p),
                         correct_token_probability=float(p[1]),derivatives=derivatives(z,t)))
    return dict(logits=z.tolist(),results=rows,declared_correct_token=1,
                tied_zero_limit=zero_limit([2,2,0]).tolist(),
                deterministic_argmax=int(np.argmax([2,2,0])),
                scope='Correct token is assigned by the authored task, not inferred from model confidence')


if __name__=='__main__':print(json.dumps(demo()))
