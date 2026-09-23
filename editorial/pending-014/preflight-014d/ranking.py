"""Original pointwise, pairwise and listwise objectives on a common linear scorer."""
import json
import numpy as np


def validate(features,labels):
    x=np.asarray(features,float);y=np.asarray(labels,float)
    if x.ndim!=3 or min(x.shape)==0 or y.shape!=x.shape[:2] or not np.isfinite(x).all() or not np.isfinite(y).all() or (y<0).any():raise ValueError('query/item/feature tensor and nonnegative labels required')
    return x,y


def sigmoid(x):return np.exp(-np.logaddexp(0,-np.asarray(x,float)))


def loss_gradient(features,labels,weights,kind='pairwise',regularization=.01):
    x,y=validate(features,labels);w=np.asarray(weights,float)
    if w.shape!=(x.shape[2],) or not np.isfinite(w).all() or not np.isfinite(regularization) or regularization<0:raise ValueError('compatible finite weights and ridge required')
    scores=x@w;g=np.zeros_like(scores)
    if kind=='pointwise':
        error=scores-y;loss=.5*float(np.mean(error*error));g=error/error.size
    elif kind=='pairwise':
        pairs=[(q,i,j) for q in range(len(y)) for i in range(y.shape[1]) for j in range(y.shape[1]) if y[q,i]>y[q,j]]
        if not pairs:raise ValueError('at least one strict preference pair required')
        loss=0.
        for q,i,j in pairs:
            delta=scores[q,i]-scores[q,j];loss+=float(np.logaddexp(0,-delta))/len(pairs)
            derivative=-float(sigmoid(-delta))/len(pairs);g[q,i]+=derivative;g[q,j]-=derivative
    elif kind=='listwise':
        gains=np.exp2(y)-1
        if not np.isfinite(gains).all() or (gains.sum(axis=1)==0).any():raise ValueError('finite positive total gain per query required')
        target=gains/gains.sum(axis=1,keepdims=True);shift=scores-scores.max(axis=1,keepdims=True);logp=shift-np.log(np.exp(shift).sum(axis=1,keepdims=True))
        loss=-float(np.sum(target*logp))/len(y);g=(np.exp(logp)-target)/len(y)
    else:raise ValueError('unknown ranking objective')
    return loss+.5*regularization*float(w@w),np.einsum('qif,qi->f',x,g)+regularization*w


def fit(features,labels,kind='pairwise',steps=400,rate=.2,regularization=.01):
    x,y=validate(features,labels)
    if not isinstance(steps,int) or steps<0 or not np.isfinite(rate) or rate<=0:raise ValueError('valid optimizer controls required')
    w=np.zeros(x.shape[2]);history=[]
    for step in range(steps+1):
        loss,g=loss_gradient(x,y,w,kind,regularization);history.append(loss)
        if step<steps:w-=rate*g
    return w,history


def ndcg(labels,scores,k=3):
    y=np.asarray(labels,float);s=np.asarray(scores,float)
    if y.ndim!=1 or s.shape!=y.shape or not np.isfinite(y).all() or not np.isfinite(s).all() or (y<0).any() or not isinstance(k,int) or k<1:raise ValueError('valid label/score vectors and positive k required')
    def dcg(order):return sum(float(np.expm1(np.log(2)*y[i]))/np.log2(rank+2) for rank,i in enumerate(order[:k]))
    ideal=dcg(sorted(range(len(y)),key=lambda i:(-y[i],i)))
    return dcg(sorted(range(len(s)),key=lambda i:(-s[i],i)))/ideal if ideal else None


def demo():
    rng=np.random.default_rng(23);x=rng.normal(size=(3,5,3));latent=x@np.array([1.,-.5,.3]);y=np.zeros((3,5))
    for q in range(3):
        order=np.argsort(-latent[q]);y[q,order[0]]=2;y[q,order[1:3]]=1
    rows=[]
    for kind in ['pointwise','pairwise','listwise']:
        w,h=fit(x,y,kind);scores=x@w
        rows.append(dict(kind=kind,loss=[h[0],h[-1]],weights=w.tolist(),ndcg=[ndcg(y[q],scores[q]) for q in range(3)]))
    y1=np.array([2.,1.,0.]);s1=np.array([.4,.3,-.2]);offset=10.
    pair=lambda s:float(np.mean([np.logaddexp(0,-(s[i]-s[j])) for i in range(3) for j in range(3) if y1[i]>y1[j]]))
    target=(2**y1-1)/(2**y1-1).sum()
    listloss=lambda s:float(-target@(s-np.logaddexp.reduce(s)))
    return dict(rows=rows,labels=y.tolist(),strict_pairs=sum(y[q,i]>y[q,j] for q in range(3) for i in range(5) for j in range(5)).item(),
                offset_example=dict(pointwise=[float(np.mean((s1-y1)**2)/2),float(np.mean((s1+offset-y1)**2)/2)],pairwise=[pair(s1),pair(s1+offset)],listwise=[listloss(s1),listloss(s1+offset)]),
                hand=dict(tied_pair_loss=float(np.logaddexp(0,0)),ndcg_swapped=ndcg([2,1,0],[1,2,0],k=2)))


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
