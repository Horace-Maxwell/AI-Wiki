import numpy as np

A=np.array([[1.,.4],[-.2,1.2]]);B=np.array([[.8,.1],[.3,1.]]);X=np.array([1.,-.5]);ALPHA=2.;PRIOR=.7


def energy_gradient(state):
    r,s=np.asarray(state[:2]),np.asarray(state[2:]);e0=X-A@r;e1=r-B@s;energy=.5*(e0@e0+ALPHA*(e1@e1)+PRIOR*(s@s));gradient=np.r_[-A.T@e0+ALPHA*e1,-ALPHA*B.T@e1+PRIOR*s]
    return float(energy),gradient,e0,e1


def precision():return np.block([[A.T@A+ALPHA*np.eye(2),-ALPHA*B],[-ALPHA*B.T,ALPHA*B.T@B+PRIOR*np.eye(2)]])


def infer(steps=400,rate=.05):
    z=np.zeros(4);trace=[]
    for _ in range(steps):energy,g,_,_=energy_gradient(z);trace.append(energy);z-=rate*g
    return z,trace


if __name__=='__main__':
    z,trace=infer();exact=np.linalg.solve(precision(),np.r_[A.T@X,[0.,0.]]);loss,g,e0,e1=energy_gradient(z);print('inferred lower / upper state',z[:2].round(9).tolist(),z[2:].round(9).tolist());print('energy before/after',trace[0],round(loss,9),'posterior-mode discrepancy',float(np.max(np.abs(z-exact))))
    print('bottom / top prediction errors',e0.round(9).tolist(),e1.round(9).tolist(),'safe fixed-step upper bound',round(float(2/np.linalg.eigvalsh(precision()).max()),9))
    print('weight gradients at fixed inferred state',(-np.outer(e0,z[:2])).round(9).tolist(),(-ALPHA*np.outer(e1,z[2:])).round(9).tolist())
