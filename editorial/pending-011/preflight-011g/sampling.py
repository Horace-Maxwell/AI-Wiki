"""Sampling identities and a finite low-pass filter before decimation by two.

The FIR demonstration uses periodic convolution and bin-aligned synthetic tones.
It is not an analog anti-alias filter or a general-purpose resampler.
"""
import json
import numpy as np


def tone(frequency,rate=8000,count=256,phase=0.):
    if type(rate) is not int or not 1<=rate<=48000 or type(count) is not int or not 2<=count<=4096:raise ValueError('Invalid bounded sample grid')
    if not np.isfinite([frequency,phase]).all() or abs(frequency)>8*rate or abs(phase)>100:raise ValueError('Invalid frequency or phase')
    return np.cos(2*np.pi*frequency*np.arange(count)/rate+phase)


def folded_frequency(frequency,rate):
    if not np.isfinite([frequency,rate]).all() or rate<=0 or abs(frequency)>8*rate:raise ValueError('Invalid alias frequency')
    return float(abs((frequency+rate/2)%rate-rate/2))


def lowpass(cutoff,rate=8000,taps=63):
    if type(taps) is not int or not 3<=taps<=255 or taps%2!=1 or not np.isfinite([cutoff,rate]).all() or not 0<cutoff<rate/2:raise ValueError('Use an odd filter and cutoff below Nyquist')
    n=np.arange(taps)-(taps-1)/2;h=(2*cutoff/rate)*np.sinc(2*cutoff*n/rate)*np.hamming(taps)
    return h/h.sum()


def periodic_filter(x,h):
    if np.iscomplexobj(x) or np.iscomplexobj(h):raise ValueError('Real data and kernel required')
    x=np.asarray(x,dtype=float);h=np.asarray(h,dtype=float)
    if x.ndim!=1 or h.ndim!=1 or not 2<=len(x)<=4096 or not 1<=len(h)<=255 or len(h)%2!=1 or not np.isfinite(x).all() or not np.isfinite(h).all() or np.max(abs(x))>8 or np.max(abs(h))>2:raise ValueError('Use finite one-dimensional data and an odd kernel')
    center=len(h)//2
    return sum(weight*np.roll(x,i-center) for i,weight in enumerate(h))


def amplitude(x,frequency,rate):
    if np.iscomplexobj(x):raise ValueError('Real samples required')
    x=np.asarray(x,dtype=float)
    if x.ndim!=1 or not 2<=len(x)<=4096 or not np.isfinite(x).all() or np.max(abs(x))>8 or not 0<frequency<rate/2:raise ValueError('Use a finite signal and interior frequency')
    cycles=frequency*len(x)/rate
    if not np.isclose(cycles,round(cycles),rtol=0,atol=1e-10):raise ValueError('Projection requires a bin-aligned tone')
    return float(2*abs(np.dot(x,np.exp(-2j*np.pi*frequency*np.arange(len(x))/rate)))/len(x))


def demo():
    rate=8000;count=256;low=tone(500,rate,count);high=.6*tone(3000,rate,count);x=low+high;h=lowpass(1500,rate)
    raw=x[::2];filtered=periodic_filter(x,h)[::2]
    return dict(rate=rate,decimated_rate=4000,original=x.tolist(),raw=raw.tolist(),filtered=filtered.tolist(),filter=h.tolist(),
                alias=dict(high=6500,low=1500,max_sample_difference=float(np.max(abs(tone(6500)-tone(1500))))),
                nyquist=dict(cosine=tone(4000,count=8).tolist(),sine=tone(4000,count=8,phase=-np.pi/2).tolist()),
                amplitudes={label:{str(f):amplitude(y,f,4000) for f in [500,1000]} for label,y in [('raw',raw),('filtered',filtered)]},
                filter_dc_gain=float(h.sum()),filter_delay_samples=31,
                scope='Centered periodic convolution removes the displayed delay; a causal implementation has group delay 31 input samples.')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
