"""Original IBM Model 1 component, conditioned on the output length.

No length distribution or language model is fitted. This lexical alignment
component cannot distinguish output permutations and is not a full translator.
Source ID 0 is NULL and is inserted once by this implementation.
"""
import itertools
import json
import math
import numpy as np


def integer(x, low, high):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)) or not low<=x<=high:
        raise ValueError(f'Expected integer in [{low},{high}]')
    return int(x)


def table(value):
    t=np.asarray(value,dtype=float)
    if t.ndim!=2 or not 1<=t.shape[0]<=64 or not 1<=t.shape[1]<=64:
        raise ValueError('Use a 1..64 by 1..64 lexical table, including NULL')
    if not np.isfinite(t).all() or (t<0).any() or not np.allclose(t.sum(1),1,rtol=0,atol=1e-12):
        raise ValueError('Each lexical row must be a probability distribution')
    return t


def sentence(source,target,t):
    source=list(source);target=list(target)
    integer(len(source),0,32);integer(len(target),0,32)
    for token in source:integer(token,1,len(t)-1)
    for token in target:integer(token,0,t.shape[1]-1)
    return [0]+source,target


def posterior(source,target,t):
    """Position responsibilities q[j,i] and log P(target | source, length)."""
    t=table(t);source,target=sentence(source,target,t)
    weights=t[np.asarray(source)][...,target].T
    denom=weights.sum(1)
    if (denom==0).any():
        raise ValueError('An observed target has zero probability under every source position')
    q=weights/denom[:,None]
    return q,float(np.log(denom/len(source)).sum())


def expectation(pairs,t):
    t=table(t);pairs=list(pairs);integer(len(pairs),1,64)
    counts=np.zeros_like(t);ll=0.
    for source,target in pairs:
        source,target=sentence(source,target,t)
        q,value=posterior(source[1:],target,t);ll+=value
        for j,word in enumerate(target):
            # Repeated source IDs occupy different alignment positions.
            np.add.at(counts[:,word],source,q[j])
    return counts,ll


def fit(pairs,initial,steps=40):
    t=table(initial).copy();pairs=list(pairs);integer(steps,0,500)
    _,ll=expectation(pairs,t);trace=[ll]
    for _ in range(steps):
        expected,_=expectation(pairs,t);denom=expected.sum(1,keepdims=True)
        t=np.divide(expected,denom,out=t.copy(),where=denom>0)
        _,value=expectation(pairs,t)
        if value<trace[-1]-1e-10*(1+abs(trace[-1])):
            raise ArithmeticError('EM likelihood decreased beyond rounding tolerance')
        trace.append(value)
    return t,np.asarray(trace)


def enumerate_alignments(source,target,t):
    """Independent exponential reference, limited to 4096 alignments."""
    t=table(t);source,target=sentence(source,target,t)
    if len(source)**len(target)>4096:
        raise ValueError('Enumeration is limited to 4096 alignments')
    total=0.;expected=np.zeros((len(target),len(source)))
    for alignment in itertools.product(range(len(source)),repeat=len(target)):
        mass=1.
        for j,i in enumerate(alignment):mass*=t[source[i],target[j]]/len(source)
        total+=mass
        for j,i in enumerate(alignment):expected[j,i]+=mass
    if total==0:
        raise ValueError('No positive-probability alignment')
    return total,expected/total


def demo():
    # Invented aligned training pairs: source IDs apple=1, pear=2;
    # target IDs 苹果=0, 梨=1. No held-out translation-quality claim.
    pairs=[([1],[0]),([1,1],[0,0]),([2],[1]),([2,2],[1,1]),([1,2],[0,1])]
    initial=np.full((3,2),.5);learned,trace=fit(pairs,initial)
    hand=np.array([[.5,.5],[.8,.2],[.1,.9]])
    q,lp=posterior([1,1],[0,1],hand)
    marginal,_=enumerate_alignments([1,1],[0,1],hand)
    _,forward=posterior([1,2],[0,1],learned)
    _,reverse=posterior([1,2],[1,0],learned)
    return dict(lexical_table=learned.tolist(), log_likelihood=trace.tolist(),
        hand_responsibilities=q.tolist(), hand_probability=math.exp(lp),
        enumerated_probability=marginal,
        output_order_log_probabilities=[forward,reverse], steps=40,
        conditions='Output length is given; NULL included; invented training data only')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
