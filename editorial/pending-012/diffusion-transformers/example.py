"""Original tiny patch transformer; frozen features and trained noise readout only."""
import json
import numpy as np

D=4

def patchify(images,size=2):
    x=np.asarray(images,float)
    if x.ndim!=4 or x.shape[1]!=x.shape[2] or type(size) is not int or size<1 or x.shape[1]%size or not np.all(np.isfinite(x)):raise ValueError('Finite B,H,H,C images and dividing patch size required.')
    b,h,_,c=x.shape;n=h//size
    return x.reshape(b,n,size,n,size,c).transpose(0,1,3,2,4,5).reshape(b,n*n,size*size*c)

def unpatchify(tokens,size=2,channels=1):
    x=np.asarray(tokens,float)
    if x.ndim!=3:raise ValueError('B,N,features required.')
    b,n,f=x.shape;side=int(np.sqrt(n))
    if side*side!=n or f!=size*size*channels:raise ValueError('Square token grid with matching features required.')
    return x.reshape(b,side,side,size,size,channels).transpose(0,1,3,2,4,5).reshape(b,side*size,side*size,channels)

def norm(x):
    centered=x-x.mean(axis=-1,keepdims=True)
    return centered/np.sqrt(np.mean(centered**2,axis=-1,keepdims=True)+1e-6)

def softmax(x):
    p=np.exp(x-x.max(axis=-1,keepdims=True));return p/p.sum(axis=-1,keepdims=True)

def weights(seed=9):
    rng=np.random.default_rng(seed)
    return dict(q=rng.normal(0,.3,(4,4)),k=rng.normal(0,.3,(4,4)),v=rng.normal(0,.3,(4,4)),out=rng.normal(0,.3,(4,4)),ff1=rng.normal(0,.3,(4,8)),ff2=rng.normal(0,.3,(8,4)),mod=rng.normal(0,.15,(4,24)))

def block(tokens,condition,p,zero_gates=False):
    if tokens.shape[-1]!=4 or condition.shape!=(tokens.shape[0],4):raise ValueError('Four-dimensional matching conditions required.')
    mod=(condition/(1+np.exp(-condition)))@p['mod'];shift,scale,gate,shift2,scale2,gate2=np.split(mod,6,axis=-1)
    if zero_gates:gate=np.zeros_like(gate);gate2=np.zeros_like(gate2)
    h=norm(tokens)*(1+scale[:,None,:])+shift[:,None,:]
    q,k,v=h@p['q'],h@p['k'],h@p['v'];attention=softmax(q@k.transpose(0,2,1)/np.sqrt(D))
    y=tokens+gate[:,None,:]*((attention@v)@p['out'])
    h=norm(y)*(1+scale2[:,None,:])+shift2[:,None,:]
    z=h@p['ff1'];gelu=.5*z*(1+np.tanh(np.sqrt(2/np.pi)*(z+.044715*z**3)))
    return y+gate2[:,None,:]*(gelu@p['ff2']),attention

def features(images,time,labels,p):
    tokens=patchify(images);b,n,_=tokens.shape
    if n!=4:raise ValueError('Teaching model expects a4 by4 latent grid.')
    positions=np.array([[0,0],[0,1],[1,0],[1,1]])
    pos=np.column_stack([np.sin(positions[:,0]),np.cos(positions[:,0]),np.sin(positions[:,1]),np.cos(positions[:,1])])
    c=np.column_stack([np.full(b,np.sin(time)),np.full(b,np.cos(time)),labels,np.ones(b)])
    return norm(block(tokens+pos,c,p)[0])

def readout_objective(theta,h,target):
    theta=np.asarray(theta,float)
    if theta.shape!=(4,4) or not np.all(np.isfinite(theta)):raise ValueError('Finite4 by4 readout required.')
    x=h.reshape(-1,4);y=target.reshape(-1,4);error=x@theta-y
    return float(.5*np.mean(error**2)),x.T@error/error.size

def experiment():
    rng=np.random.default_rng(17);clean=rng.normal(size=(32,4,4,1));noise=rng.normal(size=clean.shape);noisy=np.sqrt(.4)*clean+np.sqrt(.6)*noise
    h=features(noisy,.7,np.arange(32)%2,weights());target=patchify(noise);theta=np.zeros((4,4));losses=[readout_objective(theta,h,target)[0]]
    for i in range(600):
        theta-=.3*readout_objective(theta,h,target)[1]
        if (i+1)%100==0:losses.append(readout_objective(theta,h,target)[0])
    return theta,h,target,losses

def decode_heads(h,theta):
    noise=h@theta
    # Pack each pixel with its two channels before restoring the spatial grid.
    packed=np.stack([noise,np.zeros_like(noise)],axis=-1).reshape(*noise.shape[:2],8)
    return unpatchify(packed,channels=2)


def demo():
    theta,h,target,losses=experiment();tokens=patchify(np.arange(16.).reshape(1,4,4,1));c=np.array([[.2,.5,1,1]])
    zero,_=block(tokens,c,weights(),True);one,a=block(tokens,c,weights());two,_=block(tokens,c+np.array([[0,0,1,0]]),weights())
    configs={str(p):dict(tokens=(32//p)**2,attention_pairs=(32//p)**4) for p in [8,4,2]}
    return dict(readout_half_mse=losses,identity_gate_error=float(np.max(abs(zero-tokens))),conditioning_effect=float(np.max(abs(one-two))),attention_rows=a.sum(axis=-1).tolist(),output_shape=list(decode_heads(h,theta).shape),patch_cost=configs,scope='Single-head frozen synthetic block; only16 noise-readout weights trained. Variance-head outputs zero placeholders, not learned variances or an image-generation claim.')

if __name__=='__main__':print(json.dumps(demo(),indent=2))
