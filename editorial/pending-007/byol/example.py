import numpy as np

X1=np.array([[1.,.1],[.2,1],[-1,-.2],[-.1,-1]])
X2=np.array([[.8,-.1],[-.1,.9],[-.9,.1],[.1,-.8]])


def normalize(x):
    norm=np.linalg.norm(x,axis=1,keepdims=True)
    if np.any(norm<1e-10):raise ValueError('Nonzero vectors are required for this exact normalization.')
    return x/norm,norm


def objective(theta,target_weight):
    w=theta[:4].reshape(2,2);p=theta[4:].reshape(2,2);loss=0.;gw=np.zeros_like(w);gp=np.zeros_like(p)
    for x,target_input in ((X1,X2),(X2,X1)):
        h=x@w;prediction=h@p;pn,norm=normalize(prediction);tn,_=normalize(target_input@target_weight);dot=np.sum(pn*tn,axis=1,keepdims=True)
        loss+=float(np.mean(2-2*dot))/2;gradient=-(tn-pn*dot)/(len(x)*norm);gp+=h.T@gradient;gw+=x.T@gradient@p.T
    return loss,np.r_[gw.ravel(),gp.ravel()]


def initial():return np.r_[np.array([[1.,.2],[-.3,.7]]).ravel(),np.array([[.7,-.1],[.2,1.1]]).ravel()]


if __name__=='__main__':
    theta=initial();target=theta[:4].reshape(2,2).copy();start=objective(theta,target)[0]
    for _ in range(100):
        loss,gradient=objective(theta,target);theta-=.05*gradient;target=.9*target+.1*theta[:4].reshape(2,2)
    print('BYOL-style loss before/after',round(start,9),round(objective(theta,target)[0],9),'encoder / EMA lag',round(float(np.linalg.norm(theta[:4].reshape(2,2)-target)),9))
    embedding=X1@theta[:4].reshape(2,2);print('online feature variances',embedding.var(axis=0).round(9).tolist())
    constant=np.tile([[1.,0]],(4,1));unit,_=normalize(constant);print('constant matched representation loss',float(np.mean(2-2*np.sum(unit*unit,axis=1))))
