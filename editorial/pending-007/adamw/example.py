import numpy as np


def update(state,gradient,rate=.1,decay=.2,mask=None,decoupled=True,betas=(.5,.5),eps=.1):
    p,m,v,t=state;p,m,v,g=[np.array(x,dtype=np.float64,copy=True) for x in (p,m,v,gradient)]
    select=np.ones_like(p) if mask is None else np.asarray(mask,dtype=np.float64)
    b1,b2=betas
    if p.ndim!=1 or not 1<=p.size<=8 or any(x.shape!=p.shape for x in (m,v,g,select)):raise ValueError('matching bounded vectors required')
    if not all(np.isfinite(x).all() for x in (p,m,v,g,select)) or np.any(v<0) or not np.isin(select,[0,1]).all():raise ValueError('finite state, nonnegative moment and binary mask required')
    if type(t) is not int or not 0<=t<10000 or not all(np.isfinite(x) for x in (rate,decay,b1,b2,eps)):raise ValueError('valid counter and finite options required')
    if not 0<=rate<=1 or not 0<=decay<=1 or not 0<=b1<1 or not 0<=b2<1 or not 0<eps<=1:raise ValueError('invalid optimizer options')
    old=p.copy()
    if not decoupled:g+=decay*select*old
    t+=1;m=b1*m+(1-b1)*g;v=b2*v+(1-b2)*g*g
    adaptive=(m/(1-b1**t))/(np.sqrt(v/(1-b2**t))+eps)
    p=old-rate*adaptive
    if decoupled:p-=rate*decay*select*old
    if not all(np.isfinite(x).all() for x in (p,m,v)):raise ValueError('nonfinite update')
    return p,m,v,t


def initial():return np.array([2.,-1.]),np.zeros(2),np.zeros(2),0


if __name__=='__main__':
    for mode in (True,False):
        state=update(initial(),[0,0],decoupled=mode)
        later=update(state,[0,0],decay=0,decoupled=mode)
        print('decoupled' if mode else 'coupled','first position / first moment / second moment:',*[np.round(x,9).tolist() for x in state[:3]])
        print('coefficient switched off, next position:',np.round(later[0],9).tolist())
    state=initial()
    for rate in (.1,.2,.05):state=update(state,[0,0],rate=rate,mask=[1,0])
    print('masked pure-decay endpoint:',np.round(state[0],9).tolist())
    state=(np.array([2.]),np.zeros(1),np.zeros(1),0)
    correct=update(state,[.3])[0][0];wrong=(2-.1*.3/(.3+.1))*(1-.1*.2)
    print('old-weight decay / shrink-after-update:',round(correct,9),round(wrong,9))
