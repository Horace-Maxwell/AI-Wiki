import numpy as np


def adam_step(state,gradient,rate=.1,betas=(.5,.5),eps=.1):
    p,m,v,t=state;p,m,v,g=[np.array(x,dtype=np.float64,copy=True) for x in (p,m,v,gradient)]
    b1,b2=betas
    if p.ndim!=1 or not 1<=p.size<=8 or any(x.shape!=p.shape for x in (m,v,g)):raise ValueError('matching one-dimensional vectors required')
    if not all(np.isfinite(x).all() for x in (p,m,v,g)) or np.any(v<0):raise ValueError('finite states and nonnegative second moment required')
    if type(t) is not int or not 0<=t<10000 or not all(np.isfinite(x) for x in (rate,b1,b2,eps)):raise ValueError('finite options and valid counter required')
    if not 0<rate<=1 or not 0<=b1<1 or not 0<=b2<1 or not 0<eps<=1:raise ValueError('invalid optimizer options')
    t+=1;m=b1*m+(1-b1)*g;v=b2*v+(1-b2)*g*g
    mh=m/(1-b1**t);vh=v/(1-b2**t)
    p-=rate*mh/(np.sqrt(vh)+eps)
    if not all(np.isfinite(x).all() for x in (p,m,v)):raise ValueError('nonfinite update')
    return p,m,v,t


def initial(d=2):return np.zeros(d),np.zeros(d),np.zeros(d),0


if __name__=='__main__':
    state=initial(1)
    for g in (2.,-.5,0.,3.):
        state=adam_step(state,[g]);p,m,v,t=state
        print(t,'p / m / v:',[round(float(x[0]),9) for x in (p,m,v)])
    target=np.array([1.,-1.]);curvature=np.array([1.,4.]);state=initial()
    for _ in range(12):state=adam_step(state,curvature*(state[0]-target))
    loss=float(np.sum(curvature*(state[0]-target)**2)/2)
    print('fitted point / loss:',np.round(state[0],9).tolist(),round(loss,9))
    corrected=.1*2/(2+.1);uncorrected=.1/(np.sqrt(2)+.1)
    print('first corrected / uncorrected step magnitude:',round(corrected,9),round(uncorrected,9))
