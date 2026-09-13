"""Finite RSA with explicit literal meanings, positive priors and utterance costs.

A bounded reference game, not automatic interpretation or a human study.
"""
import json
import numpy as np


def infer(meaning, prior=None, costs=None, alpha=1.):
    raw=np.asarray(meaning)
    if raw.ndim!=2 or not 1<=raw.shape[0]<=12 or not 1<=raw.shape[1]<=8 or not np.isin(raw,[0,1]).all():
        raise ValueError('Meaning must be a binary utterance-by-state matrix up to 12 by 8')
    truth=raw.astype(bool);u,w=truth.shape
    if not truth.any(axis=0).all():raise ValueError('Each state needs a true utterance')
    p=np.ones(w)/w if prior is None else np.asarray(prior,dtype=float)
    c=np.zeros(u) if costs is None else np.asarray(costs,dtype=float)
    if p.shape!=(w,) or not np.isfinite(p).all() or (p<1e-9).any() or not np.isclose(p.sum(),1,rtol=0,atol=1e-12):
        raise ValueError('Prior entries must be at least 1e-9 and sum to one')
    p=p/p.sum()
    if c.shape!=(u,) or not np.isfinite(c).all() or (c<0).any() or (c>20).any():raise ValueError('Costs must be finite in [0,20]')
    if isinstance(alpha,bool) or not isinstance(alpha,(int,float)) or not np.isfinite(alpha) or not 0<=alpha<=10:
        raise ValueError('Alpha must be finite in [0,10]')
    literal=truth*p;z=literal.sum(axis=1,keepdims=True)
    literal=np.divide(literal,z,out=np.zeros_like(literal),where=z>0)
    # alpha=0 is the limit on true alternatives only; false meanings stay impossible.
    speaker=np.zeros((u,w))
    for state in range(w):
        allowed=truth[:,state];utility=np.log(literal[allowed,state])-c[allowed]
        logits=alpha*utility;weights=np.exp(logits-logits.max());speaker[allowed,state]=weights/weights.sum()
    joint=speaker*p;evidence=joint.sum(axis=1);listener=np.divide(joint,evidence[:,None],out=np.zeros_like(joint),where=evidence[:,None]>0)
    return dict(literal=literal.tolist(),speaker=speaker.tolist(),listener=listener.tolist(),
                evidence=evidence.tolist(),status=['ok' if e>0 else 'impossible_utterance' for e in evidence],
                alpha=float(alpha),prior=p.tolist(),costs=c.tolist())


def demo():
    # Invented objects: red square, red circle, blue circle.
    names=['red-square','red-circle','blue-circle'];utterances=['red','square','circle','blue']
    meaning=[[1,1,0],[1,0,0],[0,1,1],[0,0,1]]
    base=infer(meaning)
    return dict(states=names,utterances=utterances,meaning=meaning,base=base,
                no_optimization=infer(meaning,alpha=0),strong=infer(meaning,alpha=5),
                costly_square=infer(meaning,costs=[0,2,0,0]),
                biased=infer(meaning,prior=[.8,.1,.1]),
                only_red=infer([[1,1]],prior=[.5,.5]),
                cost_curve=[dict(cost=x,probability=infer(meaning,costs=[0,x,0,0])['listener'][0][1]) for x in [0,.5,1,2,4]],
                impossible=infer(meaning+[[0,0,0]])['status'][-1])


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
