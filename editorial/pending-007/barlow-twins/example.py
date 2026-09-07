import numpy as np


def standardize(x,epsilon=1e-8):
    centered=x-x.mean(axis=0);std=np.sqrt(np.mean(centered**2,axis=0)+epsilon);return centered/std,std


def loss_gradient(a,b,weight=.1):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.ndim!=2 or a.shape!=b.shape or len(a)<2 or not np.isfinite(a).all() or not np.isfinite(b).all() or weight<0:raise ValueError('Use matching finite view matrices and nonnegative off-diagonal weight.')
    za,sa=standardize(a);zb,sb=standardize(b);n=len(a);corr=za.T@zb/n;error=corr-np.eye(corr.shape[0]);scale=np.full_like(corr,weight);np.fill_diagonal(scale,1);loss=float(np.sum(scale*error**2));gc=2*scale*error;ga=zb@gc.T/n;gb=za@gc/n
    ga=(ga-ga.mean(axis=0)-za*np.mean(ga*za,axis=0))/sa;gb=(gb-gb.mean(axis=0)-zb*np.mean(gb*zb,axis=0))/sb
    return loss,ga,gb,corr


def views():
    a=np.array([[1.,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])
    return a,a*np.array([2.,1.,.5])+[.1,0,.3]


if __name__=='__main__':
    a,b=views();w=np.array([[1.,.3,0],[.1,1,.2],[.3,-.1,1]]);start=loss_gradient(a@w,b@w)[0]
    for _ in range(400):
        loss,ga,gb,c=loss_gradient(a@w,b@w);w-=.1*(a.T@ga+b.T@gb)
    end,ga,gb,c=loss_gradient(a@w,b@w);print('redundancy loss before/after',round(start,9),round(end,9),'cross-correlation',c.round(6).tolist())
    constant=np.ones((4,3));loss,ga,gb,c=loss_gradient(constant,constant);print('constant loss',loss,'gradient norms',float(np.linalg.norm(ga)),float(np.linalg.norm(gb)))
    small=np.array([[1.,2,3],[-1,-2,-3]]);loss,ga,gb,c=loss_gradient(small,small);print('two-row three-feature correlation rank',np.linalg.matrix_rank(c),'loss',round(loss,9))
