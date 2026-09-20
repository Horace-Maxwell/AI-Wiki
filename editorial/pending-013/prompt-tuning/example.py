"""Backpropagate into prepended soft embeddings through frozen one-layer attention."""
import json
import numpy as np

def frozen():
    r=np.random.default_rng(23)
    return dict(q=r.normal(0,.6,(3,3)),k=r.normal(0,.6,(3,3)),v=r.normal(0,.6,(3,3)),c=r.normal(0,.8,(3,2)))
def positions(length):return .1*np.sin(np.arange(length)[:,None]+np.arange(3)[None,:])
def forward(prompt,x,w):
    p=np.asarray(prompt,float);x=np.asarray(x,float)
    if p.ndim!=2 or p.shape[1]!=3 or len(p)>4 or x.ndim!=2 or x.shape[1]!=3 or not len(x) or not np.isfinite(p).all() or not np.isfinite(x).all():raise ValueError('Finite embeddings, up to4 prompt vectors, nonempty inputs required')
    h=np.concatenate([np.broadcast_to(p,(len(x),*p.shape)),x[:,None,:]],axis=1)+positions(len(p)+1)
    q=h[:,-1]@w['q'];k=h@w['k'];v=h@w['v'];scores=np.einsum('nd,nld->nl',q,k)/np.sqrt(3)
    scores-=scores.max(axis=1,keepdims=True);a=np.exp(scores);a/=a.sum(axis=1,keepdims=True)
    state=h[:,-1]+np.einsum('nl,nld->nd',a,v);logits=state@w['c'];logits-=logits.max(axis=1,keepdims=True)
    logp=logits-np.log(np.exp(logits).sum(axis=1,keepdims=True))
    return np.exp(logp),dict(logp=logp,q=q,v=v,a=a)
def objective(prompt,x,target,w):
    p,c=forward(prompt,x,w);target=np.asarray(target,float)
    if target.shape!=p.shape or not np.isfinite(target).all() or (target<0).any() or not np.allclose(target.sum(axis=1),1,rtol=0,atol=1e-12):raise ValueError('Normalized target rows required')
    loss=-float(np.sum(target*c['logp'])/len(x));g=(p-target)@w['c'].T/len(x)
    dv=c['a'][:,:,None]*g[:,None,:];da=np.einsum('nd,nld->nl',g,c['v']);ds=c['a']*(da-np.sum(c['a']*da,axis=1,keepdims=True))
    dk=ds[:,:,None]*c['q'][:,None,:]/np.sqrt(3)
    grad=(dk[:,:len(prompt)]@w['k'].T+dv[:,:len(prompt)]@w['v'].T).sum(axis=0)
    return loss,grad

def train(steps=1800):
    if type(steps) is not int or not 0<=steps<=10000:raise ValueError('Bounded integer steps required')
    w=frozen();x=np.random.default_rng(9).normal(size=(12,3));teacher=np.array([[1.,-.5,.7],[-.7,.6,1.2]])
    target,_=forward(teacher,x,w);prompt=np.random.default_rng(17).normal(0,.05,(2,3));initial=prompt.copy();history=[]
    entropy=-float(np.sum(target*np.log(target))/len(x))
    for i in range(steps+1):
        loss,g=objective(prompt,x,target,w)
        if i%300==0 or i==steps:history.append(dict(step=i,loss=loss,kl=loss-entropy))
        if i<steps:prompt-=.8*g
    return prompt,initial,w,x,target,history

def demo():
    p,initial,w,x,target,history=train();pred,_=forward(p,x,w);base,_=forward(np.empty((0,3)),x,w)
    return dict(trace=history,prompt=p.tolist(),initial_prompt=initial.tolist(),trainable=p.size,frozen_parameters=sum(a.size for a in w.values()),weights_unchanged=all(np.array_equal(a,frozen()[k]) for k,a in w.items()),first_target=target[0].tolist(),first_prediction=pred[0].tolist(),no_prompt_first=base[0].tolist(),gradient_norm=float(np.linalg.norm(objective(initial,x,target,w)[1])),scope='Teacher-generated soft labels, frozen random3D attention, positional vectors; train prompt only; not T5 or natural-language generation')
if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
