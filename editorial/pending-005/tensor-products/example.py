import numpy as np


def pair_action(a,x,b):
    values=[]
    for raw in (a,x,b):
        v=np.asarray(raw)
        if v.ndim != 2 or any(s == 0 or s > 16 for s in v.shape):
            raise ValueError('nonempty matrices with axes at most 16 required')
        if v.dtype.kind not in 'iu' or np.any(v < -10) or np.any(v > 10):
            raise ValueError('integer entries in [-10,10] required')
        values.append(v.astype(np.int64))
    a,x,b=values
    if a.shape[1] != x.shape[0] or b.shape[1] != x.shape[1]:
        raise ValueError('expected A(m,n), X(n,q), B(p,q)')
    structured=a@x@b.T
    large=np.kron(b,a)
    flattened=large@x.ravel(order='F')
    explicit=flattened.reshape(structured.shape,order='F')
    return structured,explicit,large.shape


if __name__ == '__main__':
    a=[[1,2],[-1,0]]
    x=[[1,2],[3,4]]
    b=[[1,0],[0,1],[1,-1]]
    direct,expanded,shape=pair_action(a,x,b)
    assert np.array_equal(direct,expanded)
    print('result:',direct.tolist())
    print('column vector:',direct.ravel(order='F').tolist())
    print('Kronecker shape:',shape)
