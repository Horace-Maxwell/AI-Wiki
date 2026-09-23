"""Original jointly trained nonlinear user/context and item-feature towers."""
import json
import numpy as np


def matrix(x):
    x=np.asarray(x,float)
    if x.ndim!=2 or min(x.shape)==0 or not np.isfinite(x).all():raise ValueError('nonempty finite feature matrix required')
    return x


def encode(features,weights):
    x=matrix(features);w=np.asarray(weights,float)
    if w.ndim!=2 or w.shape[0]!=x.shape[1]+1 or w.shape[1]==0 or not np.isfinite(w).all():raise ValueError('compatible finite tower weights required')
    a=np.column_stack([x,np.ones(len(x))]);return np.tanh(a@w),a


def objective_gradient(users,items,targets,model,regularization=.001):
    q,a=encode(users,model[0]);v,b=encode(items,model[1]);targets=np.asarray(targets)
    if targets.shape!=(len(q),) or targets.dtype.kind not in 'iu' or (targets<0).any() or (targets>=len(v)).any() or not np.isfinite(regularization) or regularization<0:raise ValueError('valid targets and ridge required')
    scores=q@v.T;shift=scores-scores.max(axis=1,keepdims=True);exp=np.exp(shift);prob=exp/exp.sum(axis=1,keepdims=True)
    loss=float(np.mean(np.log(exp.sum(axis=1))-shift[np.arange(len(q)),targets]))+.5*regularization*sum(float(np.sum(w*w)) for w in model)
    error=prob.copy();error[np.arange(len(q)),targets]-=1;error/=len(q)
    gradients=(a.T@((error@v)*(1-q*q))+regularization*model[0],b.T@((error.T@q)*(1-v*v))+regularization*model[1])
    return loss,gradients


def fit(users,items,targets,dimension=4,steps=600,rate=.3,regularization=.001,seed=12):
    x=matrix(users);y=matrix(items)
    if not isinstance(dimension,int) or dimension<1 or not isinstance(steps,int) or steps<0 or not np.isfinite(rate) or rate<=0:raise ValueError('valid dimension and optimizer controls required')
    rng=np.random.default_rng(seed);model=(rng.normal(0,.2,(x.shape[1]+1,dimension)),rng.normal(0,.2,(y.shape[1]+1,dimension)));history=[]
    for step in range(steps+1):
        loss,g=objective_gradient(x,y,targets,model,regularization);history.append(loss)
        if step<steps:model=tuple(w-rate*dw for w,dw in zip(model,g))
    return model,history


def retrieve(users,cached_items,user_weights,k=2,eligible=None):
    q,_=encode(users,user_weights);v=matrix(cached_items)
    if v.shape[1]!=q.shape[1] or not isinstance(k,int) or k<0:raise ValueError('matching dimensions and nonnegative k required')
    allowed=np.ones(len(v),bool) if eligible is None else np.asarray(eligible)
    if allowed.shape!=(len(v),) or allowed.dtype.kind!='b':raise ValueError('boolean eligibility vector required')
    scores=q@v.T;ids=np.flatnonzero(allowed)
    return [[int(i) for i in sorted(ids,key=lambda i:(-row[i],i))[:k]] for row in scores],scores


def fixture():
    users=np.vstack([np.eye(3)[j]+offset for j in range(3) for offset in [0,.03,-.03]])
    items=np.array([[1,0,0,1],[1,0,0,0],[0,1,0,1],[0,1,0,0],[0,0,1,1],[0,0,1,0]],float)
    return users,items,np.repeat([0,2,4],3)


def demo():
    users,items,targets=fixture();model,h=fit(users,items,targets);cached,_=encode(items,model[1]);ranked,scores=retrieve(users,cached,model[0])
    changed=items.copy();changed[0]=items[4];fresh,_=encode(changed,model[1]);after,_=retrieve(users,fresh,model[0])
    blocked,_=retrieve(users,cached,model[0],eligible=np.array([False,True,True,True,True,True]))
    q=np.array([.8,.15,.05]);weights=np.array([1.,2.,4.]);naive=float(q@weights);corrected=float(q@(weights/q))
    return dict(loss=[h[0],h[-1]],top1_accuracy=float(np.mean([row[0] for row in ranked]==targets)),
                rankings=ranked,scores=scores.tolist(),cache_max_error=float(np.max(np.abs(scores-encode(users,model[0])[0]@encode(items,model[1])[0].T))),
                stale_first=ranked[0],fresh_first=after[0],eligible_first=blocked[0],
                sampling_example=dict(distribution=q.tolist(),unnormalized_weights=weights.tolist(),naive_expectation=naive,importance_expectation=corrected,full_sum=float(weights.sum())))


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
