import numpy as np

A = np.array([.5,.8]); B = np.array([1.,.5]); C = np.array([1.,-1.]); D = .1


def scan(inputs, state=None):
    u = np.asarray(inputs,dtype=float); h = np.zeros(2) if state is None else np.array(state,dtype=float,copy=True)
    if u.ndim != 1 or not 1 <= len(u) <= 64 or h.shape != (2,) or not np.isfinite(np.r_[u,h]).all():
        raise ValueError('Use 1 to 64 finite inputs and a two-coordinate state.')
    output = []
    for value in u:
        h = A*h+B*value
        output.append(float(C@h+D*value))
    return np.array(output),h


def impulse_kernel(length):
    if type(length) is not int or not 1 <= length <= 64:
        raise ValueError('Kernel length must be an integer from 1 to 64.')
    result = np.array([C@(A**lag*B) for lag in range(length)])
    result[0] += D
    return result


def fft_convolution(inputs,kernel):
    size = len(inputs)+len(kernel)-1
    padded = 1 << (size-1).bit_length()
    result = np.fft.irfft(np.fft.rfft(inputs,padded)*np.fft.rfft(kernel,padded),padded)
    return result[:len(inputs)]


def zoh_diagonal(a,b,step):
    a,b = np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.ndim != 1 or a.shape != b.shape or not 1 <= a.size <= 8 or not np.isfinite(np.r_[a,b,step]).all() or not 0 < step <= 1:
        raise ValueError('Use matching finite diagonal coefficients and a step in (0,1].')
    scaled = a*step; abar = np.exp(scaled)
    factor = np.full_like(a,step); np.divide(np.expm1(scaled),a,out=factor,where=a!=0)
    return abar,factor*b


if __name__ == '__main__':
    u = np.array([1.,0,2,-1,0,.5,0,1]); y,state = scan(u); k = impulse_kernel(len(u))
    direct = np.convolve(u,k)[:len(u)]; fast = fft_convolution(u,k)
    first, saved = scan(u[:4]); second,_ = scan(u[4:],saved); reset,_ = scan(u[4:])
    print('kernel first four',k[:4].round(9).tolist(),'output',y.round(9).tolist())
    print('recurrence / direct discrepancy',float(np.max(np.abs(y-direct))),'FFT discrepancy',float(np.max(np.abs(y-fast))))
    print('chunk restore discrepancy',float(np.max(np.abs(np.r_[first,second]-y))),'reset discrepancy',round(float(np.max(np.abs(reset-y[4:]))),9))
    abar,bbar = zoh_diagonal([-1.,0.],[1.,2.],.5)
    print('ZOH diagonal A',abar.round(9).tolist(),'B',bbar.round(9).tolist())
