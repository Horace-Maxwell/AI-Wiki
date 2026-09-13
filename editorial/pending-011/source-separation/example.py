"""Original small two-to-four-source waveform/PIT teaching components.

A whole-clip Fourier mask regressor is fitted to one synthetic mixture, not
Conv-TasNet, a speech model, or a claim of generalization to new speakers.
"""
import itertools
import json
import numpy as np


def real(values,rank):
    x=np.asarray(values)
    if x.dtype.kind not in 'fiu' or x.ndim!=rank or not 4<=x.shape[-1]<=1024:raise ValueError('Use real arrays with 4..1024 samples')
    x=x.astype(float)
    if not np.isfinite(x).all() or np.max(abs(x))>8:raise ValueError('Use finite values bounded by 8')
    if rank==2 and not 2<=len(x)<=4:raise ValueError('Use two to four sources')
    return x


def oracle_masks(source_spectra):
    s=np.asarray(source_spectra)
    if s.dtype.kind not in 'fiuc' or s.ndim!=2 or not 2<=len(s)<=4 or not 1<=s.shape[1]<=513 or not np.isfinite(s).all() or np.max(abs(s))>256:raise ValueError('Invalid finite source spectra')
    s=s.astype(complex);y=s.sum(axis=0);a=abs(s);power=a*a;total=a.sum(axis=0);total_power=power.sum(axis=0);defined=abs(y)>1e-10
    amplitude=np.divide(a,total,out=np.full(a.shape,1/len(s)),where=total>1e-10)
    wiener=np.divide(power,total_power,out=np.full(a.shape,1/len(s)),where=total_power>1e-20)
    phase=np.divide((s*y.conj()).real,abs(y)**2,out=np.zeros(a.shape),where=defined)
    return dict(mixture=y,amplitude=amplitude,wiener=wiener,phase=phase,phase_defined=defined)


def best_assignment(cost):
    c=np.asarray(cost)
    if c.dtype.kind not in 'fiu' or c.ndim!=2 or c.shape[0]!=c.shape[1] or not 2<=len(c)<=4 or not np.isfinite(c).all() or np.max(abs(c))>1e6:raise ValueError('Use a bounded square cost matrix')
    c=c.astype(float);perms=list(itertools.permutations(range(len(c))))
    values=[float(np.mean(c[np.arange(len(c)),p])) for p in perms];i=int(np.argmin(values))
    return dict(loss=values[i],assignment=list(perms[i]),assignment_losses=values)


def pit_mse(estimated,reference):
    e=real(estimated,2);s=real(reference,2)
    if e.shape!=s.shape:raise ValueError('Matching source arrays required')
    cost=((e[:,None,:]-s[None,:,:])**2).mean(axis=-1)
    result=best_assignment(cost);result['cost']=cost;return result


def sisdr(reference,estimate,center=True):
    s=real(reference,1);e=real(estimate,1)
    if s.shape!=e.shape or type(center) is not bool:raise ValueError('Matching waves and boolean centering required')
    if center:s=s-s.mean();e=e-e.mean()
    ss=float(s@s);ee=float(e@e)
    if ss<=1e-20:return dict(status='silent-reference',db=None)
    if ee<=1e-20:return dict(status='silent-estimate',db=None)
    alpha=float(e@s/ss);target=alpha*s;residual=e-target;num=float(target@target);den=float(residual@residual)
    status='orthogonal' if num<=1e-24*ee else ('exact-up-to-scale' if den<=1e-24*ee else 'finite')
    return dict(status=status,db=float(10*np.log10(num/den)) if status=='finite' else None,
                alpha=alpha,target_energy=num,residual_energy=den,orthogonality=float(s@residual))


def mask_model(mixture,weights):
    x=real(mixture,1);w=np.asarray(weights)
    if w.dtype.kind not in 'fiu' or w.ndim!=2 or not 2<=len(w)<=4 or w.shape[1]!=4 or not np.isfinite(w).all() or np.max(abs(w))>64:raise ValueError('Use 2..4 by 4 bounded real weights')
    z=np.fft.rfft(x,norm='ortho');f=np.linspace(-1,1,len(z))
    features=np.array([np.ones(len(z)),f,f*f-1/3,np.log1p(abs(z))/np.log(257)])
    logits=w.astype(float)@features;exp=np.exp(logits-logits.max(axis=0));mask=exp/exp.sum(axis=0)
    spectra=mask*z;waves=np.fft.irfft(spectra,n=len(x),axis=1,norm='ortho')
    return dict(spectrum=z,features=features,masks=mask,spectra=spectra,waves=waves)


def objective(mixture,reference,weights):
    x=real(mixture,1);s=real(reference,2);a=mask_model(x,weights)
    if s.shape!=a['waves'].shape:raise ValueError('Matching target shape required')
    target=np.fft.rfft(s,axis=1,norm='ortho');n=len(x);k=len(s);scale=np.full(target.shape[1],2.);scale[0]=1
    if n%2==0:scale[-1]=1
    delta=a['spectra'][:,None,:]-target[None,:,:]
    cost=np.sum(scale*abs(delta)**2,axis=-1)/n;best=best_assignment(cost)
    chosen=target[best['assignment']];dmask=2*scale*((a['spectra']-chosen)*a['spectrum'].conj()).real/(k*n)
    dz=a['masks']*(dmask-np.sum(a['masks']*dmask,axis=0));gradient=dz@a['features'].T
    return dict(loss=best['loss'],assignment=best['assignment'],gradient=gradient,model=a)


def fit(mixture,reference,steps=200,rate=2.):
    x=real(mixture,1);s=real(reference,2)
    if len(x)!=s.shape[1] or type(steps) is not int or not 0<=steps<=1000 or type(rate) not in (int,float) or not 0<rate<=4:raise ValueError('Invalid training dimensions or settings')
    w=np.zeros((len(s),4));history=[]
    for _ in range(steps):
        r=objective(x,s,w);history.append(r['loss']);w-=rate*r['gradient']
    r=objective(x,s,w);history.append(r['loss'])
    return dict(weights=w,history=history,assignment=r['assignment'],waves=r['model']['waves'],masks=r['model']['masks'])


def demo():
    t=np.arange(128);s=np.array([.6*np.sin(2*np.pi*8*t/128),.4*np.sin(2*np.pi*40*t/128+.3)]);x=s.sum(axis=0)
    learned=fit(x,s);baseline=np.array([.5*x,.5*x]);permutation=pit_mse(learned['waves'][::-1],s)
    phase=oracle_masks([[1],[-1.5]])
    a=np.array([1.,-1,1,-1]);b=np.array([1.,1,-1,-1]);ref=np.array([np.r_[a,a],np.r_[b,b]]);switched=np.array([np.r_[a,b],np.r_[b,a]])
    batch=pit_mse(switched,ref);blocks=[pit_mse(switched[:,i:i+4],ref[:,i:i+4])['loss'] for i in [0,4]]
    return dict(training=dict(first=learned['history'][0],last=learned['history'][-1],history=learned['history'][::20],weights=learned['weights'].tolist()),
        baseline_mse=pit_mse(baseline,s)['loss'],swapped_output_mse=permutation['loss'],assignment=permutation['assignment'],
        mixture_residual=float(np.max(abs(learned['waves'].sum(axis=0)-x))),
        scores=[sisdr(s[j],learned['waves'][i]) for i,j in enumerate(learned['assignment'])],
        phase_counterexample=dict(mixture=-.5,amplitude=phase['amplitude'][:,0].tolist(),power=phase['wiener'][:,0].tolist(),phase=phase['phase'][:,0].tolist()),
        temporal_swap=dict(whole_clip_mse=batch['loss'],independent_block_mse=blocks),
        scale=dict(mixture=sisdr(a,a+b),half_mixture=sisdr(a,.5*(a+b)),exact_gain=sisdr(a,2*a)),
        waveform=dict(mixture=x[:32].tolist(),sources=s[:,:32].tolist(),estimates=learned['waves'][:,:32].tolist()),
        masks_at_tones=learned['masks'][:,[8,40]].tolist())


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
