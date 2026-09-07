import numpy as np


def views():return np.array([[1.,.1],[.8,-.1],[-.2,1],[.1,.9],[-1,-.4],[-.8,-.6]])


def objective(theta,x=None,temperature=.4):
    x=views() if x is None else np.asarray(x,dtype=float);t=np.asarray(theta,dtype=float)
    if t.shape!=(8,) or x.ndim!=2 or x.shape[1]!=2 or len(x)<2 or len(x)%2 or len(x)>16 or not np.isfinite(x).all() or not np.isfinite(t).all() or temperature<=0:raise ValueError('Use paired adjacent 2D views and eight finite encoder/projector parameters.')
    w=t[:4].reshape(2,2);v=t[4:].reshape(2,2);h=np.tanh(x@w);raw=np.tanh(h@v);norm=np.linalg.norm(raw,axis=1,keepdims=True)
    if np.any(norm<1e-10):raise ValueError('The teaching normalization requires nonzero projections.')
    z=raw/norm;count=len(z);positive=np.arange(count)^1;logits=z@z.T/temperature;np.fill_diagonal(logits,-np.inf);shift=logits.max(axis=1,keepdims=True);p=np.exp(logits-shift);p/=p.sum(axis=1,keepdims=True)
    loss=float(np.mean(-np.log(p[np.arange(count),positive])));g=p.copy();g[np.arange(count),positive]-=1;g/=count
    gz=(g+g.T)@z/temperature;gr=(gz-z*np.sum(gz*z,axis=1,keepdims=True))/norm
    pre=gr*(1-raw*raw);gv=h.T@pre;gw=x.T@((pre@v.T)*(1-h*h))
    return loss,np.r_[gw.ravel(),gv.ravel()],z,p


def initial():return np.r_[np.array([[.7,.2],[-.1,1.]]).ravel(),np.array([[1.,.1],[.2,.8]]).ravel()]


if __name__=='__main__':
    t=initial();start=objective(t)[0]
    for _ in range(150):t-=.03*objective(t)[1]
    loss,g,z,p=objective(t);print('NT-Xent before/after',round(start,9),round(loss,9),'positive probabilities',p[np.arange(6),np.arange(6)^1].round(9).tolist());print('self probabilities',np.diag(p).tolist())
    one=objective(initial(),views()[:2]);print('one-object batch loss / gradient norm',one[0],float(np.linalg.norm(one[1])))
    collapsed=objective(initial(),np.tile([[1.,0]],(6,1)));print('collapsed loss',round(collapsed[0],9),'log(5)',round(float(np.log(5)),9),'gradient norm',float(np.linalg.norm(collapsed[1])))
