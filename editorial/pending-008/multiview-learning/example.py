import numpy as np


def inverse_root(matrix):
    values,vectors=np.linalg.eigh(matrix)
    if np.any(values<=0):raise ValueError('Whitening requires positive eigenvalues.')
    return (vectors/np.sqrt(values))@vectors.T


def fit_cca(x,y,ridge=.01):
    if len(x)!=len(y) or len(x)<2 or ridge<0:raise ValueError('Use matched views, at least two pairs and nonnegative ridge.')
    mx,my=x.mean(axis=0),y.mean(axis=0);a,b=x-mx,y-my;xx=a.T@a/(len(x)-1)+ridge*np.eye(x.shape[1]);yy=b.T@b/(len(y)-1)+ridge*np.eye(y.shape[1]);xy=a.T@b/(len(x)-1);wx,wy=inverse_root(xx),inverse_root(yy);u,s,vt=np.linalg.svd(wx@xy@wy);return mx,my,wx@u[:,0],wy@vt.T[:,0],s


def data():
    factors=np.array([[(-1.)**((i>>j)&1) for j in range(5)] for i in range(32)]);s,e1,e2,e3,e4=factors.T;return np.c_[s+.2*e1,4*e2],np.c_[-2*s+.3*e3,5*e4]


def correlation(a,b):return float(np.corrcoef(a,b)[0,1])


if __name__=='__main__':
    x,y=data();mx,my,a,b,s=fit_cca(x,y);print('regularized canonical singular values',s.round(9).tolist(),'projected sample correlation',round(correlation((x-mx)@a,(y-my)@b),9))
    vx=np.linalg.eigh(np.cov(x,rowvar=False))[1][:,-1];vy=np.linalg.eigh(np.cov(y,rowvar=False))[1][:,-1];print('separate first-PCA score correlation',correlation(x@vx,y@vy))
    f=np.random.default_rng(31).normal(size=(1000,5));s,e1,e2,e3,e4=f.T;xt=np.c_[s+.2*e1,4*e2];yt=np.c_[-2*s+.3*e3,5*e4];print('held-out synthetic correlation',round(correlation((xt-mx)@a,(yt-my)@b),9))
    perm=np.random.default_rng(11).permutation(len(y));mp=fit_cca(x,y[perm]);print('mismatched-pair fitted singular values',mp[-1].round(9).tolist())
