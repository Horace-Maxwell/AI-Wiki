import numpy as np
from math import isfinite, log, sqrt
from numbers import Real


def gp_predict(x, y, test, length=1.0, signal_variance=1.0,
               noise_variance=0.25, jitter=0.0):
    def scalar(v, low, high, name, strict=False):
        if isinstance(v,(bool,np.bool_)) or not isinstance(v,Real) or not isfinite(v) or not low<=v<=high or (strict and v==low):
            raise ValueError('invalid '+name)
        return float(v)
    def vector(values, cap, bound, name):
        values=list(values)
        if not 1<=len(values)<=cap:raise ValueError('invalid '+name+' length')
        for v in values:scalar(v,-bound,bound,name)
        return np.array(values,dtype=float)
    x=vector(x,32,1000,'training inputs');y=vector(y,32,1e6,'targets')
    test=vector(test,64,1000,'test inputs')
    if len(x)!=len(y):raise ValueError('training inputs and targets must match')
    length=scalar(length,1e-3,1e3,'length scale')
    signal_variance=scalar(signal_variance,0,1e3,'signal variance',True)
    noise_variance=scalar(noise_variance,0,1e3,'noise variance')
    jitter=scalar(jitter,0,.01,'jitter')
    def kernel(a,b):return signal_variance*np.exp(-.5*((a[:,None]-b[None,:])/length)**2)
    covariance=kernel(x,x)+(noise_variance+jitter)*np.eye(len(x))
    lower=np.linalg.cholesky(covariance)
    alpha=np.linalg.solve(lower.T,np.linalg.solve(lower,y))
    cross=kernel(x,test);v=np.linalg.solve(lower,cross)
    mean=cross.T@alpha
    latent=signal_variance-np.sum(v*v,axis=0)
    if np.any(latent < -1e-10*signal_variance):
        raise ArithmeticError('materially negative predictive variance')
    latent=np.maximum(latent,0)
    return mean,latent,latent+noise_variance


if __name__=='__main__':
    length=sqrt(1/(2*log(2)))
    mean,latent,observed=gp_predict([0,1],[1,-1],[0,1],length=length)
    print('RBF length scale:',f'{length:.12f}')
    print('posterior means:',*[f'{v:.12f}' for v in mean])
    print('latent variances:',*[f'{v:.12f}' for v in latent])
    print('fresh-observation variances:',*[f'{v:.12f}' for v in observed])
    exact=gp_predict([0,1],[1,-1],[0,1],length=length,noise_variance=0)
    print('noise-free means:',*[f'{v:.12f}' for v in exact[0]])
    print('noise-free maximum latent variance:',f'{max(exact[1]):.3g}')
