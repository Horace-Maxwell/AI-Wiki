import numpy as np

STATES=np.array([[-1.,-1],[-1,1],[1,-1],[1,1]])
TARGET=np.array([.4,.1,.1,.4])


def initial():return np.array([.7,-.4,.3,.6,.2,-.3,.5,-.7,.1])


def energy_jac(theta):
    t=np.asarray(theta,dtype=float)
    if t.shape!=(9,) or not np.isfinite(t).all():raise ValueError('Use nine finite neural energy parameters.')
    w=t[:4].reshape(2,2);b=t[4:6];v=t[6:8];hidden=np.tanh(STATES@w+b);energy=hidden@v+t[8];slope=(1-hidden**2)*v
    jac=np.concatenate([(STATES[:,:,None]*slope[:,None,:]).reshape(4,4),slope,hidden,np.ones((4,1))],axis=1)
    return energy,jac


def loss_grad(theta,target=TARGET):
    q=np.asarray(target,dtype=float)
    if q.shape!=(4,) or np.any(q<0) or not np.isclose(q.sum(),1):raise ValueError('Target must be a probability over the four states.')
    e,jac=energy_jac(theta);logits=-e;shift=float(logits.max());logz=shift+np.log(np.exp(logits-shift).sum());p=np.exp(logits-logz)
    return float(q@e+logz),(q-p)@jac,p


def train(steps=1200):
    t=initial();start=loss_grad(t)[0]
    for _ in range(steps):loss,g,p=loss_grad(t);t-=.1*g
    return t,start,loss_grad(t)


if __name__ == '__main__':
    t,start,(end,g,p)=train();print('NLL before/after',round(start,9),round(end,9),'target entropy',round(float(-TARGET@np.log(TARGET)),9));print('probabilities',p.round(9).tolist(),'target',TARGET.tolist())
    shifted=t.copy();shifted[-1]-=100;print('constant energy shift probability error',float(np.max(np.abs(loss_grad(shifted)[2]-p))),'offset gradient',round(float(g[-1]),12))
    e,_=energy_jac(t);se,_=energy_jac(shifted);print('data-only energy decreases',round(float(TARGET@e),9),round(float(TARGET@se),9),'NLL unchanged',round(loss_grad(shifted)[0]-end,12))
