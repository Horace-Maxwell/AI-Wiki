import numpy as np


def groupnorm(x, groups, gamma, beta, eps=1e-5):
    x=np.array(x,dtype=np.float64,copy=True)
    if x.ndim!=3 or not 0<x.size<=4096 or any(d==0 for d in x.shape):raise ValueError('bounded nonempty N,C,S tensor required')
    n,c,s=x.shape
    if type(groups) is not int or not 1<=groups<=c or c%groups:raise ValueError('group count must divide channels')
    gamma,beta=[np.array(v,dtype=np.float64,copy=True) for v in (gamma,beta)]
    if gamma.shape!=(c,) or beta.shape!=(c,):raise ValueError('one affine pair per channel required')
    if any(not np.isfinite(v).all() or np.any(np.abs(v)>1000) for v in (x,gamma,beta)):raise ValueError('finite bounded entries required')
    if type(eps) not in (int,float) or not np.isfinite(eps) or not 1e-12<=eps<=1000:raise ValueError('bounded positive epsilon required')
    width=c//groups;out=np.empty_like(x);means=np.empty((n,groups));variances=np.empty_like(means)
    for sample in range(n):
        for group in range(groups):
            start=group*width;stop=start+width
            block=x[sample,start:stop,:];mean=block.mean();var=((block-mean)**2).mean()
            out[sample,start:stop,:]=(block-mean)/np.sqrt(var+eps)
            means[sample,group]=mean;variances[sample,group]=var
    return out*gamma[None,:,None]+beta[None,:,None],means,variances


if __name__=='__main__':
    x=np.array([[[0,2],[4,6],[10,12],[14,16]]],dtype=float)
    for groups in (1,2,4):
        y,m,v=groupnorm(x,groups,[1,1,1,1],[0,0,0,0],eps=4)
        print('groups:',groups,'means:',m.tolist(),'variances:',v.tolist())
        print('output:',np.round(y,6).tolist())
    affine=groupnorm(x,2,[1,2,1,2],[0,1,0,1],eps=4)[0]
    print('per-channel affine output:',np.round(affine,6).tolist())
