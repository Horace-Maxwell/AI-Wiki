"""Finite Bayesian task inference; no Transformer training or weight update."""
import itertools,json,math
import numpy as np

HYPOTHESES=tuple(itertools.product(range(-2,3),range(-1,2)))

def infer(context,query,sigma=0.0):
    if isinstance(query,bool) or not np.isscalar(query) or not math.isfinite(query) or abs(query)>100:
        raise ValueError('query must be a finite scalar within100')
    if isinstance(sigma,bool) or not np.isscalar(sigma) or not math.isfinite(sigma) or not (sigma==0 or 1e-6<=sigma<=10):
        raise ValueError('sigma must be0 or in[1e-6,10]')
    pairs=np.asarray(context,dtype=float)
    if pairs.size==0:pairs=np.empty((0,2))
    if pairs.ndim!=2 or pairs.shape[1]!=2 or len(pairs)>100 or not np.isfinite(pairs).all() or np.max(np.abs(pairs),initial=0)>100:
        raise ValueError('bounded finite input-output pairs required')
    h=np.array(HYPOTHESES,dtype=float);errors=pairs[:,1,None]-(pairs[:,0,None]*h[:,0]+h[:,1])
    if sigma==0:
        mass=np.all(errors==0,axis=0).astype(float)
        if mass.sum()==0:raise ValueError('context has zero probability in the noiseless task family')
    else:
        logs=-np.sum((errors/sigma)**2,axis=0)/2
        mass=np.exp(logs-logs.max())
    posterior=mass/mass.sum();values=h[:,0]*query+h[:,1]
    mean=float(posterior@values);variance=float(posterior@((values-mean)**2))
    return dict(posterior=posterior.tolist(),mean=mean,task_variance=variance,predictive_variance=variance+sigma*sigma,support=int(np.count_nonzero(posterior)))

def demo():
    contexts=[[],[[0,1]],[[0,1],[0,1]],[[0,1],[1,3]]]
    results=[infer(c,2) for c in contexts]
    curve=[dict(query=q,**{k:v for k,v in infer([[0,1]],q).items() if k!='posterior'}) for q in [-2,-1,0,1,2]]
    return dict(hypotheses=[list(h) for h in HYPOTHESES],contexts=contexts,prefix_results=results,ambiguity_curve=curve,noisy=infer([[0,1],[1,2.8]],2,.5),fixed_family_unchanged=len(HYPOTHESES)==15)

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
