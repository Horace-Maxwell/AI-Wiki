import numpy as np


def normalize(x):
    norm=np.linalg.norm(x,axis=1,keepdims=True)
    if np.any(norm<1e-10):raise ValueError('Nonzero rows are required.')
    return x/norm,norm


def query_objective(weight,x,positive,queue,temperature=.3):
    q,norm=normalize(x@weight);keys=np.concatenate([positive[:,None,:],np.broadcast_to(queue,(len(x),*queue.shape))],axis=1);logits=np.einsum('nd,nkd->nk',q,keys)/temperature;shift=logits.max(axis=1,keepdims=True);p=np.exp(logits-shift);p/=p.sum(axis=1,keepdims=True)
    loss=float(np.mean(-np.log(p[:,0])));gq=(np.einsum('nk,nkd->nd',p,keys)-positive)/(temperature*len(x));gr=(gq-q*np.sum(gq*q,axis=1,keepdims=True))/norm
    return loss,x.T@gr


def step(query_weight,key_weight,queue,xq,xk,momentum=.9,rate=.05):
    if not 0<=momentum<=1 or rate<0 or len(queue)<len(xq):raise ValueError('Use valid EMA/rate and a queue at least as large as the batch.')
    positive,_=normalize(xk@key_weight);loss,gradient=query_objective(query_weight,xq,positive,queue)
    next_query=query_weight-rate*gradient
    next_key=momentum*key_weight+(1-momentum)*next_query
    next_queue=np.concatenate([queue[len(xq):],positive],axis=0)
    return next_query,next_key,next_queue,loss,positive


def initial():
    w=np.array([[1.,.2],[-.1,.8]]);queue=np.array([[1.,0],[0,1],[-1,0],[0,-1]]);xq=np.array([[1.,.1],[-.2,1]]);xk=np.array([[.9,-.1],[.1,.9]])
    return w,w.copy(),queue,xq,xk


if __name__=='__main__':
    w,v,queue,xq,xk=initial()
    for i in range(2):
        old=w.copy();w,v,queue,loss,positive=step(w,v,queue,xq,xk);print('step',i+1,'loss',round(loss,9),'encoder lag',round(float(np.linalg.norm(w-v)),9),'queue',queue.round(6).tolist())
    print('query / key encoder',w.round(9).tolist(),v.round(9).tolist())
