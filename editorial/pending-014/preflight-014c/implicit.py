"""Original confidence-weighted implicit ALS; no missing-as-explicit-dislike claim."""
import json
import numpy as np


def signals(counts, alpha=4.):
    r = np.asarray(counts,float)
    if r.ndim != 2 or min(r.shape)==0 or not np.isfinite(r).all() or (r<0).any() or not np.isfinite(alpha) or alpha<0:
        raise ValueError('finite nonnegative counts and alpha required')
    return (r>0).astype(float),1+alpha*r


def solve_rows(counts, other, alpha=4., regularization=.2):
    counts=np.asarray(counts,float)
    preference,confidence = signals(counts,alpha); y=np.asarray(other,float)
    if y.ndim!=2 or y.shape[0]!=counts.shape[1] or y.shape[1]==0 or not np.isfinite(y).all() or not np.isfinite(regularization) or regularization<=0:
        raise ValueError('compatible factors and positive ridge required')
    gram = y.T@y; k=y.shape[1]; out=np.zeros((counts.shape[0],k))
    for u in range(len(counts)):
        seen = counts[u]>0; ys=y[seen]; c=confidence[u,seen]
        a = gram+(ys.T*(c-1))@ys+regularization*np.eye(k)
        b = ys.T@c
        out[u] = np.linalg.solve(a,b)
    return out


def objective(counts, x, y, alpha=4., regularization=.2):
    p,c=signals(counts,alpha)
    return float(np.sum(c*(p-x@y.T)**2)+regularization*(np.sum(x*x)+np.sum(y*y)))


def fit(counts, rank=2, steps=15, alpha=4., regularization=.2, seed=4):
    r=np.asarray(counts,float); signals(r,alpha)
    if not isinstance(rank,int) or rank<1 or not isinstance(steps,int) or steps<0 or not np.isfinite(regularization) or regularization<=0:
        raise ValueError('positive rank/ridge and nonnegative steps required')
    rng=np.random.default_rng(seed);x=rng.normal(0,.1,(len(r),rank));y=rng.normal(0,.1,(r.shape[1],rank))
    history=[objective(r,x,y,alpha,regularization)]
    for _ in range(steps):
        x=solve_rows(r,y,alpha,regularization);history.append(objective(r,x,y,alpha,regularization))
        y=solve_rows(r.T,x,alpha,regularization);history.append(objective(r,x,y,alpha,regularization))
    return x,y,history


def recommend(counts, x, y, user, k=3):
    if not isinstance(k,int) or k<0:raise ValueError('nonnegative k required')
    scores=x[user]@y.T
    return sorted([i for i in range(len(y)) if counts[user,i]==0],key=lambda i:(-scores[i],i))[:k]


def demo():
    r=np.array([[5,2,0,0,0,0],[2,3,1,0,0,0],[0,1,4,0,0,0],[0,0,0,5,2,0],[0,0,0,2,3,4],[0,0,0,0,0,0]],float)
    p,c=signals(r);x,y,h=fit(r)
    low=solve_rows(np.array([[1.,0.]]),np.array([[1.],[1.]]),alpha=1,regularization=1)
    high=solve_rows(np.array([[1.,0.]]),np.array([[1.],[1.]]),alpha=9,regularization=1)
    return dict(counts=r.tolist(),preference=p.tolist(),confidence=c.tolist(),history=h,
                recommendations=recommend(r,x,y,0),scores=(x@y.T).tolist(),
                cold_user=x[-1].tolist(),confidence_example=[float(low[0,0]),float(high[0,0])])


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
