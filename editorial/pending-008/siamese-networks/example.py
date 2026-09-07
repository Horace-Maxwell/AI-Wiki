import numpy as np

X=np.array([[1.,.3],[1,-.3],[-1,.4],[-1,-.4]])
PAIRS=[(0,1,1),(2,3,1),(0,2,0),(0,3,0),(1,2,0),(1,3,0)]


def objective(theta):
    w=theta[:4].reshape(2,2);bias=theta[4];h=np.tanh(X@w);gh=np.zeros_like(h);gb=0.;loss=0.;probability=[]
    for i,j,label in PAIRS:
        delta=h[i]-h[j];score=bias-delta@delta;p=float(np.exp(-np.logaddexp(0,-score)));loss+=np.logaddexp(0,score)-label*score;error=p-label;g=-2*error*delta;gh[i]+=g;gh[j]-=g;gb+=error;probability.append(p)
    gw=X.T@(gh*(1-h*h));count=len(PAIRS)
    return float(loss/count),np.r_[gw.ravel(),gb]/count,np.array(probability)


def initial():return np.r_[np.array([[.5,.1],[-.2,.7]]).ravel(),0.]


def train():
    t=initial();start=objective(t)[0]
    for _ in range(500):t-=.1*objective(t)[1]
    return t,start,objective(t)


if __name__=='__main__':
    t,start,(end,g,p)=train();print('pair BCE before/after',round(start,9),round(end,9),'same-object probabilities',p.round(9).tolist());print('shared encoder weights',t[:4].reshape(2,2).round(9).tolist(),'comparison bias',round(t[4],9))
    w=t[:4].reshape(2,2);gallery=np.tanh(X[[0,2]]@w);queries=np.tanh(X[[1,3]]@w);distance=np.sum((queries[:,None,:]-gallery[None,:,:])**2,axis=2);print('cached-gallery distances',distance.round(9).tolist(),'nearest support indices',distance.argmin(axis=1).tolist())
