"""Original source-filter and no-momentum Griffin-Lim teaching computation.

Circular boundaries and full orthonormal FFT are explicit teaching choices.
This makes the least-squares projection exact; it is not librosa's defaults.
Synthetic excitation only, no intelligible speech or quality benchmark.
"""
import json
import numpy as np


def real_array(value,ndim,bound=10000):
    a=np.asarray(value)
    if a.dtype.kind not in 'fiu' or a.ndim!=ndim or a.size==0 or a.size>262144 or not np.isfinite(a).all() or np.any((a < -bound)|(a > bound)):raise ValueError('Invalid bounded real array')
    return a.astype(float)


def geometry(n,length,hop):
    if any(type(v) is not int for v in (n,length,hop)) or not 16<=n<=2048 or not 8<=length<=min(n,256) or length%2 or not 1<=hop<=length//2 or n%hop or length%hop:raise ValueError('Use bounded circular frames with a dividing hop')
    indices=(np.arange(0,n,hop)[:,None]+np.arange(length))%n
    window=np.sin(np.pi*(np.arange(length)+.5)/length)
    return indices,window


def stft(signal,length=32,hop=8):
    x=real_array(signal,1);indices,w=geometry(len(x),length,hop)
    return np.fft.fft(x[indices]*w,axis=1,norm='ortho')


def istft(spectrum,n,hop=8):
    s=np.asarray(spectrum)
    if s.dtype.kind not in 'fciu' or s.ndim!=2 or not np.isfinite(s).all() or s.size>262144:raise ValueError('Invalid spectrum')
    indices,w=geometry(n,s.shape[1],hop)
    if s.shape!=indices.shape or np.any(abs(s)>10000):raise ValueError('Spectrum shape/range mismatch')
    if not np.allclose(s,np.conj(s[:,(-np.arange(s.shape[1]))%s.shape[1]]),atol=1e-10,rtol=1e-12):raise ValueError('A real signal requires conjugate symmetry')
    frames=np.fft.ifft(s,axis=1,norm='ortho').real
    out=np.zeros(n);den=np.zeros(n)
    np.add.at(out,indices.ravel(),(frames*w).ravel())
    np.add.at(den,indices.ravel(),np.broadcast_to(w*w,indices.shape).ravel())
    return out/den


def reconstruct(magnitudes,n,hop=8,iterations=40,seed=3):
    m=real_array(magnitudes,2,bound=32);indices,_=geometry(n,m.shape[1],hop)
    if m.shape!=indices.shape or np.any(m<0) or not np.allclose(m,m[:,(-np.arange(m.shape[1]))%m.shape[1]],atol=1e-12,rtol=0):raise ValueError('Use nonnegative symmetric magnitudes')
    if type(iterations) is not int or not 0<=iterations<=100 or type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid iterations/seed')
    x=np.random.default_rng(seed).normal(size=n);history=[]
    for step in range(iterations+1):
        s=stft(x,m.shape[1],hop);amplitude=abs(s)
        history.append(float(np.mean((amplitude-m)**2)))
        if step<iterations:
            phase=np.divide(s,amplitude,out=np.ones_like(s),where=amplitude>0)
            x=istft(m*phase,n,hop)
    return dict(signal=x,history=history,spectrum=stft(x,m.shape[1],hop))


def source_filter(f0=125,fs=8000,n=512,formants=(700,1100,2500),bandwidths=(100,120,180),noise=0.,seed=0):
    if type(fs) is not int or not 4000<=fs<=48000 or type(n) is not int or not 16<=n<=2048 or type(f0) not in (int,float) or not 40<=f0<fs/4 or type(noise) not in (int,float) or not 0<=noise<=1 or type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid excitation settings')
    f=real_array(formants,1,24000);b=real_array(bandwidths,1,1000)
    if not 1<=len(f)<=6 or b.shape!=f.shape or np.any(f<=0) or np.any(f>=fs/2) or np.any(b<10):raise ValueError('Invalid resonances')
    t=np.arange(n)/fs;harmonics=int(np.floor((fs/2-1)/f0))
    excitation=sum(np.cos(2*np.pi*k*f0*t)/k for k in range(1,harmonics+1))
    excitation/=np.max(abs(excitation));excitation=(1-noise)*excitation+noise*np.random.default_rng(seed).normal(0,.3,n)
    y=excitation.copy();poles=[]
    for center,width in zip(f,b):
        radius=np.exp(-np.pi*width/fs);a=2*radius*np.cos(2*np.pi*center/fs);out=np.zeros(n)
        for i in range(n):out[i]=(1-radius)*y[i]+(a*out[i-1] if i else 0)-(radius**2*out[i-2] if i>1 else 0)
        y=out;poles.append(float(radius))
    peak=float(np.max(abs(y)));y=y/peak if peak else y
    return dict(signal=y,excitation=excitation,pole_radii=poles,raw_peak=peak,formants=f,f0=f0)


def demo():
    low=source_filter();high=source_filter(f0=250);mixed=source_filter(noise=.5)
    x=low['signal'];m=abs(stft(x));result=reconstruct(m,len(x));other=reconstruct(m,len(x),seed=8)
    return dict(protocol=dict(n=512,fs=8000,length=32,hop=8,boundary='circular',iterations=40,momentum=0),
        source_filter=dict(f0=[125,250],formants=low['formants'].tolist(),pole_radii=low['pole_radii'],peak_normalized=True,low=low['signal'].tolist(),high=high['signal'].tolist(),mixed=mixed['signal'].tolist()),
        recovery=dict(history=result['history'],signal=result['signal'].tolist(),waveform_mse=float(np.mean((x-result['signal'])**2)),other_seed_mse=float(np.mean((x-other['signal'])**2)),sign_flipped_magnitude_error=float(np.max(abs(abs(stft(-x))-m)))),
        roundtrip_error=float(np.max(abs(istft(stft(x),len(x))-x))))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
