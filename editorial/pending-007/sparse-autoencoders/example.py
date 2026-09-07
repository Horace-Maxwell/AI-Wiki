import numpy as np

X=np.array([[0.,0],[0,1],[1,0],[1,1]])


def initial():return np.r_[np.array([[.2,-.3,.1],[.4,.2,-.2]]).ravel(),np.zeros(3),np.array([[.3,-.2],[-.1,.4],[.2,.1]]).ravel(),np.zeros(2)]


def objective(theta,beta=.1,rho=.1,decay=.001):
    t=np.asarray(theta,dtype=float)
    if t.shape!=(17,) or not np.isfinite(t).all() or beta<0 or not 0<rho<1 or decay<0:raise ValueError('Use 17 finite parameters and valid sparsity controls.')
    w=t[:6].reshape(2,3);b=t[6:9];v=t[9:15].reshape(3,2);c=t[15:17];h=np.exp(-np.logaddexp(0,-(X@w+b)));mean=h.mean(axis=0)
    if np.any((mean<=0)|(mean>=1)):raise ValueError('Saturated means make the KL objective singular.')
    error=h@v+c-X;reconstruction=.5*np.sum(error**2)/len(X);kl=np.sum(rho*np.log(rho/mean)+(1-rho)*np.log((1-rho)/(1-mean)))
    gh=error@v.T/len(X)+beta*(-rho/mean+(1-rho)/(1-mean))/len(X);gz=gh*h*(1-h)
    grad=np.r_[(X.T@gz+decay*w).ravel(),gz.sum(axis=0),(h.T@error/len(X)+decay*v).ravel(),error.mean(axis=0)]
    return float(reconstruction+beta*kl+.5*decay*(np.sum(w*w)+np.sum(v*v))),grad,mean,float(reconstruction)


def train(beta):
    t=initial()
    for _ in range(4000):t-=.1*objective(t,beta)[1]
    return t,objective(t,beta)


if __name__=='__main__':
    for beta in (0.,.1,1.):
        t,(loss,g,mean,reconstruction)=train(beta);print('beta',beta,'mean activations',mean.round(9).tolist(),'reconstruction',round(reconstruction,9),'objective',round(loss,9))
    rho=.1;balanced=np.array([[.2,0],[0,.2]]);same=np.full((2,2),.1);print('same unit means',balanced.mean(axis=0).tolist(),same.mean(axis=0).tolist(),'different per-example patterns')
