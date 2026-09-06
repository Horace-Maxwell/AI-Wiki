import numpy as np


def array(value):
    a=np.array(value,dtype=np.float64,copy=True)
    if not np.isfinite(a).all() or np.any(np.abs(a)>1000):
        raise ValueError('finite entries with magnitude at most 1000 required')
    return a


def batchnorm(x,gamma,beta,running_mean,running_var,training=True,eps=1e-5,momentum=0.1):
    x=array(x)
    if x.ndim!=2 or not 1<=x.shape[0]<=32 or not 1<=x.shape[1]<=8:raise ValueError('bounded N by C array required')
    gamma,beta,old_mean,old_var=[array(v) for v in (gamma,beta,running_mean,running_var)]
    if any(v.shape!=(x.shape[1],) for v in (gamma,beta,old_mean,old_var)):raise ValueError('C-element state vectors required')
    if np.any(old_var<0):raise ValueError('nonnegative running variance required')
    if type(training) is not bool:raise ValueError('Boolean training flag required')
    if type(eps) not in (int,float) or not np.isfinite(eps) or not 1e-12<=eps<=1000:raise ValueError('bounded positive epsilon required')
    if type(momentum) not in (int,float) or not np.isfinite(momentum) or not 0<=momentum<=1:raise ValueError('momentum must be in [0,1]')
    if training:
        n=len(x)
        if n<2:raise ValueError('tracked training needs at least two observations')
        mean=x.mean(axis=0);var=((x-mean)**2).mean(axis=0)
        new_mean=(1-momentum)*old_mean+momentum*mean
        new_var=(1-momentum)*old_var+momentum*var*n/(n-1)
    else:
        mean,var=old_mean,old_var
        new_mean,new_var=old_mean.copy(),old_var.copy()
    normalized=(x-mean)/np.sqrt(var+eps)
    return gamma*normalized+beta,new_mean,new_var


def training_jacobians(x,gamma,eps):
    x=array(x);gamma=array(gamma)
    # Reuse the public forward contract before constructing a dense Jacobian.
    c=x.shape[1] if x.ndim==2 else 0
    batchnorm(x,gamma,np.zeros(c),np.zeros(c),np.ones(c),eps=eps)
    n=len(x);centered=x-x.mean(axis=0);var=(centered**2).mean(axis=0)
    result=[]
    for j in range(c):
        v=centered[:,j];s=np.sqrt(var[j]+eps)
        result.append(gamma[j]/s*(np.eye(n)-np.ones((n,n))/n-np.outer(v,v)/(n*(var[j]+eps))))
    return np.stack(result)


if __name__=='__main__':
    x=np.array([[1,2],[2,4],[3,6]],dtype=float)
    gamma=np.array([2,np.sqrt(3)]);beta=np.array([1,-1])
    y,mean,var=batchnorm(x,gamma,beta,[0,0],[1,1],eps=1/3,momentum=0.5)
    evaluated,_,_=batchnorm(x,gamma,beta,mean,var,training=False,eps=1/3,momentum=0.5)
    print('training output:',np.round(y,6).tolist())
    print('running mean:',mean.tolist(),'running variance:',var.tolist())
    print('evaluation output:',np.round(evaluated,6).tolist())
    print('first-channel Jacobian:',np.round(training_jacobians(x,gamma,1/3)[0],6).tolist())
