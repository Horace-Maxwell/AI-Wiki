import numpy as np


def loss_gradient(a,b):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.ndim!=2 or a.shape!=b.shape or not 2<=len(a)<=16 or not 1<=a.shape[1]<=8 or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Use matching finite batches with at least two rows.')
    n,d=a.shape;invariance=float(np.mean((a-b)**2));ga=50*(a-b)/(n*d);gb=-ga;variance=0.;covariance=0.
    for x,g in ((a,ga),(b,gb)):
        centered=x-x.mean(axis=0);std=np.sqrt(np.sum(centered**2,axis=0)/(n-1)+1e-4);variance+=.5*np.mean(np.maximum(0,1-std));g-=25*centered*(std<1)/(2*d*(n-1)*std)
        cov=centered.T@centered/(n-1);np.fill_diagonal(cov,0);covariance+=np.sum(cov**2)/d;g+=4*centered@cov/((n-1)*d)
    return 25*invariance+25*variance+covariance,ga,gb,np.array([invariance,variance,covariance])


def views():
    x=np.array([[1.,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])
    return x,x*np.array([1.1,.9,1.05])


def train(steps=600):
    a,b=views();w=.3*np.array([[1.,.3,0],[.1,1,.2],[.3,-.1,1]]);start=loss_gradient(a@w,b@w)[0]
    for _ in range(steps):loss,ga,gb,parts=loss_gradient(a@w,b@w);w-=.003*(a.T@ga+b.T@gb)
    return w,start,loss_gradient(a@w,b@w)


if __name__=='__main__':
    w,start,(end,ga,gb,parts)=train();a,b=views();print('VICReg-style objective before/after',round(start,9),round(end,9),'unweighted invariance/variance/covariance',parts.round(9).tolist());print('view-A sample standard deviations',np.std(a@w,axis=0,ddof=1).round(9).tolist())
    c=np.ones((4,3));loss,ga,gb,parts=loss_gradient(c,c);print('constant objective',loss,'gradient norms',float(np.linalg.norm(ga)),float(np.linalg.norm(gb)))
