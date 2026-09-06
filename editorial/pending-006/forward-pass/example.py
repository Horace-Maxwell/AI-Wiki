import numpy as np


def forward(x, w1, b1, w2, b2):
    arrays=[]
    for value in (x,w1,b1,w2,b2):
        a=np.asarray(value)
        if a.dtype.kind not in 'iuf':
            raise ValueError('numeric arrays required')
        a=a.astype(np.float64,copy=True)
        if not np.all(np.isfinite(a)) or np.any(np.abs(a)>1000):
            raise ValueError('bounded finite numeric arrays required')
        arrays.append(a)
    x,w1,b1,w2,b2=arrays
    if (x.ndim,w1.ndim,b1.ndim,w2.ndim,b2.ndim)!=(2,2,1,2,1):
        raise ValueError('matrices and one-dimensional biases required')
    if any(not 1<=d<=32 for a in arrays for d in a.shape):
        raise ValueError('every dimension must be from 1 to 32')
    n,d=x.shape;h=w1.shape[1];q=w2.shape[1]
    if w1.shape!=(d,h) or b1.shape!=(h,) or w2.shape!=(h,q) or b2.shape!=(q,):
        raise ValueError('incompatible layer shapes')
    z=x@w1+b1
    hidden=np.maximum(z,0)
    output=hidden@w2+b2
    return output,{'preactivation':z,'hidden':hidden}


if __name__=='__main__':
    x=[[1,2],[-1,0],[2,-1]]
    w1=[[1,-1,2],[0,1,-1]];b1=[0,1,0]
    w2=[[1,0],[0,-1],[2,1]];b2=[0.5,-0.5]
    y,cache=forward(x,w1,b1,w2,b2)
    for name,array in [*cache.items(),('output',y)]:
        print(name,'shape',array.shape,'values',array.tolist())
    split=np.concatenate([forward([row],w1,b1,w2,b2)[0] for row in x])
    print('single-row evaluation equals full batch:',np.array_equal(y,split))
