"""Original dense degree-two factorization machine with analytic batch gradients."""
import itertools
import json
import numpy as np


def predict(x,model):
    x=np.asarray(x,float); b,w,v=model
    if x.ndim!=2 or w.shape!=(x.shape[1],) or v.ndim!=2 or v.shape[0]!=x.shape[1] or not all(np.isfinite(a).all() for a in (x,w,v)) or not np.isfinite(b):
        raise ValueError('finite compatible feature/model arrays required')
    return b+x@w+.5*np.sum((x@v)**2-(x*x)@(v*v),axis=1)


def objective_gradient(x,y,model,regularization=.001):
    x=np.asarray(x,float);y=np.asarray(y,float);prediction=predict(x,model);b,w,v=model
    if y.shape!=prediction.shape or not len(y) or not np.isfinite(y).all() or not np.isfinite(regularization) or regularization<0:
        raise ValueError('finite targets and nonnegative regularization required')
    error=prediction-y;n=len(y)
    loss=.5*float(error@error)/n+.5*regularization*float(np.sum(w*w)+np.sum(v*v))
    gradient=(float(error.mean()),x.T@error/n+regularization*w,
              x.T@(error[:,None]*(x@v))/n-v*((x*x).T@error/n)[:,None]+regularization*v)
    return loss,gradient


def fit(x,y,rank=2,steps=1000,rate=.1,regularization=.001,seed=8):
    x=np.asarray(x,float);y=np.asarray(y,float)
    if x.ndim!=2 or not isinstance(rank,int) or rank<1 or not isinstance(steps,int) or steps<0 or not np.isfinite(rate) or rate<=0:
        raise ValueError('matrix features and valid optimizer controls required')
    rng=np.random.default_rng(seed);model=(0.,np.zeros(x.shape[1]),rng.normal(0,.1,(x.shape[1],rank)))
    history=[]
    for step in range(steps+1):
        loss,gradient=objective_gradient(x,y,model,regularization);history.append(loss)
        if step<steps:model=tuple(a-rate*g for a,g in zip(model,gradient))
    return model,history


def fixture():
    cases=list(itertools.product(range(4),range(5),range(2)));x=np.zeros((len(cases),11))
    for row,(user,item,context) in enumerate(cases):x[row,[user,4+item,9+context]]=1
    rng=np.random.default_rng(21)
    truth=(3.,rng.normal(0,.1,11),rng.normal(0,.5,(11,2)))
    y=predict(x,truth);test=np.arange(len(x))%5==0
    return x,y,test


def demo():
    x,y,test=fixture();model,h=fit(x[~test],y[~test]);prediction=predict(x,model)
    linear=np.linalg.lstsq(np.column_stack([np.ones((~test).sum()),x[~test]]),y[~test],rcond=None)[0]
    linear_pred=np.column_stack([np.ones(test.sum()),x[test]])@linear
    hand=(.2,np.array([.5,-.5,1.]),np.array([[1.,2.],[2.,-1.],[1.,1.]]))
    return dict(train_count=int((~test).sum()),test_count=int(test.sum()),loss=[h[0],h[-1]],
                train_rmse=float(np.sqrt(np.mean((prediction[~test]-y[~test])**2))),
                test_rmse=[float(np.sqrt(np.mean((linear_pred-y[test])**2))),float(np.sqrt(np.mean((prediction[test]-y[test])**2)))],
                hand_prediction=float(predict(np.array([[1.,2.,0.]]),hand)[0]),
                predictions=prediction[test].tolist(),targets=y[test].tolist())


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
