"""Original NumPy blocks; symmetric padding, single-image HWC, inference BN."""
import numpy as np


def positive(n):
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError('expected a positive integer')
    return int(n)


def image(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 3 or min(x.shape) < 1 or not np.isfinite(x).all():
        raise ValueError('expected finite nonempty HWC input')
    return x


def depthwise(x, w, stride=1):
    x, w, stride = image(x), np.asarray(w, dtype=float), positive(stride)
    if (w.ndim != 3 or w.shape[0] != w.shape[1] or w.shape[0] % 2 != 1
            or w.shape[2] != x.shape[2] or not np.isfinite(w).all()):
        raise ValueError('expected odd square KH-KW-C weights')
    k = w.shape[0]
    z = np.pad(x, ((k//2,k//2),(k//2,k//2),(0,0)))
    y = np.empty(((x.shape[0]+stride-1)//stride, (x.shape[1]+stride-1)//stride, x.shape[2]))
    for i in range(y.shape[0]):
        for j in range(y.shape[1]):
            y[i,j] = (z[i*stride:i*stride+k,j*stride:j*stride+k]*w).sum(axis=(0,1))
    return y


def pointwise(x, w):
    x, w = image(x), np.asarray(w, dtype=float)
    if w.ndim != 2 or min(w.shape) < 1 or w.shape[0] != x.shape[2] or not np.isfinite(w).all():
        raise ValueError('pointwise weights must have shape Cin-Cout')
    return x @ w


def bn(x, norm):
    x = image(x)
    g,b,m,v = [np.asarray(a,dtype=float) for a in norm]
    if any(a.shape != (x.shape[2],) or not np.isfinite(a).all() for a in (g,b,m,v)) or (v < 0).any():
        raise ValueError('invalid inference BN vectors')
    return g*(x-m)/np.sqrt(v+1e-5)+b


def norm(c):
    c=positive(c)
    return (np.ones(c),np.zeros(c),np.zeros(c),np.ones(c))


def v1(x, dw, pw, norms, stride=1):
    z=np.maximum(bn(depthwise(x,dw,stride),norms[0]),0)
    return np.maximum(bn(pointwise(z,pw),norms[1]),0)


def v2(x, weights, norms, stride=1):
    x=image(x)
    expansion, dw, projection = weights
    z=np.clip(bn(pointwise(x,expansion),norms[0]),0,6)
    z=np.clip(bn(depthwise(z,dw,stride),norms[1]),0,6)
    y=bn(pointwise(z,projection),norms[2])
    # No ReLU after projection or after the narrow shortcut addition.
    return x+y if stride==1 and x.shape[2]==y.shape[2] else y


def costs(h,w,cin,cout,k=3,expansion=6,stride=1):
    h,w,cin,cout,k,expansion,stride=map(positive,(h,w,cin,cout,k,expansion,stride))
    ho,wo=(h+stride-1)//stride,(w+stride-1)//stride
    e=expansion*cin
    standard=k*k*cin*cout
    separable=k*k*cin+cin*cout
    inverted=cin*e+k*k*e+e*cout
    return dict(standard_weights=standard,separable_weights=separable,
                standard_macs=ho*wo*standard,separable_macs=ho*wo*separable,
                inverted_weights=inverted,
                inverted_macs=h*w*cin*e+ho*wo*(k*k*e+e*cout))


if __name__=='__main__':
    print('layer costs:',costs(8,8,4,8,expansion=2))
    rng=np.random.default_rng(3);x=rng.normal(0,1,(5,5,4))
    weights=(rng.normal(0,.1,(4,8)),rng.normal(0,.1,(3,3,8)),rng.normal(0,.1,(8,4)))
    norms=(norm(8),norm(8),norm(4))
    print('V2 stride-1/2 shapes:',v2(x,weights,norms).shape,v2(x,weights,norms,2).shape)
    print('V1 block shape:',v1(x,np.ones((3,3,4)),np.ones((4,8)),[norm(4),norm(8)]).shape)
    z=np.linspace(-3,3,7);pair=np.stack((np.maximum(z,0),np.maximum(-z,0)),axis=1)
    print('signed reconstruction:',(pair[:,0]-pair[:,1]).tolist())
