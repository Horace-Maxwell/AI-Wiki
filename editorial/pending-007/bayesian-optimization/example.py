import numpy as np
from math import erf,exp,sqrt,pi


def kernel(a,b):return np.exp(-.5*(np.asarray(a)[:,None]-np.asarray(b)[None,:])**2)


def posterior(observed,values,candidates,jitter=1e-8):
    x,y,q=[np.asarray(v,dtype=float) for v in (observed,values,candidates)]
    if x.ndim!=1 or y.shape!=x.shape or q.ndim!=1 or not 1<=x.size<=32 or not q.size:raise ValueError('matched observations and candidate vector required')
    if not all(np.isfinite(v).all() for v in (x,y,q)) or len(set(x))!=len(x) or not np.isfinite(jitter) or jitter<=0:raise ValueError('finite unique observations and positive jitter required')
    L=np.linalg.cholesky(kernel(x,x)+jitter*np.eye(len(x)))
    alpha=np.linalg.solve(L.T,np.linalg.solve(L,y));cross=kernel(x,q)
    mu=cross.T@alpha;v=np.linalg.solve(L,cross);variance=1-np.sum(v*v,axis=0)
    if np.min(variance)<-1e-8:raise ValueError('invalid posterior variance')
    return mu,np.sqrt(np.maximum(variance,0))


def expected_improvement(mu,sigma,best):
    if not all(np.isfinite(v) for v in (mu,sigma,best)) or sigma<0:raise ValueError('finite mean/best and nonnegative deviation required')
    delta=best-mu
    if sigma==0:return max(delta,0.)
    z=delta/sigma
    return max(0.,delta*(1+erf(z/sqrt(2)))/2+sigma*exp(-z*z/2)/sqrt(2*pi))


def optimize(objective,candidates,budget=6):
    grid=sorted(set(float(x) for x in candidates))
    if len(grid)<2 or not all(np.isfinite(x) for x in grid) or type(budget) is not int or not 2<=budget<=min(32,len(grid)):raise ValueError('finite grid and valid evaluation budget required')
    seen=[grid[0],grid[-1]];values=[float(objective(x)) for x in seen];trace=[]
    while len(seen)<budget:
        remaining=[x for x in grid if x not in seen];mu,sd=posterior(seen,values,remaining)
        ei=[expected_improvement(m,s,min(values)) for m,s in zip(mu,sd)]
        i=max(range(len(remaining)),key=lambda j:(ei[j],-remaining[j]))
        x=remaining[i];y=float(objective(x));trace.append((x,mu[i],sd[i],ei[i],y));seen.append(x);values.append(y)
    return seen,values,trace


def objective(x):return (x-.35)**2+.1*np.sin(5*x)


if __name__=='__main__':
    grid=np.linspace(-2,2,9);seen,values,trace=optimize(objective,grid)
    print('queried points:',seen)
    print('next x / predicted mean / sigma / EI / observed objective:')
    for row in trace:print([round(float(v),9) for v in row])
    i=int(np.argmin(values));print('best observed point / value:',seen[i],round(values[i],9))
    print('equal mean, more uncertainty:',round(expected_improvement(1,0,1),9),round(expected_improvement(1,1,1),9))
