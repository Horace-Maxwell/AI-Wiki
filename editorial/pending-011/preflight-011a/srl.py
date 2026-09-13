"""Original span-selection SRL teaching model; gold predicate/candidates supplied."""
import json, math
import numpy as np


def validate(n, predicate, spans, scores, core):
    if type(n) is not int or not 0 <= n <= 80: raise ValueError('token count must be 0..80')
    if predicate is not None and (type(predicate) is not int or not 0 <= predicate < n):
        raise ValueError('predicate index outside sentence')
    if len(spans) > 2000 or len(core) > 8 or len(set(core)) != len(core):
        raise ValueError('candidate/unique-role limit or duplicate core role')
    if any(not isinstance(r,str) or not r for r in core): raise ValueError('invalid core role')
    normalized=[]
    for item in spans:
        if len(item) != 3: raise ValueError('span needs start,end,role')
        start,end,role=item
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= n:
            raise ValueError('invalid half-open span')
        if not isinstance(role,str) or not role: raise ValueError('invalid role')
        if predicate is not None and start <= predicate < end: raise ValueError('argument includes predicate')
        normalized.append((start,end,role))
    if len(set(normalized)) != len(normalized): raise ValueError('duplicate labelled candidate')
    scores=np.asarray(scores,dtype=float)
    if scores.shape != (len(spans),) or not np.isfinite(scores).all() or np.any(np.abs(scores)>1e100):
        raise ValueError('finite bounded score vector required')
    return normalized,scores


def infer(n, predicate, spans, scores, core=('ARG0','ARG1','ARG2')):
    spans,scores=validate(n,predicate,spans,scores,core)
    bits={role:1<<i for i,role in enumerate(core)};states=1<<len(core)
    starts=[[] for _ in range(n)]
    for index,(start,end,role) in enumerate(spans): starts[start].append((index,end,bits.get(role,0)))
    def edges(position,mask):
        yield position+1,mask,0.,-1
        for index,end,bit in starts[position]:
            if not mask & bit: yield end,mask|bit,float(scores[index]),index
    alpha=np.full((n+1,states),-np.inf);best=alpha.copy();alpha[0,0]=best[0,0]=0.
    previous={}
    for position in range(n):
        for mask in range(states):
            if not np.isfinite(alpha[position,mask]): continue
            for end,next_mask,score,index in edges(position,mask):
                alpha[end,next_mask]=np.logaddexp(alpha[end,next_mask],alpha[position,mask]+score)
                value=best[position,mask]+score
                if value > best[end,next_mask]:
                    best[end,next_mask]=value;previous[end,next_mask]=(position,mask,index)
    logz=float(np.logaddexp.reduce(alpha[n]));final=int(np.argmax(best[n]));best_score=float(best[n,final])
    selected=[];position=n;mask=final
    while position:
        position,mask,index=previous[position,mask]
        if index>=0:selected.append(index)
    selected.reverse()
    beta=np.full_like(alpha,-np.inf);beta[n,:]=0.
    for position in range(n-1,-1,-1):
        for mask in range(states):
            for end,next_mask,score,index in edges(position,mask):
                beta[position,mask]=np.logaddexp(beta[position,mask],score+beta[end,next_mask])
    marginals=np.zeros(len(spans))
    for position in range(n):
        for mask in range(states):
            if not np.isfinite(alpha[position,mask]):continue
            for end,next_mask,score,index in edges(position,mask):
                if index>=0:marginals[index]+=math.exp(float(alpha[position,mask]+score+beta[end,next_mask]-logz))
    return {'log_partition':logz,'best_score':best_score,'selected':selected,'marginals':marginals.tolist()}


def loss_gradient(n,predicate,spans,features,weights,gold,core=('ARG0','ARG1','ARG2')):
    x=np.asarray(features,dtype=float);w=np.asarray(weights,dtype=float)
    if w.ndim!=1 or not 1<=len(w)<=64 or x.shape!=(len(spans),len(w)):
        raise ValueError('feature/weight shapes')
    if not np.isfinite(x).all() or not np.isfinite(w).all():raise ValueError('finite parameters required')
    result=infer(n,predicate,spans,x@w,core)
    if any(type(i) is not int or not 0<=i<len(spans) for i in gold) or len(set(gold))!=len(gold):
        raise ValueError('invalid gold indices')
    chosen=sorted((spans[i] for i in gold),key=lambda s:s[0]);used=[]
    for k,(start,end,role) in enumerate(chosen):
        if k and start<chosen[k-1][1]:raise ValueError('overlapping gold arguments')
        if role in core:
            if role in used:raise ValueError('repeated gold core role')
            used.append(role)
    indicator=np.zeros(len(spans));indicator[list(gold)]=1
    loss=result['log_partition']-float(indicator@(x@w))
    gradient=x.T@(np.asarray(result['marginals'])-indicator)
    return loss,gradient,result


def fit(example,steps=50):
    if type(steps) is not int or not 0<=steps<=1000:raise ValueError('steps must be 0..1000')
    w=np.array([1.,0.,0.]);trace=[]
    args=(example['n'],example['predicate'],example['spans'],example['features'])
    for step in range(steps+1):
        loss,gradient,_=loss_gradient(*args,w,example['gold']);trace.append(loss)
        if step==steps:break
        rate=1.
        for _ in range(40):
            candidate=w-rate*gradient;new,_,_=loss_gradient(*args,candidate,example['gold'])
            if new<=loss-1e-4*rate*float(gradient@gradient):w=candidate;break
            rate*=.5
        else:raise ArithmeticError('line search did not accept a step')
    return w,trace


def demo():
    spans=[(0,1,'ARG0'),(2,3,'ARG0'),(2,3,'ARG2'),(3,5,'ARG1'),(3,5,'ARG2'),(2,5,'ARG1'),(5,7,'ARGM-TMP')]
    example={'tokens':['Mina','handed','Jo','a','map','on','Monday'],'n':7,'predicate':1,'spans':spans,
             'features':[[4,1,0],[5,0,1],[3.5,1,0],[3,1,0],[3.8,0,1],[5,0,1],[1,1,0]],'gold':[0,2,3,6]}
    initial=infer(7,1,spans,np.asarray(example['features'])@np.array([1.,0.,0.]))
    weights,trace=fit(example);final=infer(7,1,spans,np.asarray(example['features'])@weights)
    hand=infer(2,None,[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')],np.log([2.,3.,5.]))
    return {'example':example,'initial':initial,'final':final,'weights':weights.tolist(),'loss_trace':trace,
            'hand':hand,'scope':'Given predicate and candidates; original linear constrained toy fit, not an automatic parser or corpus benchmark.'}

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
