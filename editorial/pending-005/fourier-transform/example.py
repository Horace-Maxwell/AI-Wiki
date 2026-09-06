import numpy as np


def analyze(values):
    x=np.asarray(values)
    if x.ndim!=1 or not 1 <= len(x) <= 32 or x.dtype.kind not in 'iufc':
        raise ValueError('1 to 32 numeric scalar samples required')
    x=x.astype(np.complex128)
    if not np.all(np.isfinite(x)) or np.any(np.abs(x)>1e6):
        raise ValueError('finite samples with magnitude at most 1e6 required')
    n=len(x);indices=np.arange(n)
    basis=np.exp(-2j*np.pi*np.outer(indices,indices)/n)
    direct=basis@x
    fast=np.fft.fft(x)
    restored=np.fft.ifft(fast)
    np.testing.assert_allclose(direct,fast,atol=1e-7,rtol=1e-12)
    np.testing.assert_allclose(restored,x,atol=1e-7,rtol=1e-12)
    return fast,restored


if __name__ == '__main__':
    n=np.arange(8)
    signal=1+2*np.cos(2*np.pi*n/8)+np.sin(4*np.pi*n/8)
    spectrum,restored=analyze(signal)
    expected=np.array([8,8,-4j,0,0,0,4j,8])
    np.testing.assert_allclose(spectrum,expected,atol=1e-12,rtol=0)
    time_energy=float(np.sum(np.abs(signal)**2))
    spectral_energy=float(np.sum(np.abs(spectrum)**2)/8)
    print('nonzero bins:',[(k,int(round(z.real)),int(round(z.imag)))
                           for k,z in enumerate(spectrum) if abs(z)>1e-10])
    print('time energy:',round(time_energy,10))
    print('spectral energy / N:',round(spectral_energy,10))
    print('inverse reconstruction:',bool(np.allclose(restored,signal,atol=1e-12,rtol=0)))
