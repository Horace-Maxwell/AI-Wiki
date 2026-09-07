import numpy as np

X=np.array([[-1.,-1],[-1,1],[1,-1],[1,1]])


def initial():return np.r_[np.array([[.2,-.3,.1],[.4,.2,-.2]]).ravel(),np.zeros(3),np.zeros(2)]


def objective(theta,penalty=.1):
    t=np.asarray(theta,dtype=float)
    if t.shape!=(11,) or not np.isfinite(t).all() or not np.isfinite(penalty) or penalty<0:raise ValueError('Use 11 finite tied-weight parameters and a nonnegative penalty.')
    w=t[:6].reshape(2,3);b=t[6:9];c=t[9:11];h=np.exp(-np.logaddexp(0,-(X@w+b)));slope=h*(1-h);norm2=np.sum(w*w,axis=0);error=h@w.T+c-X
    reconstruction=.5*np.sum(error**2)/len(X);jacobian=np.mean(np.sum(slope**2*norm2,axis=1))
    gz=(error@w/len(X))*slope+penalty*2*slope**2*(1-2*h)*norm2/len(X)
    gw=X.T@gz+error.T@h/len(X)+penalty*2*w*np.mean(slope**2,axis=0)
    return float(reconstruction+penalty*jacobian),np.r_[gw.ravel(),gz.sum(axis=0),error.mean(axis=0)],float(reconstruction),float(jacobian)


def encode(x,theta):
    w=theta[:6].reshape(2,3);return np.exp(-np.logaddexp(0,-(np.asarray(x)@w+theta[6:9])))


def train(penalty):
    t=initial()
    for _ in range(2500):t-=.1*objective(t,penalty)[1]
    return t,objective(t,penalty)


if __name__=='__main__':
    for penalty in (0.,1.):
        t,(loss,g,reconstruction,jac)=train(penalty);print('penalty',penalty,'reconstruction',round(reconstruction,9),'mean encoder Jacobian squared norm',round(jac,9),'objective',round(loss,9))
    t=initial();eps=1e-5;x=X[0];numeric=np.column_stack([(encode(x+eps*np.eye(2)[k],t)-encode(x-eps*np.eye(2)[k],t))/(2*eps) for k in range(2)]);h=encode(x,t);exact=(h*(1-h))[:,None]*t[:6].reshape(2,3).T;print('input Jacobian finite-difference error',float(np.max(np.abs(exact-numeric))))
