import numpy as np

X1=np.array([[1.,.1],[.2,1],[-1,-.2],[-.1,-1]])
X2=np.array([[.8,-.1],[-.1,.9],[-.9,.1],[.1,-.8]])


def cosine_loss(a,b):
    na=np.linalg.norm(a,axis=1,keepdims=True);nb=np.linalg.norm(b,axis=1,keepdims=True)
    if np.any(na<1e-10) or np.any(nb<1e-10):raise ValueError('Nonzero representations are required.')
    ua=a/na;ub=b/nb;dot=np.sum(ua*ub,axis=1,keepdims=True);n=len(a)
    return -float(dot.mean()),-(ub-ua*dot)/(n*na),-(ua-ub*dot)/(n*nb)


def objective(theta,stop=True,frozen=None):
    w=theta[:4].reshape(2,2);p=theta[4:].reshape(2,2);z1=X1@w;z2=X2@w;targets=(z1,z2) if frozen is None else frozen;loss=0.;gw=np.zeros_like(w);gp=np.zeros_like(p)
    for x,z,target_input,target in ((X1,z1,X2,targets[1]),(X2,z2,X1,targets[0])):
        value,gpred,gtarget=cosine_loss(z@p,target);loss+=value/2;gw+=x.T@gpred@p.T/2;gp+=z.T@gpred/2
        if not stop and frozen is None:gw+=target_input.T@gtarget/2
    return loss,np.r_[gw.ravel(),gp.ravel()]


def initial():return np.r_[np.array([[1.,.2],[-.3,.7]]).ravel(),np.array([[.7,-.1],[.2,1.1]]).ravel()]


if __name__=='__main__':
    t=initial();ls,gs=objective(t);lf,gf=objective(t,False);print('same stop/full loss',round(ls,9),round(lf,9),'gradient difference',round(float(np.linalg.norm(gs-gf)),9))
    for _ in range(100):t-=.05*objective(t)[1]
    print('stop-gradient training loss',round(objective(t)[0],9),'feature variances',(X1@t[:4].reshape(2,2)).var(axis=0).round(9).tolist())
    constant=np.tile([[1.,0]],(4,1));print('matched constant negative cosine loss',cosine_loss(constant,constant)[0])
