import numpy as np


def diagnostics(features):
    z=np.asarray(features,dtype=float)
    if z.ndim!=2 or len(z)<2 or not np.isfinite(z).all():raise ValueError('Use a finite matrix with at least two examples.')
    centered=z-z.mean(axis=0);cov=centered.T@centered/(len(z)-1);values=np.maximum(np.linalg.eigvalsh(cov),0)[::-1];total=values.sum();participation=0. if total==0 else float(total**2/(values@values))
    return {'variances':np.diag(cov),'eigenvalues':values,'participation':participation,'numerical_rank':int(np.linalg.matrix_rank(centered))}


def views():
    signs=np.array([[(-1.)**((i>>j)&1) for j in range(3)] for i in range(8)]);return signs,signs+signs@np.diag([.3,.6,1.])


def objective(w):
    a,b=views();difference=(a-b)@w;return .5*np.sum(difference**2)/len(a),(a-b).T@difference/len(a)


def train(steps=1000):
    w=np.eye(3);start=objective(w)[0]
    for _ in range(steps):w-=.1*objective(w)[1]
    return w,start,objective(w)[0]


if __name__=='__main__':
    a,b=views();cases={'full':a,'constant':np.ones_like(a),'one-factor':a[:,0,None]*np.array([1.,2.,-1.]),'anisotropic':a*np.array([1.,1e-4,1e-8])}
    for name,z in cases.items():
        d=diagnostics(z);print(name,'variances',d['variances'].tolist(),'participation',round(d['participation'],9),'centered numerical rank',d['numerical_rank'])
    w,start,end=train();print('alignment-only loss',start,end,'encoder diagonal',np.diag(w).tolist(),'final feature variance sum',float(diagnostics(a@w)['variances'].sum()))
