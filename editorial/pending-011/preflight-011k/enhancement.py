"""Original bounded offline spectral enhancement; no learned acoustic model.

NumPy only. Sine-window STFT, 50% overlap, explicit squared-window division.
A separate, declared noise-only calibration recording is required.
"""
import json
import numpy as np


def signal(values):
    raw=np.asarray(values)
    if raw.dtype.kind not in 'fiu' or raw.ndim!=1 or not 1<=len(raw)<=4096:raise ValueError('Use 1..4096 real samples')
    x=raw.astype(float)
    if not np.isfinite(x).all() or np.max(abs(x))>8:raise ValueError('Finite samples bounded by 8 required')
    return x


def analyze(values,frame=64):
    x=signal(values)
    if type(frame) is not int or not 8<=frame<=256 or frame%2:raise ValueError('Use an even frame from 8..256')
    hop=frame//2;left=hop;work=np.pad(x,(left,frame));work=np.pad(work,(0,(-(len(work)-frame))%hop))
    starts=np.arange(0,len(work)-frame+1,hop);w=np.sin(np.pi*(np.arange(frame)+.5)/frame)
    z=np.fft.rfft(np.array([work[i:i+frame]*w for i in starts]),axis=1)
    return dict(z=z,window=w,starts=starts,left=left,length=len(x),work_length=len(work),hop=hop)


def synthesize(state,z):
    z=np.asarray(z);w=state['window']
    if z.shape!=state['z'].shape or not np.isfinite(z).all():raise ValueError('Matching finite spectra required')
    frames=np.fft.irfft(z,n=len(w),axis=1);out=np.zeros(state['work_length']);den=out.copy()
    for start,part in zip(state['starts'],frames):out[start:start+len(w)]+=part*w;den[start:start+len(w)]+=w*w
    region=slice(state['left'],state['left']+state['length'])
    if np.any(den[region]<1e-12):raise ValueError('Uncovered output samples')
    return out[region]/den[region]


def noise_profile(calibration,frame=64):
    a=analyze(calibration,frame);start=a['starts']-a['left'];valid=(start>=0)&(start+frame<=a['length'])
    if not valid.any():raise ValueError('Calibration needs one complete unpadded frame')
    magnitude=abs(a['z'][valid])
    return dict(magnitude=magnitude.mean(axis=0),power=(magnitude**2).mean(axis=0),frames=int(valid.sum()))


def gains(magnitude,profile,mode='magnitude',factor=1.,floor=0.,decay=0.):
    a=np.asarray(magnitude)
    if a.dtype.kind not in 'fiu' or a.ndim!=2 or not 1<=a.shape[0]<=1026 or not 5<=a.shape[1]<=129 or not np.isfinite(a).all() or np.any((a<0)|(a>2048)):raise ValueError('Invalid magnitude array')
    if mode not in ('magnitude','power','wiener'):raise ValueError('Unknown gain mode')
    for v,lo,hi in [(factor,0,4),(floor,0,1),(decay,0,.99)]:
        if type(v) not in (int,float) or not np.isfinite(v) or not lo<=v<=hi:raise ValueError('Invalid gain parameter')
    key='magnitude' if mode=='magnitude' else 'power';p=np.asarray(profile[key])
    if p.dtype.kind not in 'fiu' or p.shape!=(a.shape[1],) or not np.isfinite(p).all() or np.any((p<0)|(p>4194304)):raise ValueError('Invalid noise profile')
    a=a.astype(float);p=p.astype(float)
    base=a if mode=='magnitude' else a*a
    ratio=np.divide(factor*p,base,out=np.zeros_like(base,dtype=float),where=base>1e-20)
    raw=np.maximum(1-ratio,0.);raw[base<=1e-20]=0.
    if mode=='power':raw=np.sqrt(raw)
    raw=np.maximum(raw,floor);out=raw.copy();previous=np.zeros(a.shape[1])
    for t in range(len(out)):out[t]=np.maximum(raw[t],decay*previous);previous=out[t]
    return out


def enhance(values,calibration,mode='magnitude',frame=64,factor=1.,floor=0.,decay=0.):
    a=analyze(values,frame);p=noise_profile(calibration,frame);g=gains(abs(a['z']),p,mode,factor,floor,decay)
    y=synthesize(a,a['z']*g)
    return dict(values=y,gains=g,profile=p,frame_starts=a['starts']-a['left'],hop=a['hop'])


def mse_score(reference,estimate):
    s=signal(reference);y=signal(estimate)
    if s.shape!=y.shape:raise ValueError('Matching signals required')
    energy=float(s@s);error=float(np.sum((s-y)**2));mse=error/len(s)
    return dict(mse=mse,snr_db=None if energy==0 or error==0 else float(10*np.log10(energy/error)),
                status='silent-reference' if energy==0 else ('exact' if error==0 else 'finite'))


def wiener_risk(g,speech_power=1.,noise_power=1.):
    for v in (g,speech_power,noise_power):
        if type(v) not in (int,float) or not np.isfinite(v):raise ValueError('Finite real scalars required')
    if not -4<=g<=4 or not 0<=speech_power<=64 or not 0<=noise_power<=64 or speech_power+noise_power==0:raise ValueError('Invalid powers or gain')
    return (g-1)**2*speech_power+g*g*noise_power


def band_target(speech,noisy,weights):
    s=np.asarray(speech,dtype=complex);y=np.asarray(noisy,dtype=complex);w=np.asarray(weights)
    if s.ndim!=1 or s.shape!=y.shape or not 1<=len(s)<=129 or w.ndim!=2 or w.shape[1]!=len(s) or not 1<=len(w)<=32 or w.dtype.kind not in 'fiu':raise ValueError('Invalid band arrays')
    if not all(np.isfinite(x).all() for x in [s,y,w]) or max(np.max(abs(s)),np.max(abs(y)))>2048 or np.any((w<0)|(w>1)) or not np.allclose(w.sum(axis=0),1,atol=1e-12,rtol=0):raise ValueError('Use finite spectra and a partition of unity')
    es=w@(abs(s)**2);ey=w@(abs(y)**2);defined=ey>1e-20;raw=np.sqrt(np.divide(es,ey,out=np.zeros_like(es),where=defined))
    return dict(raw=raw,clipped=np.minimum(raw,1),defined=defined)


def demo():
    n=np.arange(512);speech=.6*np.sin(2*np.pi*5*n/64);noise=.4*np.sin(2*np.pi*17*n/64+.3);mixture=speech+noise
    calibration=.4*np.sin(2*np.pi*17*np.arange(256)/64+.3)
    methods={}
    for mode in ['magnitude','power','wiener']:
        r=enhance(mixture,calibration,mode,floor=.02)
        methods[mode]=dict(score=mse_score(speech,r['values']),values=r['values'][64:96].tolist(),gain_frame=r['gains'][4].tolist())
    changed=.4*np.sin(2*np.pi*5*n/64+.3);stale=enhance(speech+changed,calibration,'wiener',floor=.02)
    p={'magnitude':np.full(5,2.),'power':np.full(5,4.)};a=np.full((1,5),3.)
    band=band_target([1],[-.5],[[1.]])
    return dict(rate=8000,frame=64,hop=32,calibration_frames=noise_profile(calibration)['frames'],
        before=mse_score(speech,mixture),methods=methods,stale_calibration=mse_score(speech,stale['values']),
        three_gains={mode:float(gains(a,p,mode)[0,0]) for mode in methods},
        risk=[dict(gain=g,risk=wiener_risk(g)) for g in [0.,.25,.5,.75,1.]],
        cancellation=dict(raw_band_gain=float(band['raw'][0]),clipped=float(band['clipped'][0]),
                          clean_real=1.,mixture_real=-.5,clipped_estimate=-.5),
        waveform=dict(speech=speech[64:96].tolist(),mixture=mixture[64:96].tolist()))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
