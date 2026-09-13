"""Log-space CTC over supplied finite logits, with exact small-path enumeration.

Blank index zero; collapse adjacent repetitions before removing blank. This is a
loss/gradient demonstration, not a trained acoustic encoder or beam recognizer.
"""
import itertools,json
import numpy as np


def logsum(values):
    a=np.asarray(values,float);maximum=float(np.max(a))
    return maximum+float(np.log(np.exp(a-maximum).sum())) if np.isfinite(maximum) else -np.inf


def inputs(logits,target):
    x=np.asarray(logits)
    if np.iscomplexobj(x):raise ValueError('Real logits required')
    x=np.asarray(x,float)
    if x.ndim!=2 or not 0<=x.shape[0]<=8 or not 2<=x.shape[1]<=4 or not np.isfinite(x).all() or (abs(x)>50).any():raise ValueError('Use 0–8 frames, 2–4 classes and logits within ±50')
    if not isinstance(target,(list,tuple)) or len(target)>6 or any(type(t) is not int or not 1<=t<x.shape[1] for t in target):raise ValueError('Targets are nonblank integer labels, length at most six')
    z=x-x.max(axis=1,keepdims=True);lp=z-np.log(np.exp(z).sum(axis=1,keepdims=True))
    return lp,list(target)


def collapse(path):
    result=[];previous=None
    for token in path:
        if token!=previous and token!=0:result.append(token)
        previous=token
    return tuple(result)


def infer(logits,target):
    lp,target=inputs(logits,target);T,V=lp.shape;labels=[0]
    for token in target:labels.extend([token,0])
    S=len(labels);a=np.full((T,S),-np.inf);b=a.copy();minimum=len(target)+sum(x==y for x,y in zip(target,target[1:]))
    if not T:return dict(possible=not target,minimum_frames=minimum,log_probability=0. if not target else None,loss=0. if not target else None,gradient=np.zeros_like(lp).tolist() if not target else None,posterior=np.zeros_like(lp).tolist() if not target else None,states=labels)
    a[0,0]=lp[0,0]
    if S>1:a[0,1]=lp[0,labels[1]]
    def predecessors(s):return [s]+([s-1] if s else [])+([s-2] if s>1 and labels[s]!=0 and labels[s]!=labels[s-2] else [])
    for t in range(1,T):
        for s in range(S):a[t,s]=lp[t,labels[s]]+logsum([a[t-1,k] for k in predecessors(s)])
    ends=[S-1]+([S-2] if S>1 else []);z=logsum(a[-1,ends])
    if not np.isfinite(z):return dict(possible=False,minimum_frames=minimum,log_probability=None,loss=None,gradient=None,posterior=None,states=labels)
    b[-1,ends]=0
    for t in range(T-2,-1,-1):
        for s in range(S):
            next_states=[k for k in range(s,min(S,s+3)) if s in predecessors(k)]
            b[t,s]=logsum([lp[t+1,labels[k]]+b[t+1,k] for k in next_states])
    occupancy=np.exp(a+b-z);posterior=np.zeros((T,V))
    for s,label in enumerate(labels):posterior[:,label]+=occupancy[:,s]
    gradient=np.exp(lp)-posterior
    return dict(possible=True,minimum_frames=minimum,log_probability=float(z),loss=float(-z),gradient=gradient.tolist(),posterior=posterior.tolist(),states=labels,state_posterior=occupancy.tolist())


def enumerate_outputs(logits):
    lp,_=inputs(logits,[]);T,V=lp.shape;mass={};best=None
    for path in itertools.product(range(V),repeat=T):
        value=float(np.exp(sum(lp[t,k] for t,k in enumerate(path))));key=collapse(path);mass[key]=mass.get(key,0.)+value
        if best is None or value>best[0]:best=(value,path)
    rows=[dict(labels=list(k),probability=v) for k,v in sorted(mass.items(),key=lambda p:(-p[1],p[0]))]
    return dict(distribution=rows,total=sum(mass.values()),best_path=list(best[1]),best_path_probability=best[0],best_path_labels=list(collapse(best[1])),mode=rows[0])


def demo():
    logits=np.log([[.4,.35,.25],[.4,.35,.25]]);result=infer(logits,[1]);training=[];x=logits.copy()
    for _ in range(6):
        r=infer(x,[1]);training.append(r['loss']);x-=.3*np.array(r['gradient'])
    training.append(infer(x,[1])['loss'])
    return dict(probabilities=np.exp(logits).tolist(),target=[1],inference=result,enumeration=enumerate_outputs(logits),
                repeated=dict(without_blank=list(collapse([1,1])),with_blank=list(collapse([1,0,1])),too_short=infer(np.zeros((2,2)),[1,1]),minimal=infer(np.zeros((3,2)),[1,1])),
                empty=infer(np.zeros((2,2)),[]),zero_frames=infer(np.zeros((0,2)),[]),training_losses=training)


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
