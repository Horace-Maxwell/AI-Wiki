"""Finite RNN-T lattice loss and gradients with the terminal blank explicit.

Supplied joiner logits, zero-based time, blank0. Labels advance the output axis;
blank advances time. Repeated labels are not merged. No trained speech encoder.
"""
import itertools,json,math
import numpy as np


def inputs(logits,target):
    x=np.asarray(logits)
    if np.iscomplexobj(x):raise ValueError('Real logits required')
    x=np.asarray(x,float)
    if not isinstance(target,(list,tuple)) or len(target)>5:raise ValueError('Bounded target required')
    if x.ndim!=3 or not 1<=x.shape[0]<=6 or x.shape[1]!=len(target)+1 or not 2<=x.shape[2]<=4 or not np.isfinite(x).all() or (abs(x)>50).any():raise ValueError('Use T by U+1 by V logits, T1–6, V2–4, within±50')
    if any(type(t) is not int or not 1<=t<x.shape[2] for t in target):raise ValueError('Targets must be nonblank integer labels')
    z=x-x.max(axis=2,keepdims=True);lp=z-np.log(np.exp(z).sum(axis=2,keepdims=True));return lp,list(target)


def infer(logits,target):
    lp,target=inputs(logits,target);T,cols,V=lp.shape;U=len(target);a=np.full((T+1,U+1),-np.inf);a[0,0]=0
    for t in range(T):
        for u in range(U+1):
            a[t+1,u]=np.logaddexp(a[t+1,u],a[t,u]+lp[t,u,0])
            if u<U:a[t,u+1]=np.logaddexp(a[t,u+1],a[t,u]+lp[t,u,target[u]])
    z=a[T,U];b=np.full_like(a,-np.inf);b[T,U]=0
    for t in range(T-1,-1,-1):
        for u in range(U,-1,-1):
            b[t,u]=lp[t,u,0]+b[t+1,u]
            if u<U:b[t,u]=np.logaddexp(b[t,u],lp[t,u,target[u]]+b[t,u+1])
    blank=np.exp(a[:T]+lp[:,:,0]+b[1:]-z);label=np.zeros((T,U+1))
    for u in range(U):label[:,u]=np.exp(a[:T,u]+lp[:,u,target[u]]+b[:T,u+1]-z)
    visits=blank+label;grad=visits[:,:,None]*np.exp(lp);grad[:,:,0]-=blank
    for u in range(U):grad[:,u,target[u]]-=label[:,u]
    return dict(log_probability=float(z),loss=float(-z),probability=float(np.exp(z)),gradient=grad.tolist(),blank_posterior=blank.tolist(),label_posterior=label.tolist(),state_visits=visits.tolist(),backward_start=float(b[0,0]))


def enumerate_alignments(logits,target):
    lp,target=inputs(logits,target);T,_,_=lp.shape;U=len(target);rows=[]
    # Allocate U ordered labels to T frames; every frame ends with blank.
    for separators in itertools.combinations(range(U+T-1),T-1):
        counts=np.diff([-1,*separators,U+T-1])-1;u=0;weight=0.;path=[]
        for t,count in enumerate(counts):
            for _ in range(count):
                token=target[u];weight+=lp[t,u,token];path.append([t,u,token]);u+=1
            weight+=lp[t,u,0];path.append([t,u,0])
        rows.append(dict(steps=path,log_probability=float(weight),probability=float(np.exp(weight))))
    logs=np.array([r['log_probability'] for r in rows]);v=logs.max()+np.log(np.exp(logs-logs.max()).sum())
    return dict(alignments=rows,count=len(rows),log_probability=float(v),probability=float(np.exp(v)))


def additive_joiner(acoustic,prediction):
    if np.iscomplexobj(acoustic) or np.iscomplexobj(prediction):raise ValueError('Real encoder and predictor vectors required')
    a=np.asarray(acoustic,float);g=np.asarray(prediction,float)
    if a.ndim!=2 or g.ndim!=2 or a.shape[1]!=g.shape[1] or not 1<=len(a)<=6 or not 1<=len(g)<=6 or not 2<=a.shape[1]<=4 or not np.isfinite(a).all() or not np.isfinite(g).all() or (abs(a)>25).any() or (abs(g)>25).any():raise ValueError('Bounded compatible T by V and U+1 by V arrays required')
    return a[:,None,:]+g[None,:,:]


def demo():
    acoustic=np.array([[.3,.1,-.2],[-.1,.2,.4]]);prediction=np.array([[.1,.2,0],[.2,-.1,.3],[.4,.1,-.2]]);target=[1,1];x=additive_joiner(acoustic,prediction);r=infer(x,target);training=[r['loss']]
    for _ in range(5):
        gradient=np.array(infer(additive_joiner(acoustic,prediction),target)['gradient']);acoustic-=.15*gradient.sum(axis=1);prediction-=.15*gradient.sum(axis=0);training.append(infer(additive_joiner(acoustic,prediction),target)['loss'])
    uniform=np.zeros((2,3,3));one=np.zeros((1,4,2));empty=np.zeros((2,1,2))
    return dict(logits=x.tolist(),target=target,inference=r,enumeration=enumerate_alignments(x,target),uniform=dict(inference=infer(uniform,target),enumeration=enumerate_alignments(uniform,target)),longer_than_input=dict(inference=infer(one,[1,1,1]),enumeration=enumerate_alignments(one,[1,1,1])),empty=infer(empty,[]),training_losses=training)


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
