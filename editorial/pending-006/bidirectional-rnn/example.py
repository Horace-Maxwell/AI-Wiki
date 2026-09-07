import numpy as np


def birnn(sequence,forward=(.5,.25,0),backward=(-.4,.5,.1)):
    x=np.array(sequence,dtype=np.float64,copy=True)
    weights=np.array([forward,backward],dtype=np.float64)
    if x.ndim!=1 or not 1<=len(x)<=32:raise ValueError('one to 32 scalar inputs required')
    if weights.shape!=(2,3):raise ValueError('each direction needs input weight, recurrent weight, bias')
    if not np.isfinite(x).all() or not np.isfinite(weights).all():raise ValueError('finite inputs and weights required')
    if np.any(np.abs(x)>8) or np.any(np.abs(weights)>8):raise ValueError('magnitude limit is 8')
    n=len(x);states=np.zeros((n,2));jac=np.zeros((n,2,n))
    for direction,order in enumerate((range(n),range(n-1,-1,-1))):
        a,r,b=weights[direction];h=0.;sensitivity=np.zeros(n)
        for t in order:
            h=float(np.tanh(a*x[t]+r*h+b))
            sensitivity=r*sensitivity
            sensitivity[t]+=a
            sensitivity*=1-h*h
            states[t,direction]=h
            jac[t,direction]=sensitivity
    endpoints=np.array([states[-1,0],states[0,1]])
    return states,endpoints,jac


if __name__=='__main__':
    x=[1,0,-1,2];states,endpoints,jac=birnn(x)
    changed,_,_=birnn([1,0,-1,3])
    print('aligned states:',np.round(states,9).tolist())
    print('whole-sequence endpoints:',np.round(endpoints,9).tolist())
    print('last aligned row:',np.round(states[-1],9).tolist())
    print('change in first row from future input:',np.round(changed[0]-states[0],9).tolist())
    print('first-row input Jacobian:',np.round(jac[0],9).tolist())
