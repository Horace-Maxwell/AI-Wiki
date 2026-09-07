import numpy as np

X=np.c_[np.array([-2.,-1,1,2]),np.array([-2.1,-.8,.8,2.1])];Y=X[:,0].copy();TEST=np.c_[Y,-Y]


def perturbations(variances):
    v=np.asarray(variances,dtype=float)
    if v.shape!=(2,) or np.any(v<0) or not np.isfinite(v).all():raise ValueError('Use two finite nonnegative perturbation variances.')
    return np.array([[np.sqrt(2*v[0]),0],[-np.sqrt(2*v[0]),0],[0,np.sqrt(2*v[1])],[0,-np.sqrt(2*v[1])]])


def consistency(w,variances):
    noise=perturbations(variances);d=noise[:,None,:]-noise[None,:,:];error=d@w;return .5*float(np.mean(error**2)),np.mean(error[:,:,None]*d,axis=(0,1))


def objective(w,variances,strength=1.,ridge=.1):
    residual=X@w-Y;c,g=consistency(w,variances);return .5*np.mean(residual**2)+ridge*(w@w)/2+strength*c,X.T@residual/len(X)+ridge*w+strength*g


def solve(variances,strength=1.,ridge=.1):return np.linalg.solve(X.T@X/len(X)+ridge*np.eye(2)+2*strength*np.diag(variances),X.T@Y/len(X))


if __name__=='__main__':
    for name,variances,strength in [('supervised ridge',[0.,0.],0.),('perturb nuisance',[.01,1.],1.),('perturb useful coordinate',[1.,.01],1.)]:
        w=solve(variances,strength);print(name,'weights',w.round(9).tolist(),'training MSE',round(float(np.mean((X@w-Y)**2)),9),'shifted test MSE',round(float(np.mean((TEST@w-Y)**2)),9))
    w=np.array([.3,-.7]);v=np.array([.2,.8]);loss,g=consistency(w,v);print('enumerated consistency / covariance formula',loss,float(w@np.diag(v)@w),'gradient',g.round(9).tolist())
