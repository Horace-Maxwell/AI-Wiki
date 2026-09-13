"""Finite one-sided STFT and explicit weighted overlap-add reconstruction.

Raw unnormalized FFT, periodic Hann, even frame/FFT lengths, no detrending.
"""
import json
import numpy as np


def analyze(values,frame=32,hop=8,nfft=None,pad=True):
    x=np.asarray(values)
    if np.iscomplexobj(x):raise ValueError('Real signal required')
    x=np.asarray(x,dtype=float);nfft=frame if nfft is None else nfft
    if x.ndim!=1 or not 1<=len(x)<=1024 or not np.isfinite(x).all():raise ValueError('Use 1–1024 finite samples')
    if type(frame) is not int or not 4<=frame<=128 or frame%2 or type(hop) is not int or not 1<=hop<=frame or type(nfft) is not int or not frame<=nfft<=512 or nfft%2 or type(pad) is not bool:raise ValueError('Invalid frame, hop, FFT or padding')
    if not pad and len(x)<frame:raise ValueError('Unpadded signal needs a complete frame')
    left=frame//2 if pad else 0;work=np.pad(x,(left,frame if pad else 0))
    if pad:work=np.pad(work,(0,(-(len(work)-frame))%hop))
    window=.5-.5*np.cos(2*np.pi*np.arange(frame)/frame);starts=np.arange(0,len(work)-frame+1,hop)
    frames=np.array([work[i:i+frame]*window for i in starts]);spectrum=np.fft.rfft(frames,n=nfft,axis=1)
    return dict(spectrum=spectrum,window=window,starts=starts,left=left,length=len(x),work_length=len(work),nfft=nfft,hop=hop)


def reconstruct(state):
    z=state['spectrum'];w=state['window'];frames=np.fft.irfft(z,n=state['nfft'],axis=1)[:,:len(w)]
    numerator=np.zeros(state['work_length']);denominator=numerator.copy()
    for start,frame in zip(state['starts'],frames):
        numerator[start:start+len(w)]+=frame*w;denominator[start:start+len(w)]+=w*w
    sl=slice(state['left'],state['left']+state['length']);den=denominator[sl];num=numerator[sl];covered=den>1e-12
    values=np.divide(num,den,out=np.zeros_like(num),where=covered)
    return dict(values=values,denominator=den,covered=covered,exactly_invertible=bool(covered.all()))


def frame_energy(spectrum,nfft):
    power=abs(spectrum)**2;weights=np.full(power.shape[-1],2.);weights[0]=weights[-1]=1
    return np.sum(power*weights,axis=-1)/nfft


def demo():
    rate=8000;n=128;t=np.arange(n)/rate;x=.7*np.cos(2*np.pi*np.where(np.arange(n)<64,500,2000)*t)+.1
    state=analyze(x);back=reconstruct(state);raw=analyze(x,pad=False);lost=reconstruct(raw)
    n0=32;segment=np.cos(2*np.pi*750*np.arange(n0)/rate)*(.5-.5*np.cos(2*np.pi*np.arange(n0)/n0));short=np.fft.rfft(segment);dense=np.fft.rfft(segment,n=128)
    return dict(rate=rate,samples=x.tolist(),starts=state['starts'].tolist(),centers=((state['starts']+16-state['left'])/rate).tolist(),
                frequencies=np.fft.rfftfreq(32,1/rate).tolist(),magnitude=abs(state['spectrum']).tolist(),
                max_reconstruction_error=float(np.max(abs(back['values']-x))),denominator=back['denominator'].tolist(),
                unpadded_missing=np.flatnonzero(~lost['covered']).tolist(),unpadded_first_input=float(x[0]),
                frame_energies=frame_energy(state['spectrum'],32).tolist(),
                zero_padding=dict(short_magnitude=abs(short).tolist(),dense_magnitude=abs(dense).tolist(),
                                  old_bins_error=float(np.max(abs(short-dense[::4]))),short_spacing_hz=250.,dense_spacing_hz=62.5,window_samples=32))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
