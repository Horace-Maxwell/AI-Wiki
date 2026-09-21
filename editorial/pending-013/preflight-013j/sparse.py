"""Original context-free sparse encoder: train vocabulary coordinates, not a language model."""
import json
import numpy as np
# Authored token IDs: repair=0, bicycle=1, brake=2, cable=3,
# cycle=4, stopping=5, wire=6, car=7, cell=8, research=9.
QUERIES=[[0,1,2,3],[7,2,0],[8,4,9]]
DOCS=[[0,1,2,3],[1,2],[1],[7,2,3,0],[4,5,6],[0,1,2,3,3,3],[],[2,3,1,0],[8,4,5,9]]

def encode(w, sequences, pooling='max'):
    w=np.asarray(w,dtype=float)
    if w.ndim!=2 or w.shape[0]!=w.shape[1] or not np.isfinite(w).all() or pooling not in ('sum','max'):
        raise ValueError('finite square map and sum/max pooling required')
    output=[];cache=[]
    for seq in sequences:
        if any(type(t) is not int or t<0 or t>=len(w) for t in seq):raise ValueError('token out of vocabulary')
        if not seq:output.append(np.zeros(len(w)));cache.append(None);continue
        z=w[seq];a=np.log1p(np.maximum(z,0));choice=np.argmax(a,axis=0)
        output.append(a.sum(axis=0) if pooling=='sum' else a[choice,np.arange(len(w))])
        cache.append((seq,z,choice))
    return np.array(output),cache

def backward(w, cache, grad, pooling='max'):
    result=np.zeros_like(w)
    for row,item in zip(grad,cache):
        if item is None:continue
        seq,z,choice=item;g=np.broadcast_to(row,z.shape).copy()
        if pooling=='max':g*=np.arange(len(seq))[:,None]==choice[None,:]
        g*=np.where(z>0,1/(1+np.maximum(z,0)),0)
        np.add.at(result,seq,g)
    return result

def objective(w,regularization=.03):
    if not np.isfinite(regularization) or regularization<0:raise ValueError('nonnegative regularization required')
    q,cq=encode(w,QUERIES);d,cd=encode(w,DOCS);s=q@d.T
    mask=np.zeros(s.shape,dtype=bool)
    for i,ids in enumerate(([0,4,5,7],[3],[8])):mask[i,ids]=True
    z=s-s.max(axis=1,keepdims=True);e=np.exp(z);p=e/e.sum(axis=1,keepdims=True)
    positive=np.where(mask,s,-np.inf);shift=positive.max(axis=1,keepdims=True)
    ep=np.exp(positive-shift);pp=ep/ep.sum(axis=1,keepdims=True)
    rank=float(np.mean(s.max(axis=1,keepdims=True)+np.log(e.sum(axis=1,keepdims=True))-shift-np.log(ep.sum(axis=1,keepdims=True))))
    gs=(p-pp)/len(q);mq=q.mean(axis=0);md=d.mean(axis=0)
    penalty=float(mq@mq+md@md)
    gq=gs@d+2*regularization*mq/len(q);gd=gs.T@q+2*regularization*md/len(d)
    grad=backward(w,cq,gq)+backward(w,cd,gd)
    return rank+regularization*penalty,grad,dict(rank_loss=rank,proxy=penalty,
        active_query_coordinates=float(np.count_nonzero(q)/len(q)),
        active_doc_coordinates=float(np.count_nonzero(d)/len(d)),
        posting_products=int(np.sum((q>0).astype(int)@(d>0).astype(int).T)),
        top1=np.argmax(s,axis=1).tolist())

def train(regularization,steps=400):
    if type(steps) is not int or not 0<=steps<=2000:raise ValueError('steps in 0..2000 required')
    w=np.random.default_rng(13).normal(0,.2,(10,10))+np.eye(10)
    initial=objective(w,regularization)[0]
    for _ in range(steps):
        _,g,_=objective(w,regularization);w-=.15*g
    loss,_,stats=objective(w,regularization)
    return dict(regularization=regularization,initial_objective=initial,final_objective=loss,**stats)

def demo():
    a=np.array([[2.,0],[2.,0]]);b=np.array([[1.,1],[1.,1]])
    return dict(runs=[train(x) for x in [0.,.03,.3]],
        counterexample=dict(l1=[2.,2.],proxy=[float((x.mean(axis=0)**2).sum()) for x in [a,b]],
                            active=[1,2]),
        scope='Three training queries and nine simplified authored documents; context-free token map, not SPLADE reproduction.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
