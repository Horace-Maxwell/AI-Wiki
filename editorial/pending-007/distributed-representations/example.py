import itertools
import numpy as np


def data():
    x=np.array(list(itertools.product([-1.,1.],repeat=3)));y=x@np.array([2.,-1,.5]);return x,y


def fit_predict(features,target,train):
    f=np.asarray(features,dtype=float);y=np.asarray(target,dtype=float);ids=np.asarray(train,dtype=int)
    if f.ndim!=2 or y.shape!=(len(f),) or ids.ndim!=1 or not len(ids) or np.any(ids<0) or np.any(ids>=len(f)) or len(set(ids.tolist()))!=len(ids):raise ValueError('Use aligned features, targets and unique training rows.')
    weights=np.linalg.lstsq(f[ids],y[ids],rcond=None)[0];return f@weights,weights


if __name__ == '__main__':
    x,y=data();train=[0,1,2,4];test=[3,5,6,7]
    f=np.c_[x,np.ones(8)];distributed,w=fit_predict(f,y,train);local,_=fit_predict(np.eye(8),y,train)
    print('shared feature weights',w.round(9).tolist(),'held-out targets',y[test].tolist());print('distributed / local held-out MSE',round(float(np.mean((distributed[test]-y[test])**2)),12),round(float(np.mean((local[test]-y[test])**2)),9))
    rotation=np.array([[1.,1,0],[0,1,1],[1,0,1]]);mixed,_=fit_predict(np.c_[x@rotation,np.ones(8)],y,train);print('invertible mixing prediction error',float(np.max(np.abs(mixed-distributed))))
    interaction=x[:,0]*x[:,1];linear,_=fit_predict(f,interaction,list(range(8)));nonlinear,_=fit_predict(np.c_[f,interaction],interaction,list(range(8)));print('interaction target linear / product-feature MSE',round(float(np.mean((linear-interaction)**2)),9),round(float(np.mean((nonlinear-interaction)**2)),12))
