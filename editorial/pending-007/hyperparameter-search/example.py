import numpy as np
from itertools import product
from random import Random


def fit(x,y,degree,penalty):
    x,y=np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    if type(degree) is not int or not 1<=degree<=3 or not np.isfinite(penalty) or not 0<penalty<=10:raise ValueError('degree 1..3 and penalty in (0,10] required')
    if x.ndim!=1 or y.shape!=x.shape or not 1<=len(x)<=32 or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('matched finite training vectors required')
    X=np.vander(x,degree+1,increasing=True);D=np.diag([0.]+[1.]*degree)
    return np.linalg.solve(X.T@X/len(x)+penalty*D,X.T@y/len(x))


def mse(coef,x,y):
    x,y=np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    if x.ndim!=1 or x.size==0 or y.shape!=x.shape or not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('matched finite evaluation vectors required')
    return float(np.mean((np.vander(x,len(coef),increasing=True)@coef-y)**2))


def search(candidates,train_x,train_y,valid_x,valid_y):
    if not 1<=len(candidates)<=64:raise ValueError('one to 64 trials required')
    records=[]
    for i,(degree,penalty) in enumerate(candidates):
        coef=fit(train_x,train_y,degree,penalty)
        records.append(dict(trial=i,degree=degree,penalty=penalty,score=mse(coef,valid_x,valid_y),coef=coef))
    return min(records,key=lambda r:(r['score'],r['trial'])),records


if __name__=='__main__':
    tx=np.array([-1.,-.5,0.,.5,1.]);ty=tx**2+np.array([.1,-.1,0,.1,-.1])
    vx=np.array([-.75,-.25,.25,.75]);vy=vx**2
    test_x=np.array([-.9,-.1,.1,.9]);test_y=test_x**2
    rng=Random(7)
    grid=list(product((1,2,3),(.001,.1,10.)))
    random=[(rng.choice((1,2,3)),10**rng.uniform(-3,1)) for _ in range(9)]
    for name,candidates in (('grid',grid),('random',random)):
        winner,records=search(candidates,tx,ty,vx,vy)
        print(name,'trials:',len(records),'winner:',winner['degree'],round(winner['penalty'],9))
        print('validation / locked test MSE:',round(winner['score'],9),round(mse(winner['coef'],test_x,test_y),9))
    print('training-mean baseline validation MSE:',round(float(np.mean((np.mean(ty)-vy)**2)),9))
