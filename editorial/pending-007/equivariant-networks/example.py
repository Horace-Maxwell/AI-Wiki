import numpy as np


def layer(position,features):
    x,h = np.asarray(position,dtype=float),np.asarray(features,dtype=float)
    if x.ndim != 2 or not 1 <= len(x) <= 12 or not 1 <= x.shape[1] <= 3 or h.shape != (len(x),) or not np.isfinite(x).all() or not np.isfinite(h).all():
        raise ValueError('Use small finite coordinates and scalar node features.')
    delta=x[:,None,:]-x[None,:,:];d2=np.sum(delta**2,axis=2)
    message=.1*np.tanh(h[:,None]+h[None,:]-.2*d2);np.fill_diagonal(message,0)
    updated=x+np.sum(delta*message[:,:,None],axis=1)/max(len(x)-1,1)
    scalar=h+np.tanh(message.sum(axis=1))
    return updated,scalar


def example():return np.array([[0.,0],[1,0],[0,2]]),np.array([1.,.5,-.5])


if __name__ == '__main__':
    x,h=example();y,g=layer(x,h);print('coordinate update',y.round(9).tolist(),'scalar update',g.round(9).tolist())
    angle=.7;q=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]]);shift=np.array([3.,-2.])
    ry,rg=layer(x@q.T+shift,h);print('rotation/translation errors',float(np.max(np.abs(ry-(y@q.T+shift)))),float(np.max(np.abs(rg-g))))
    sy,_=layer(2*x,h);print('scale-equivariance discrepancy',round(float(np.max(np.abs(sy-2*y))),9),'centroid drift',np.max(np.abs(y.mean(axis=0)-x.mean(axis=0))))
