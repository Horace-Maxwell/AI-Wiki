"""Exact two-domain Bernoulli teaching problem; not a DoReMi replication."""
import json
import math
import numpy as np

TARGETS=np.array([.9,.5])


def normalized(weights):
    w=np.asarray(weights,float)
    if w.shape!=(2,) or not np.all(np.isfinite(w)) or np.any(w<0) or w.sum()<=0:
        raise ValueError("Need two finite nonnegative weights with positive sum")
    return w/w.sum()


def sigmoid(w):
    return float(np.exp(-np.logaddexp(0.,-w)))


def domain_losses(w):
    return np.logaddexp(0.,w)-TARGETS*w


def clipped_excess(w):
    # Known synthetic domain oracles replace the paper's trained reference model.
    one=np.logaddexp(0.,-w)+np.log(TARGETS)
    zero=np.logaddexp(0.,w)+np.log1p(-TARGETS)
    return TARGETS*np.maximum(one,0)+(1-TARGETS)*np.maximum(zero,0)


def update_weights(weights, scores, eta=.4, smoothing=.01):
    weights=normalized(weights);scores=np.asarray(scores,float)
    if scores.shape!=(2,) or not np.all(np.isfinite(scores)) or np.any(scores<0):
        raise ValueError("Need two nonnegative finite scores")
    if not math.isfinite(eta) or eta<0 or not 0<=smoothing<=1:
        raise ValueError("Invalid step or smoothing")
    active=weights>0
    logits=np.full(2,-np.inf)
    logits[active]=np.log(weights[active])+eta*(scores[active]-scores[active].max())
    new=np.exp(logits-logits.max());new/=new.sum()
    return (1-smoothing)*new+smoothing/2


def fit_fixed(weights,steps=1000):
    weights=normalized(weights);w=0.
    for _ in range(steps):
        w-=.15*float(weights@(sigmoid(w)-TARGETS))
    return dict(q=sigmoid(w),losses=domain_losses(w).tolist(),
                known_optimum=float(weights@TARGETS))


def tune(mode='excess',steps=1000):
    if mode not in {'raw','excess'} or not isinstance(steps,int) or steps<=0:
        raise ValueError("Choose raw/excess and a positive step count")
    weights=np.array([.5,.5]);total=np.zeros(2);w=0.;trace=[]
    for t in range(steps):
        scores=clipped_excess(w) if mode=='excess' else domain_losses(w)
        weights=update_weights(weights,scores)
        total+=weights
        w-=.15*float(weights@(sigmoid(w)-TARGETS))
        if t%100==0 or t==steps-1:
            trace.append(dict(step=t+1,q=sigmoid(w),weight=weights.tolist(),scores=scores.tolist()))
    average=total/steps
    return dict(average=average.tolist(),last=weights.tolist(),trace=trace,
                fresh_model=fit_fixed(average))


def token_shares(domain_weights,mean_lengths):
    weights=normalized(domain_weights);lengths=np.asarray(mean_lengths,float)
    if lengths.shape!=(2,) or not np.all(np.isfinite(lengths)) or np.any(lengths<=0):
        raise ValueError("Positive finite mean document lengths required")
    weighted=weights*lengths
    return (weighted/weighted.sum()).tolist()


def demo():
    w=math.log(.7/.3)
    entropy=-(TARGETS*np.log(TARGETS)+(1-TARGETS)*np.log1p(-TARGETS))
    return dict(targets=TARGETS.tolist(),entropy=entropy.tolist(),
                uniform=fit_fixed([.5,.5]),raw=tune('raw'),excess=tune('excess'),
                token_shares=token_shares([.5,.5],[1.,8.]),
                at_q_point7=dict(raw=domain_losses(w).tolist(),
                                mean_excess=(domain_losses(w)-entropy).tolist(),
                                clipped_token_excess=clipped_excess(w).tolist()))


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
