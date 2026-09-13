"""Original fixed-grid conditional music-token model with relative attention.

One head, fixed embeddings, learned Q/K/V/O and clipped-lag relative vectors.
No feedforward stack, text encoder, codec or real music corpus. Separate delay
layout example demonstrates finite-tail handling, not trained audio generation.
"""
import json
import numpy as np
PITCHES=[60,62,63,64,67,69,70,72,None]

def tokens(value,allow_empty=False):
    x=np.asarray(value)
    if allow_empty and x.size==0 and x.ndim==1:return np.array([],int)
    if x.dtype.kind not in 'iu' or x.ndim!=1 or not 1<=len(x)<=64 or np.any((x<0)|(x>8)):raise ValueError('Use bounded token IDs 0 to 8')
    return x.astype(int)

def initialize(seed=5):
    if type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid seed')
    rng=np.random.default_rng(seed)
    return {k:rng.normal(0,.15,shape) for k,shape in [('q',(4,4)),('k',(4,4)),('v',(4,4)),('o',(4,9)),('relative',(8,4)),('condition',(2,9)),('bias',(9,))]}

def parameters(p):
    shapes={'q':(4,4),'k':(4,4),'v':(4,4),'o':(4,9),'relative':(8,4),'condition':(2,9),'bias':(9,)}
    if not isinstance(p,dict) or p.keys()!=shapes.keys():raise ValueError('Invalid parameter fields')
    result={}
    for k,shape in shapes.items():
        x=np.asarray(p[k])
        if x.dtype.kind not in 'fiu' or x.shape!=shape or not np.isfinite(x).all() or np.any((x < -8)|(x > 8)):raise ValueError('Invalid bounded model array')
        result[k]=x.astype(float)
    return result

def embeddings(ids):
    # Separate fixed rest and BOS vectors; MIDI pitch embeddings are not learned.
    table=np.array([[np.cos((p%12)*np.pi/6),np.sin((p%12)*np.pi/6),(p-66)/12,1] if p is not None else [0,0,0,-1] for p in PITCHES]+[[0,0,1,0]])
    return table[ids]

def objective(sequence,p,condition=0):
    y=tokens(sequence);p=parameters(p)
    if type(condition) is not int or condition not in (0,1):raise ValueError('Use condition 0 or 1')
    n=len(y);x=embeddings(np.r_[9,y[:-1]]);q=x@p['q'];k=x@p['k'];v=x@p['v'];lag=np.clip(np.arange(n)[:,None]-np.arange(n)[None,:],0,7)
    relative=p['relative'][lag];score=(q@k.T+np.einsum('id,ijd->ij',q,relative))/2;mask=np.triu(np.ones((n,n),bool),1);score[mask]=-np.inf
    weights=np.exp(score-score.max(axis=1,keepdims=True));attention=weights/weights.sum(axis=1,keepdims=True);h=x+attention@v
    logits=h@p['o']+p['condition'][condition]+p['bias'];shifted=logits-logits.max(axis=1,keepdims=True);prob=np.exp(shifted);prob/=prob.sum(axis=1,keepdims=True)
    loss=float(np.mean(np.log(np.exp(shifted).sum(axis=1))-shifted[np.arange(n),y]));dz=prob.copy();dz[np.arange(n),y]-=1;dz/=n
    grad={key:np.zeros_like(value) for key,value in p.items()};grad['o']=h.T@dz;grad['bias']=dz.sum(axis=0);grad['condition'][condition]=dz.sum(axis=0)
    dh=dz@p['o'].T;dv=attention.T@dh;da=dh@v.T;ds=attention*(da-(attention*da).sum(axis=1,keepdims=True));ds[mask]=0;ds/=2
    dq=ds@k+np.einsum('ij,ijd->id',ds,relative);dk=ds.T@q
    grad['q']=x.T@dq;grad['k']=x.T@dk;grad['v']=x.T@dv
    np.add.at(grad['relative'],lag.ravel(),(ds[:,:,None]*q[:,None,:]).reshape(-1,4))
    return dict(loss=loss,logits=logits,probabilities=prob,attention=attention,gradient=grad)

def fit(steps=300,rate=.08):
    if type(steps) is not int or not 0<=steps<=500 or type(rate) not in (int,float) or not 0<rate<=.1:raise ValueError('Invalid training settings')
    sequences=[[0,3,4,7,4,3,0,8]*2,[0,2,4,6,4,2,0,8]*2];p=initialize();history=[]
    for _ in range(steps):
        results=[objective(y,p,c) for c,y in enumerate(sequences)];history.append(float(np.mean([r['loss'] for r in results])))
        for key in p:p[key]-=rate*sum(r['gradient'][key] for r in results)/2
    history.append(float(np.mean([objective(y,p,c)['loss'] for c,y in enumerate(sequences)])))
    return dict(parameters=p,history=history,sequences=sequences)

def sample(p,condition=0,prefix=(),length=24,temperature=1.,seed=3):
    history=tokens(prefix,True).tolist();parameters(p)
    if type(length) is not int or not len(history)<=length<=64 or type(temperature) not in (int,float) or not .1<=temperature<=2 or type(seed) is not int or not 0<=seed<2**32 or type(condition) is not int or condition not in (0,1):raise ValueError('Invalid sampling settings')
    rng=np.random.default_rng(seed)
    while len(history)<length:
        logits=objective(history+[0],p,condition)['logits'][-1]/temperature;weights=np.exp(logits-logits.max());history.append(int(rng.choice(9,p=weights/weights.sum())))
    return history

def note_events(sequence,seconds_per_step=.25):
    y=tokens(sequence)
    if type(seconds_per_step) not in (int,float) or not .05<=seconds_per_step<=2:raise ValueError('Invalid grid duration')
    result=[]
    for i,t in enumerate(y):
        if PITCHES[t] is not None:result.append(dict(start=i*seconds_per_step,end=(i+1)*seconds_per_step,pitch=PITCHES[t],velocity=80))
    return result

def delay_pack(codes):
    x=np.asarray(codes)
    if x.dtype.kind not in 'iu' or x.ndim!=2 or not 1<=x.shape[0]<=16 or not 1<=x.shape[1]<=4 or np.any((x<0)|(x>7)):raise ValueError('Use frame x codebook integer IDs 0 to 7')
    t,k=x.shape;layout=np.full((t+k-1,k),-1,int)
    for i in range(t):
        for j in range(k):layout[i+j,j]=x[i,j]
    return layout

def delay_unpack(layout,frames):
    x=np.asarray(layout)
    if x.dtype.kind not in 'iu' or x.ndim!=2 or not 1<=x.shape[1]<=4 or type(frames) is not int or not 1<=frames<=16 or len(x)!=frames+x.shape[1]-1 or np.any((x < -1)|(x>7)):raise ValueError('Invalid delay layout')
    k=x.shape[1];out=np.array([[x[i+j,j] for j in range(k)] for i in range(frames)])
    if (out<0).any() or not np.array_equal(delay_pack(out),x):raise ValueError('Missing or extra code in delay layout')
    return out

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    return x

def demo():
    trained=fit();p=trained['parameters'];samples={str(c):sample(p,c,[0],24,seed=3) for c in [0,1]};y=trained['sequences'][0];r=objective(y,p);changed=y.copy();changed[7]=(changed[7]+1)%9;other=objective(changed,p)
    codes=np.arange(12).reshape(4,3)%8;layout=delay_pack(codes);probs={str(c):objective([0,0],p,c)['probabilities'][-1] for c in [0,1]}
    return clean(dict(training=dict(first=trained['history'][0],last=trained['history'][-1],history=trained['history'][::10],sequences=trained['sequences']),parameters=p,parameter_count=sum(v.size for v in p.values()),attention=r['attention'],samples=samples,events={c:note_events(s) for c,s in samples.items()},condition_probabilities=probs,causal_prefix_error=float(np.max(abs(r['logits'][:8]-other['logits'][:8]))),codes=codes,delay_layout=layout,restored=delay_unpack(layout,4),parallel_counterexample=dict(true_joint=[[.5,0],[0,.5]],independent_joint=[[.25,.25],[.25,.25]],impossible_mass=.5),scope='Two invented fixed-grid token patterns, same-pattern training, no audio model or listening score. Delay table is a separate codec-order example.'))

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
