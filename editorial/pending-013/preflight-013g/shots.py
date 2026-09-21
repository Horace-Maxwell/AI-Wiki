"""A fixed kernel classifier with authored recency and label priors, not an LM."""
import itertools,json,math
import numpy as np


def distribution(examples,query,gamma=1.0,bandwidth=.8,alpha=.5,prior=(.2,.8)):
    for value in [gamma,bandwidth,alpha]:
        if isinstance(value,bool) or not math.isfinite(value):raise ValueError('finite parameters required')
    if not 0<gamma<=1 or bandwidth<=0 or alpha<=0:raise ValueError('positive scale and gamma in(0,1] required')
    prior=np.asarray(prior,dtype=float)
    if prior.shape!=(2,) or not np.isfinite(prior).all() or np.any(prior<=0) or not np.isclose(prior.sum(),1):raise ValueError('positive normalized binary prior required')
    if query is not None and (isinstance(query,bool) or not math.isfinite(query) or abs(query)>100):raise ValueError('bounded query required')
    if len(examples)>100:raise ValueError('at most100 examples')
    scores=alpha*prior.copy()
    for i,(x,y) in enumerate(examples):
        if isinstance(x,bool) or not math.isfinite(x) or abs(x)>100 or type(y) is not int or y not in [0,1]:raise ValueError('finite scalar and binary label required')
        similarity=1.0 if query is None else math.exp(-.5*((query-x)/bandwidth)**2)
        scores[y]+=gamma**(len(examples)-1-i)*similarity
    return scores/scores.sum()


def normalized_ratio(probability,baseline):
    p=np.asarray(probability,dtype=float);b=np.asarray(baseline,dtype=float)
    if p.shape!=(2,) or b.shape!=(2,) or not np.isfinite(p).all() or not np.isfinite(b).all() or np.any(p<0) or np.any(b<=0) or not np.isclose(p.sum(),1) or not np.isclose(b.sum(),1):raise ValueError('normalized binary distributions; positive baseline required')
    ratio=p/b
    return ratio/ratio.sum()


def accuracy(examples,queries,truth,gamma):
    raw=[];corrected=[];baseline=distribution(examples,None,gamma)
    for q in queries:
        p=distribution(examples,q,gamma);raw.append(int(p.argmax()));corrected.append(int(normalized_ratio(p,baseline).argmax()))
    return dict(raw=float(np.mean(np.array(raw)==truth)),ratio=float(np.mean(np.array(corrected)==truth)),baseline=baseline.tolist())


def demo():
    examples=[(-1,0),(-.7,0),(.7,1),(1,1)];queries=np.array([-1,-.5,.5,1]);truth=(queries>0).astype(int)
    permutations=list(itertools.permutations(examples));rows=[]
    for g in [1.0,.5,.2]:
        values=[accuracy(e,queries,truth,g) for e in permutations]
        rows.append(dict(gamma=g,raw_min=min(v['raw'] for v in values),raw_max=max(v['raw'] for v in values),raw_mean=float(np.mean([v['raw'] for v in values])),ratio_min=min(v['ratio'] for v in values),ratio_max=max(v['ratio'] for v in values),ratio_mean=float(np.mean([v['ratio'] for v in values]))))
    positive_only=[(.7,1),(1,1),(.8,1),(.9,1)]
    comparison={name:accuracy(e,queries,truth,.5) for name,e in [('balanced',examples),('positive_only',positive_only),('flipped',[(x,1-y) for x,y in examples])]}
    return dict(examples=[list(x) for x in examples],queries=queries.tolist(),truth=truth.tolist(),order_results=rows,comparison=comparison,order_count=len(permutations),zero_shot=accuracy([],queries,truth,1.0))

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
