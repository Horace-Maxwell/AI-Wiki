"""Actual low-rank factor training against a matrix with a known SVD oracle."""
import json
import numpy as np

def initialize(rank,zero_both=False):
    if type(rank) is not int or not 1<=rank<=4:raise ValueError('Rank1 through4 required')
    rng=np.random.default_rng(13)
    return (np.zeros((rank,4)) if zero_both else rng.normal(0,.1,(rank,4))),np.zeros((4,rank))
def fixture():
    w0=np.random.default_rng(7).normal(size=(4,4));delta=np.diag([2.,1.,.5,0.])
    return w0,delta,np.eye(4)
def objective(a,b,w0,x,y,scale=1.):
    if not np.isfinite(scale) or scale<=0:raise ValueError('Positive finite scale required')
    err=x@(w0+scale*b@a).T-y;g=err.T@x/len(x)
    return float(np.sum(err**2)/(2*len(x))),scale*b.T@g,scale*g@a.T

def train(rank,steps=2000,zero_both=False):
    if type(steps) is not int or not 0<=steps<=10000:raise ValueError('Bounded integer steps required')
    w0,delta,x=fixture();y=x@(w0+delta).T;a,b=initialize(rank,zero_both);history=[]
    for i in range(steps+1):
        loss,ga,gb=objective(a,b,w0,x,y)
        if i%250==0 or i==steps:history.append(dict(step=i,loss=loss))
        if i<steps:a-=.25*ga;b-=.25*gb
    return dict(a=a,b=b,w0=w0,delta=delta,x=x,trace=history)
def demo():
    runs=[]
    for rank in [1,2,3]:
        r=train(rank);a,b,w0,x=r['a'],r['b'],r['w0'],r['x'];singular=np.linalg.svd(r['delta'],compute_uv=False)
        separate=x@w0.T+(x@a.T)@b.T;merged=x@(w0+b@a).T
        runs.append(dict(rank=rank,trainable=a.size+b.size,full_weight_parameters=w0.size,final_loss=r['trace'][-1]['loss'],oracle_loss=float(np.sum(singular[rank:]**2)/8),merge_error=float(np.max(abs(separate-merged))),update_rank=int(np.linalg.matrix_rank(b@a,tol=1e-8)),trace=r['trace']))
    dead=train(2,steps=10,zero_both=True)
    return dict(runs=runs,zero_both_loss=dead['trace'][-1]['loss'],scope='Alpha/r=1, identity design, float64, no dropout; tiny rank2 factors already equal full weight count')
if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
