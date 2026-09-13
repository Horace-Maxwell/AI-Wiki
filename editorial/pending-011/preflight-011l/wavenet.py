"""Original scalar-channel gated causal model, trained on synthetic samples.

Manual gradients cover all parameters. Left-shifted inputs enforce strict past.
Three width-two dilations, residual/skip paths, categorical loss and sampling;
no conditioning stacks, real speech or replication of the full WaveNet model.
"""
import json
import numpy as np


def mu_transform(values,mu=255,inverse=False):
    x=np.asarray(values)
    if x.dtype.kind not in 'fiu' or not 1<=x.size<=2048 or not np.isfinite(x).all() or np.any((x < -1)|(x > 1)) or type(mu) not in (int,float) or not 1<=mu<=255 or type(inverse) is not bool:raise ValueError('Invalid companding values')
    x=x.astype(float)
    return np.sign(x)*(np.expm1(abs(x)*np.log1p(mu))/mu if inverse else np.log1p(mu*abs(x))/np.log1p(mu))


def quantize(values,q=16,mu=255):
    if type(q) is not int or not 2<=q<=256:raise ValueError('Invalid alphabet size')
    z=mu_transform(values,mu)
    return np.floor((z+1)*(q-1)/2+.5).astype(int)


def decode(codes,q=16,mu=255):
    a=np.asarray(codes)
    if type(q) is not int or not 2<=q<=256 or a.dtype.kind not in 'iu' or not 1<=a.size<=2048 or np.any((a<0)|(a>=q)):raise ValueError('Invalid sample codes')
    return mu_transform(2*a.astype(float)/(q-1)-1,mu,inverse=True)


def initialize(q=16,seed=4):
    if type(q) is not int or not 2<=q<=256 or type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid model settings')
    rng=np.random.default_rng(seed)
    return dict(f=rng.normal(0,.4,(3,2)),g=rng.normal(0,.2,(3,2)),r=np.full(2,.3),s=np.ones(3),o=rng.normal(0,.2,q),b=np.zeros(q))


def validate(codes,parameters):
    if not isinstance(parameters,dict) or set(parameters)!={'f','g','r','s','o','b'}:raise ValueError('Invalid parameter names')
    p={k:np.asarray(v) for k,v in parameters.items()};q=p['o'].size
    shapes=dict(f=(3,2),g=(3,2),r=(2,),s=(3,),o=(q,),b=(q,))
    if not 2<=q<=256 or any(v.shape!=shapes[k] or v.dtype.kind not in 'fiu' or not np.isfinite(v).all() or np.any((v < -16)|(v > 16)) for k,v in p.items()):raise ValueError('Invalid parameter arrays')
    c=np.asarray(codes)
    if c.dtype.kind not in 'iu' or c.ndim!=1 or not 1<=len(c)<=512 or np.any((c<0)|(c>=q)):raise ValueError('Invalid code sequence')
    return c,{k:v.astype(float) for k,v in p.items()}


def delayed(x,d):
    out=np.zeros_like(x)
    if d<len(x):out[d:]=x[:-d]
    return out


def objective(codes,parameters):
    c,p=validate(codes,parameters);n=len(c);q=len(p['o'])
    # Zero at the beginning is a start value in companded space, not code zero.
    h=np.r_[0.,2*c[:-1].astype(float)/(q-1)-1];skip=np.zeros(n);cache=[]
    for layer,d in enumerate((1,2,4)):
        old=h;past=delayed(old,d);f=np.tanh(p['f'][layer,0]*old+p['f'][layer,1]*past)
        logit=p['g'][layer,0]*old+p['g'][layer,1]*past
        gate=np.exp(-np.logaddexp(0,-logit));z=f*gate
        if layer<2:h=old+p['r'][layer]*z
        skip+=p['s'][layer]*z
        cache.append((old,past,f,gate,z))
    logits=skip[:,None]*p['o']+p['b'];shift=logits-logits.max(axis=1,keepdims=True)
    logp=shift-np.log(np.exp(shift).sum(axis=1,keepdims=True));prob=np.exp(logp)
    loss=-float(logp[np.arange(n),c].mean());dl=prob.copy();dl[np.arange(n),c]-=1;dl/=n
    gradient={k:np.zeros_like(v) for k,v in p.items()};gradient['o']=skip@dl;gradient['b']=dl.sum(axis=0)
    ds=dl@p['o'];dh=np.zeros(n)
    for layer in range(2,-1,-1):
        old,past,f,gate,z=cache[layer];d=(1,2,4)[layer]
        if layer<2:gradient['r'][layer]=dh@z
        gradient['s'][layer]=ds@z
        dz=(dh*p['r'][layer] if layer<2 else 0)+ds*p['s'][layer];df=dz*gate*(1-f*f);dg=dz*f*gate*(1-gate)
        gradient['f'][layer]=[df@old,df@past];gradient['g'][layer]=[dg@old,dg@past]
        direct=dh+df*p['f'][layer,0]+dg*p['g'][layer,0]
        lag=df*p['f'][layer,1]+dg*p['g'][layer,1]
        if d<n:direct[:-d]+=lag[d:]
        dh=direct
    return dict(loss=loss,gradient=gradient,probabilities=prob,logits=logits,skip=skip,receptive_field=8)


def fit(codes,steps=250,rate=.08):
    if type(steps) is not int or not 0<=steps<=500 or type(rate) not in (int,float) or not 0<rate<=.1:raise ValueError('Invalid training settings')
    p=initialize();history=[]
    for _ in range(steps):
        result=objective(codes,p);history.append(result['loss'])
        p={k:v-rate*result['gradient'][k] for k,v in p.items()}
    history.append(objective(codes,p)['loss'])
    return dict(parameters=p,history=history)


def sample(parameters,count=48,seed=9,temperature=1.):
    if type(count) is not int or not 1<=count<=128 or type(seed) is not int or not 0<=seed<2**32 or type(temperature) not in (int,float) or not .1<=temperature<=4:raise ValueError('Invalid sampling settings')
    rng=np.random.default_rng(seed);codes=[]
    for _ in range(count):
        # The last placeholder is the target; strict shifting prevents leakage.
        logits=objective(codes+[0],parameters)['logits'][-1]/temperature
        weights=np.exp(logits-logits.max());weights/=weights.sum()
        codes.append(int(rng.choice(len(weights),p=weights)))
    return np.array(codes)


def demo():
    x=.7*np.sin(2*np.pi*np.arange(96)/8);codes=quantize(x);learned=fit(codes)
    generated=sample(learned['parameters']);probe=objective(codes,learned['parameters'])
    altered=codes.copy();altered[50]=(altered[50]+3)%16;other=objective(altered,learned['parameters'])
    return dict(q=16,mu=255,steps=250,receptive_field=8,training_history=learned['history'][::10],training_first=learned['history'][0],training_last=learned['history'][-1],
        original=x.tolist(),codes=codes.tolist(),decoded=decode(codes).tolist(),sampled_codes=generated.tolist(),sampled_wave=decode(generated).tolist(),
        causal=dict(changed_input=50,maximum_change_at_or_before=float(np.max(abs(probe['logits'][:51]-other['logits'][:51]))),changed_output_positions=np.flatnonzero(np.max(abs(probe['logits']-other['logits']),axis=1)>1e-12).tolist()),
        parameters={k:v.tolist() for k,v in learned['parameters'].items()})


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
