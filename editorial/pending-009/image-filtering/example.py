import numpy as np

def filter2d(image, kernel, operation='correlation', padding='edge'):
    a, k = np.asarray(image,dtype=float), np.asarray(kernel,dtype=float)
    if a.ndim != 2 or min(a.shape,default=0) < 1 or not np.isfinite(a).all():
        raise ValueError('image must be a finite nonempty 2D array')
    if k.ndim != 2 or min(k.shape,default=0) < 1 or any(n%2==0 for n in k.shape) or not np.isfinite(k).all():
        raise ValueError('kernel must be finite with positive odd dimensions')
    if operation not in ('correlation','convolution') or padding not in ('edge','zero'):
        raise ValueError('unknown operation or padding')
    if operation == 'convolution':
        k = k[::-1,::-1]
    ry, rx = k.shape[0]//2, k.shape[1]//2
    padded = np.pad(a,((ry,ry),(rx,rx)),mode='edge' if padding=='edge' else 'constant')
    out = np.zeros_like(a)
    for y in range(k.shape[0]):
        for x in range(k.shape[1]):
            out += k[y,x] * padded[y:y+a.shape[0],x:x+a.shape[1]]
    return out

def separable(image, horizontal, vertical, padding='edge'):
    h,v = np.asarray(horizontal,dtype=float),np.asarray(vertical,dtype=float)
    if h.ndim != 1 or v.ndim != 1:
        raise ValueError('separable factors must be vectors')
    return filter2d(filter2d(image,h[None,:],padding=padding),v[:,None],padding=padding)

if __name__ == '__main__':
    h=np.array([.25,.5,.25]); kernel=np.outer(h,h)
    print('one pixel, edge:', filter2d([[7]],kernel).item())
    print('one pixel, zero:', filter2d([[7]],kernel,padding='zero').item())
    ramp=np.tile(np.arange(5,dtype=float),(5,1)); derivative=[[-.5,0,.5]]
    print('correlation derivative:', filter2d(ramp,derivative)[2,2])
    print('convolution derivative:', filter2d(ramp,derivative,operation='convolution')[2,2])
    print('separable agrees:', np.allclose(filter2d(ramp,kernel),separable(ramp,h,h)))
