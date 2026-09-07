import numpy as np

PROTOTYPES=np.array([[1.,0],[-.5,np.sqrt(3)/2],[-.5,-np.sqrt(3)/2]])


def views():
    x=np.repeat(PROTOTYPES,2,axis=0)+np.tile([[.1,-.15],[-.1,.15]],(3,1));return x,x@np.array([[.9,.1],[-.1,1.1]])


def softmax(logits):
    a=logits-logits.max(axis=1,keepdims=True);e=np.exp(a);return e/e.sum(axis=1,keepdims=True)


def assignments(scores,epsilon=.3,steps=500):
    if scores.ndim!=2 or min(scores.shape)<1 or not np.isfinite(scores).all() or epsilon<=0 or steps<1 or (scores.max()-scores.min())/epsilon>600:raise ValueError('Use a finite score matrix, positive epsilon and positive iteration count.')
    b,k=scores.shape;q=np.exp((scores-scores.max())/epsilon);q/=q.sum()
    for _ in range(steps):q*=((1/b)/q.sum(axis=1))[:,None];q*=((1/k)/q.sum(axis=0))[None,:]
    q*=((1/b)/q.sum(axis=1))[:,None];return b*q


def targets(w):return [assignments(np.tanh(x@w)@PROTOTYPES.T) for x in views()]


def objective(w,frozen_targets):
    loss=0.;gradient=np.zeros_like(w)
    for view,x in enumerate(views()):
        h=np.tanh(x@w);logits=h@PROTOTYPES.T/.5;p=softmax(logits);target=frozen_targets[1-view];logp=logits-logits.max(axis=1,keepdims=True);logp-=np.log(np.exp(logp).sum(axis=1,keepdims=True));loss-=.5*np.mean(np.sum(target*logp,axis=1));gh=.5*(p-target)@PROTOTYPES/(.5*len(x));gradient+=x.T@(gh*(1-h*h))
    return float(loss),gradient


def initial():return np.array([[.3,1.],[.1,.2]])


def train(steps=150):
    w=initial();start=objective(w,targets(w))[0]
    for _ in range(steps):w-=.1*objective(w,targets(w))[1]
    return w,start,objective(w,targets(w))[0]


if __name__=='__main__':
    w,start,end=train();q=targets(w)[0];print('swapped prediction loss',round(start,9),round(end,9),'assignment mass per prototype',q.sum(axis=0).round(9).tolist(),'hard assignment counts',np.bincount(q.argmax(axis=1),minlength=3).tolist())
    scores=np.tile([2.,0.,0.],(6,1));balanced=assignments(scores);print('biased-score naive counts',np.bincount(scores.argmax(axis=1),minlength=3).tolist(),'balanced row',balanced[0].round(9).tolist(),'soft column masses',balanced.sum(axis=0).round(9).tolist())
    z=np.zeros((2,2));print('collapsed loss / gradient norm',objective(z,targets(z))[0],float(np.linalg.norm(objective(z,targets(z))[1])))
