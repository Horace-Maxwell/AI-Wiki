"""Explicit HTK/librosa-Slaney maps and triangular pooling of one-sided energy.

Float64 teaching implementation: no librosa import or recognition benchmark.
"""
import json
import numpy as np


def convert(values,scale='slaney',inverse=False):
    if np.iscomplexobj(values):raise ValueError('Real nonnegative values required')
    x=np.asarray(values,dtype=float)
    if scale not in ('htk','slaney') or type(inverse) is not bool or not np.isfinite(x).all() or (x<0).any():raise ValueError('Use nonnegative finite frequencies and a named scale')
    limit=2595*np.log10(1+48000/700) if scale=='htk' else 15+np.log(48)/(np.log(6.4)/27)
    if (x>(limit if inverse else 48000)).any():raise ValueError('Frequency conversion outside teaching bounds')
    if scale=='htk':return 700*np.expm1(x*np.log(10)/2595) if inverse else 2595*np.log10(1+x/700)
    transition=15.;step=np.log(6.4)/27
    # Maximum prevents evaluating log(0) in the unselected branch of np.where.
    return np.where(x<transition,(200/3)*x,1000*np.exp(step*(x-transition))) if inverse else np.where(x<1000,x/(200/3),transition+np.log(np.maximum(x,1000)/1000)/step)


def bank(rate=8000,nfft=128,bands=6,scale='slaney',normalization='area',fmin=0.,fmax=None):
    fmax=rate/2 if fmax is None else fmax
    if type(rate) is not int or not 2<=rate<=48000 or type(nfft) is not int or not 4<=nfft<=1024 or nfft%2 or type(bands) is not int or not 1<=bands<=16 or normalization not in ('peak','area') or not np.isfinite([fmin,fmax]).all() or not 0<=fmin<fmax<=rate/2:raise ValueError('Invalid filter-bank configuration')
    edges=convert(np.linspace(float(convert(fmin,scale)),float(convert(fmax,scale)),bands+2),scale,inverse=True);bins=np.fft.rfftfreq(nfft,1/rate)
    if not (np.diff(edges)>0).all():raise ValueError('Distinct frequency edges required')
    matrix=[]
    for left,center,right in zip(edges,edges[1:],edges[2:]):
        row=np.maximum(0,np.minimum((bins-left)/(center-left),(right-bins)/(right-center)))
        if normalization=='area':row=row*(2/(right-left))
        matrix.append(row)
    b=np.array(matrix)
    if not (b.sum(axis=1)>0).all():raise ValueError('An empty discrete filter needs more FFT bins or fewer/wider bands')
    return dict(matrix=b,edges=edges,bins=bins,normalization=normalization,scale=scale)


def one_sided_energy(values):
    x=np.asarray(values)
    if np.iscomplexobj(x):raise ValueError('Real samples required')
    x=np.asarray(x,dtype=float)
    if x.ndim!=1 or not 4<=len(x)<=1024 or len(x)%2 or not np.isfinite(x).all() or np.max(abs(x))>8:raise ValueError('Use bounded real even-length samples')
    power=abs(np.fft.rfft(x))**2/len(x);power[1:-1]*=2
    return power


def log_power(values,reference=1.,floor=1e-12):
    if np.iscomplexobj(values):raise ValueError('Real nonnegative values required')
    x=np.asarray(values,dtype=float)
    if not np.isfinite(x).all() or (x<0).any() or not np.isfinite([reference,floor]).all() or not 1e-12<=reference<=1e12 or not 1e-12<=floor<=1:raise ValueError('Finite nonnegative powers, positive reference and bounded floor required')
    return 10*np.log10(np.maximum(x,floor)/reference)


def demo():
    rate=8000;nfft=128;t=np.arange(nfft)/rate;x=.5*np.cos(2*np.pi*500*t)+.25*np.cos(2*np.pi*2000*t);power=one_sided_energy(x)
    slaney=bank();htk=bank(scale='htk');peak=bank(normalization='peak');b=slaney['matrix'];energy=b@power
    # Three supported equally spaced bins on the same linear filter pieces.
    # A fixed second-difference null direction avoids arbitrary SVD basis choices.
    active=np.flatnonzero(b.sum(axis=0)>0)
    j=next(j for j in range(1,len(power)-2) if (b[:,j:j+3].sum(axis=0)>0).all() and np.max(abs(b[:,j]-2*b[:,j+1]+b[:,j+2]))<1e-12)
    v=np.zeros(len(power));v[j:j+3]=[.5,-1,.5];p1=np.ones(len(power));p2=p1+.25*v
    return dict(rate=rate,nfft=nfft,samples=x.tolist(),power=power.tolist(),time_energy=float(np.sum(x*x)),spectral_energy=float(power.sum()),
                hz=[0,500,1000,2000,4000],mel_slaney=convert([0,500,1000,2000,4000]).tolist(),mel_htk=convert([0,500,1000,2000,4000],'htk').tolist(),
                edges_slaney=slaney['edges'].tolist(),edges_htk=htk['edges'].tolist(),filters=b.tolist(),bins=slaney['bins'].tolist(),
                area_features=energy.tolist(),peak_features=(peak['matrix']@power).tolist(),log_features=log_power(energy).tolist(),
                collision=dict(first=p1.tolist(),second=p2.tolist(),feature_difference=float(np.max(abs(b@p1-b@p2))),spectrum_difference=float(np.max(abs(p1-p2))),active_bins=active.tolist()),
                silence_db=log_power(np.zeros(6)).tolist(),scope='Area-normalized triangular features are not an energy-conserving partition, and phase is absent.')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
