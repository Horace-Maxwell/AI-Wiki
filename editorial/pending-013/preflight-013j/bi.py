"""Original NumPy dual encoder; fitting the training fixture is not generalization."""
import json
import re
import numpy as np
DOCS=['repair bicycle brake cable','bicycle brake adjustment guide','bicycle paint blue frame',
      'car brake cable repair','cycle stopping wire replacement','repair bicycle brake cable cable cable',
      '', 'brake cable bicycle repair','cell cycle stopping research']
QUERIES=['repair bicycle brake cable','car brake repair','cell cycle research']
POSITIVES=({0,4,5,7},{3},{8})

def features(texts, vocabulary):
    out=np.zeros((len(texts),len(vocabulary)))
    for i,text in enumerate(texts):
        tokens=re.findall('[a-z]+',text.lower())
        known=[vocabulary[t] for t in tokens if t in vocabulary]
        for j in known: out[i,j]+=1/len(known)
    return out

def fixture():
    vocab={t:i for i,t in enumerate(sorted(set(re.findall('[a-z]+',' '.join(DOCS+QUERIES)))))}
    labels=np.zeros((3,9),dtype=bool)
    for i,ids in enumerate(POSITIVES):labels[i,list(ids)]=True
    return features(QUERIES,vocab),features(DOCS,vocab),labels

def contrastive(scores,positive):
    scores=np.asarray(scores,dtype=float); positive=np.asarray(positive,dtype=bool)
    if scores.ndim!=2 or not scores.size or scores.shape!=positive.shape or not np.isfinite(scores).all() or not positive.any(axis=1).all():
        raise ValueError('finite scores and at least one positive per row required')
    z=scores-scores.max(axis=1,keepdims=True); e=np.exp(z); total=e.sum(axis=1,keepdims=True)
    zp=np.where(positive,scores,-np.inf); shift=zp.max(axis=1,keepdims=True)
    ep=np.where(positive,np.exp(zp-shift),0.); mass=ep.sum(axis=1,keepdims=True)
    loss=np.mean(scores.max(axis=1,keepdims=True)+np.log(total)-shift-np.log(mass))
    return float(loss),(e/total-ep/mass)/len(scores)

def objective(wq,wd,xq,xd,positive,temperature=.5):
    if not np.isfinite(temperature) or temperature<=0:raise ValueError('positive temperature required')
    q=np.tanh(xq@wq);d=np.tanh(xd@wd)
    loss,g=contrastive(q@d.T/temperature,positive)
    return loss,(xq.T@((g@d/temperature)*(1-q*q)),xd.T@((g.T@q/temperature)*(1-d*d)))

def train(steps=400):
    if type(steps) is not int or not 0<=steps<=2000:raise ValueError('steps in 0..2000 required')
    xq,xd,y=fixture();rng=np.random.default_rng(11)
    wq=rng.normal(0,.3,(xq.shape[1],4));wd=rng.normal(0,.3,wq.shape)
    initial=objective(wq,wd,xq,xd,y)[0]
    for _ in range(steps):
        _,(gq,gd)=objective(wq,wd,xq,xd,y);wq-=.6*gq;wd-=.6*gd
    q=np.tanh(xq@wq);d=np.tanh(xd@wd);s=q@d.T/.5
    return dict(initial_loss=initial,final_loss=objective(wq,wd,xq,xd,y)[0],
                top1=np.argmax(s,axis=1).tolist(),scores=s.tolist(),
                cached_max_error=float(np.max(np.abs(s-np.array([[a@b/.5 for b in d] for a in q])))))

def demo():
    result=train();scores=np.zeros((1,3));one=np.array([[True,False,False]]);multi=np.array([[True,True,False]])
    result.update(false_negative_gradient=contrastive(scores,one)[1][0].tolist(),
                  multi_positive_gradient=contrastive(scores,multi)[1][0].tolist(),
                  scope='Three training queries, nine authored fragments; untied tanh encoders, not DPR or SBERT.')
    return result

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
