import numpy as np


def project_tokens(x, w):
    x, w = np.asarray(x), np.asarray(w)
    if x.ndim != 3 or w.ndim != 2:
        raise ValueError('expected X(batch,token,channel), W(channel,output)')
    if any(s == 0 or s > 32 for s in (*x.shape, *w.shape)):
        raise ValueError('axis lengths must be in [1,32]')
    if x.shape[2] != w.shape[0]:
        raise ValueError('channel dimensions differ')
    if x.dtype.kind not in 'iu' or w.dtype.kind not in 'iu':
        raise ValueError('integer arrays required')
    if np.any(x < -100) or np.any(x > 100) or np.any(w < -100) or np.any(w > 100):
        raise ValueError('entries must be in [-100,100]')
    return np.einsum('btc,co->bto',x.astype(np.int64),w.astype(np.int64))


if __name__ == '__main__':
    x=np.arange(12).reshape(2,3,2)
    w=np.array([[1,-1],[2,0]])
    y=project_tokens(x,w)
    swapped=np.transpose(x,(1,0,2))
    regrouped=x.reshape(3,2,2)
    assert swapped[1,0,0] == x[0,1,0] == 2
    assert regrouped[1,0,0] == 4
    print('output shape:',y.shape)
    print('output:',y.tolist())
    print('same shape, different meaning:',swapped.shape == regrouped.shape,
          np.array_equal(swapped,regrouped))
