"""Original linear two-tower contrastive model; no images or pretrained CLIP."""
import json
import numpy as np

def normalize(x):
    x=np.asarray(x,float)
    if x.ndim!=2 or not np.isfinite(x).all():raise ValueError('Finite matrix required')
    norm=np.linalg.norm(x,axis=1,keepdims=True)
    if np.any(norm<1e-12):raise ValueError('Nonzero finite rows required')
    return x/norm,norm

def logsoftmax(x,axis=1):
    x=x-np.max(x,axis=axis,keepdims=True)
    return x-np.log(np.exp(x).sum(axis=axis,keepdims=True))

def features(offset=0.,count=8):
    if not isinstance(count,int) or isinstance(count,bool) or not 2<=count<=64:raise ValueError('Use 2..64 pairs')
    angle=2*np.pi*(np.arange(count)+offset)/count;s=np.c_[np.cos(angle),np.sin(angle)]
    return s@np.array([[1.2,.3],[.2,.8]]),s@np.array([[-.2,1.1],[.9,.1]])

def objective(theta,x,y):
    theta=np.asarray(theta,float);x=np.asarray(x,float);y=np.asarray(y,float)
    if theta.shape!=(9,) or x.shape!=y.shape or x.ndim!=2 or x.shape[1]!=2 or len(x)<2 or not np.isfinite(theta).all() or abs(theta[-1])>8:raise ValueError('Invalid paired inputs')
    wi,wt=theta[:4].reshape(2,2),theta[4:8].reshape(2,2);u,nu=normalize(x@wi);v,nv=normalize(y@wt)
    scale=np.exp(theta[-1]);score=scale*u@v.T;n=len(x);a,b=logsoftmax(score),logsoftmax(score,0)
    loss=-.5*np.mean(np.diag(a)+np.diag(b));g=(np.exp(a)+np.exp(b)-2*np.eye(n))/(2*n)
    gu=scale*g@v;gv=scale*g.T@u
    dx=(gu-u*np.sum(gu*u,axis=1,keepdims=True))/nu;dy=(gv-v*np.sum(gv*v,axis=1,keepdims=True))/nv
    grad=np.r_[(x.T@dx).ravel(),(y.T@dy).ravel(),np.sum(g*score)]
    return float(loss),grad,score

def train(updates=800):
    if not isinstance(updates,int) or isinstance(updates,bool) or not 0<=updates<=3000:raise ValueError('Invalid update count')
    theta=np.r_[np.random.default_rng(7).normal(size=8),np.log(2.)];x,y=features();history=[]
    for step in range(updates+1):
        loss,g,_=objective(theta,x,y)
        if step%100==0 or step==updates:history.append(loss)
        if step<updates:
            theta-=.08*g;theta[-1]=np.clip(theta[-1],-3,np.log(50))
    return theta,history

def demo():
    theta,history=train();x,y=features(.5);score=objective(theta,x,y)[2]
    duplicate=np.ones((2,2));duplicate_loss=objective(theta,duplicate,duplicate)[0]
    return dict(training_loss=history,logit_scale=float(np.exp(theta[-1])),train_accuracy=float(np.mean(np.argmax(objective(theta,*features())[2],axis=1)==np.arange(8))),heldout_pair_accuracy=float(np.mean(np.argmax(score,axis=1)==np.arange(8))),duplicate_pair_loss=duplicate_loss,candidate_probabilities={str(s):np.exp(logsoftmax(np.array([[1.,.8,0.]])*s))[0].tolist() for s in [2,20]},parameters=theta.tolist())
if __name__=='__main__':print(json.dumps(demo(),indent=2))
