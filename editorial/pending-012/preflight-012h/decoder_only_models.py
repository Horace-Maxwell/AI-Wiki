"""Original 19-parameter causal attention decoder; no MLP, norm or language data."""
import itertools
import json
import numpy as np


def unpack(theta):
    t=np.asarray(theta,dtype=float)
    if t.shape!=(19,) or not np.isfinite(t).all():raise ValueError('19 finite parameters required')
    return [t[i:i+4].reshape(2,2) for i in range(0,16,4)]+[t[16:18],t[18]]


def inputs(x):
    a=np.asarray(x,dtype=float)
    if a.ndim!=3 or a.shape[2]!=2 or not 1<=a.shape[0]<=128 or not 1<=a.shape[1]<=16 or not np.isfinite(a).all():
        raise ValueError('finite batch1..128, length1..16, width2 required')
    return a


def probabilities(z):return np.exp(-np.logaddexp(0.,-z))


def forward(theta,x):
    x=inputs(x);wq,wk,wv,wo,w,b=unpack(theta);q=x@wq;k=x@wk;v=x@wv
    n=x.shape[1];scores=q@k.transpose(0,2,1)/np.sqrt(2);mask=np.arange(n)[None,:]<=np.arange(n)[:,None]
    scores=np.where(mask,scores,-np.inf);a=np.exp(scores-scores.max(axis=-1,keepdims=True));a/=a.sum(axis=-1,keepdims=True)
    z=a@v;h=x+z@wo;logits=h@w+b
    return logits,(x,q,k,v,a,z,h)


def objective(theta,x,target):
    logits,cache=forward(theta,x);y=np.asarray(target,dtype=float)
    if y.shape!=logits.shape or not np.isfinite(y).all() or np.any((y<0)|(y>1)):raise ValueError('matching soft targets in [0,1] required')
    x,q,k,v,a,z,h=cache;wq,wk,wv,wo,w,b=unpack(theta);d=(probabilities(logits)-y)/y.size
    dh=d[...,None]*w;gw=np.einsum('bnd,bn->d',h,d);gb=d.sum();gwo=np.einsum('bni,bnj->ij',z,dh)
    dz=dh@wo.T;da=dz@v.transpose(0,2,1);dv=a.transpose(0,2,1)@dz
    ds=a*(da-(da*a).sum(axis=-1,keepdims=True));dq=ds@k/np.sqrt(2);dk=ds.transpose(0,2,1)@q/np.sqrt(2)
    gradients=[np.einsum('bni,bnj->ij',x,g).ravel() for g in (dq,dk,dv)]+[gwo.ravel(),gw,np.array([gb])]
    loss=float(np.mean(np.logaddexp(0.,logits)-y*logits))
    return loss,np.concatenate(gradients)


def cached(theta,x,past=None):
    x=inputs(x);wq,wk,wv,wo,w,b=unpack(theta);q=x@wq;k=x@wk;v=x@wv;offset=0
    if past is not None:
        pk,pv=[np.asarray(a,dtype=float) for a in past]
        if pk.ndim!=3 or pk.shape!=pv.shape or pk.shape[0]!=len(x) or pk.shape[2]!=2 or not 1<=pk.shape[1] or pk.shape[1]+x.shape[1]>16 or not np.isfinite(pk).all() or not np.isfinite(pv).all():
            raise ValueError('matching finite cache, combined length<=16 required')
        offset=pk.shape[1];k=np.concatenate([pk,k],axis=1);v=np.concatenate([pv,v],axis=1)
    mask=np.arange(k.shape[1])[None,:]<=offset+np.arange(x.shape[1])[:,None]
    scores=np.where(mask,q@k.transpose(0,2,1)/np.sqrt(2),-np.inf);a=np.exp(scores-scores.max(axis=-1,keepdims=True));a/=a.sum(axis=-1,keepdims=True)
    return (x+(a@v)@wo)@w+b,(k,v)


def dataset():
    bits=np.array(list(itertools.product([0,1],repeat=4)));x=np.zeros((16,4,2));x[:,1:,0]=2*bits[:,:-1]-1;x[:,:,1]=np.arange(4)/4
    y=np.full((16,4),.5);y[:,1:]=.5+.3*x[:,1:,0]
    return x,y,bits


def train(steps=600):
    if not isinstance(steps,int) or not 1<=steps<=2000:raise ValueError('bounded positive steps required')
    x,y,_=dataset();theta=np.random.default_rng(19).normal(0,.1,19);curve=[]
    for i in range(steps+1):
        loss,g=objective(theta,x,y)
        if i%100==0 or i==steps:curve.append([i,loss])
        if i<steps:theta-=.5*g
    return theta,curve


def demo():
    x,y,bits=dataset();theta,curve=train();z,_=forward(theta,x);p=probabilities(z);mass=np.prod(np.where(bits==1,p,1-p),axis=1)
    parts=[];past=None
    for start,end in [(0,1),(1,3),(3,4)]:
        zi,past=cached(theta,x[:,start:end],past);parts.append(zi)
    changed=x.copy();changed[:,2:,0]*=-1;zc,_=forward(theta,changed)
    floor=.25*np.log(2)+.75*(-.8*np.log(.8)-.2*np.log(.2))
    return dict(curve=curve,parameters=19,conditional_loss=objective(theta,x,y)[0],optimal_conditional_loss=float(floor),
                joint_mass=float(mass.sum()),joint_probabilities=mass.tolist(),cached_error=float(np.max(np.abs(np.concatenate(parts,axis=1)-z))),
                prefix_change=float(np.max(np.abs(z[:,:2]-zc[:,:2]))),
                maximum_conditional_probability_error=float(np.max(np.abs(p-y))),cache_scalars=int(sum(a.size for a in past)),
                scope='All16 binary length-four sequences; conditional targets .5 then .8 repeat probability. All19 attention/readout weights trained. No full Transformer or language benchmark.')


if __name__=='__main__':print(json.dumps(demo(),indent=2))
