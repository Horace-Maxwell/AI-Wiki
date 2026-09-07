import numpy as np


def data():return np.array([[-2.,-2],[-1,-1],[1,1],[2,2],[-.2,.2],[.2,-.2]])


def loss_grad(x,encoder,decoder):
    x,a,b=[np.asarray(v,dtype=float) for v in (x,encoder,decoder)]
    if x.ndim!=2 or len(x)==0 or a.shape!=(x.shape[1],) or b.shape!=a.shape or not all(np.isfinite(v).all() for v in (x,a,b)):raise ValueError('Use finite rows and matching rank-one encoder/decoder vectors.')
    z=x@a;error=np.outer(z,b)-x;loss=float(np.sum(error**2)/(2*len(x)))
    return loss,x.T@(error@b)/len(x),error.T@z/len(x)


def train(steps=1200):
    x=data();a=np.array([.4,.1]);b=np.array([.2,.3]);start=loss_grad(x,a,b)[0]
    for _ in range(steps):loss,ga,gb=loss_grad(x,a,b);a-=.1*ga;b-=.1*gb
    return a,b,start,loss_grad(x,a,b)[0]


if __name__ == '__main__':
    x=data();a,b,start,end=train();_,singular,vt=np.linalg.svd(x,full_matrices=False);optimal=singular[1]**2/(2*len(x));print('training loss',round(start,9),round(end,9),'PCA lower bound',round(float(optimal),9));print('encoder / decoder',a.round(9).tolist(),b.round(9).tolist())
    original=np.outer(x@a,b);changed=np.outer(x@(10*a),b/10);print('latent scale ratio',10,'reconstruction discrepancy',float(np.max(np.abs(original-changed))))
    held=np.array([[1.,-1]]);error=np.linalg.norm(np.outer(held@a,b)-held)**2;print('unseen orthogonal point squared error',round(float(error),9),'identity-map training loss',0.)
