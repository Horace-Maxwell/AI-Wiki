import numpy as np


def layernorm(x, shape, gamma, beta, eps=1e-5):
    x=np.array(x,dtype=np.float64,copy=True)
    if not 2<=x.ndim<=4 or not 0<x.size<=4096 or any(d==0 for d in x.shape):raise ValueError('bounded nonempty tensor required')
    if not isinstance(shape,tuple) or not 1<=len(shape)<x.ndim or any(type(d) is not int or d<1 for d in shape):raise ValueError('positive trailing shape excluding batch axis required')
    if x.shape[-len(shape):]!=shape:raise ValueError('normalized shape must match trailing dimensions')
    gamma,beta=[np.array(v,dtype=np.float64,copy=True) for v in (gamma,beta)]
    if gamma.shape!=shape or beta.shape!=shape:raise ValueError('affine arrays must match normalized shape')
    if any(not np.isfinite(v).all() or np.any(np.abs(v)>1000) for v in (x,gamma,beta)):raise ValueError('finite bounded entries required')
    if type(eps) not in (int,float) or not np.isfinite(eps) or not 1e-12<=eps<=1000:raise ValueError('bounded positive epsilon required')
    axes=tuple(range(x.ndim-len(shape),x.ndim))
    mean=x.mean(axis=axes,keepdims=True)
    var=((x-mean)**2).mean(axis=axes,keepdims=True)
    return gamma*(x-mean)/np.sqrt(var+eps)+beta,mean,var


if __name__=='__main__':
    x=np.array([[[1,2,3],[11,12,13]],[[2,4,6],[4,8,12]]],dtype=float)
    y,mean,var=layernorm(x,(3,),[2,1,.5],[0,1,-1],eps=1/3)
    print('last-feature output:',np.round(y,6).tolist())
    print('last-feature means:',mean[...,0].tolist())
    _,wide_mean,wide_var=layernorm(x,(2,3),np.ones((2,3)),np.zeros((2,3)),eps=1/3)
    print('time-feature means:',wide_mean[:,0,0].tolist())
    print('time-feature variances:',np.round(wide_var[:,0,0],6).tolist())
    singleton=layernorm([[7]],(1,),[3],[2])[0]
    print('one-feature output:',singleton.tolist())
