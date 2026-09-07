import numpy as np


def step(theta,accumulator,gradient,rate=.5,eps=.1):
    p,s,g=[np.array(v,dtype=np.float64,copy=True) for v in (theta,accumulator,gradient)]
    if p.ndim!=1 or not 1<=p.size<=8 or s.shape!=p.shape or g.shape!=p.shape:raise ValueError('matching one-dimensional vectors required')
    if not all(np.isfinite(v).all() and np.all(np.abs(v)<=1e6) for v in (p,s,g)) or np.any(s<0):raise ValueError('finite bounded values and nonnegative accumulator required')
    if not np.isfinite(rate) or not np.isfinite(eps) or not 0<rate<=1 or not 0<eps<=1:raise ValueError('rate and epsilon must be in (0,1]')
    s+=g*g;effective=rate/(np.sqrt(s)+eps)
    return p-effective*g,s,effective


def fit(steps=8):
    p=np.zeros(2);s=np.zeros(2);target=np.array([1.,-1.]);curvature=np.array([1.,9.]);rows=[]
    for _ in range(steps):
        g=curvature*(p-target);p,s,effective=step(p,s,g)
        rows.append((p.copy(),s.copy(),float(np.sum(curvature*(p-target)**2)/2)))
    return rows


if __name__=='__main__':
    p=np.zeros(2);s=np.zeros(2)
    for g in ([1,0],[1,0],[1,0],[1,1]):p,s,e=step(p,s,g)
    print('frequent / rare accumulator:',s.tolist())
    print('same-gradient effective rates:',np.round(e,9).tolist())
    rows=fit()
    print('first fitted point:',np.round(rows[0][0],9).tolist())
    print('eight-step point / loss:',np.round(rows[-1][0],9).tolist(),round(rows[-1][2],9))
    a=step([0],[0],[1])[0][0];b=step([0],[0],[10])[0][0]
    print('fixed-epsilon scaling comparison:',round(a,9),round(b,9))
