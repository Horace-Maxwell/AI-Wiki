import numpy as np

COV=np.array([[1.,.8],[.8,1.]])


def objective(weight,noise=.25):
    w=np.asarray(weight,dtype=float)
    if w.shape!=(2,2) or not np.isfinite(w).all() or not np.isfinite(noise) or noise<0:raise ValueError('Use a finite 2x2 map and nonnegative isotropic noise variance.')
    residual=w-np.eye(2);loss=.5*np.trace(residual@COV@residual.T+noise*w@w.T)
    return float(loss),w@(COV+noise*np.eye(2))-COV


def optimum(noise=.25):return np.linalg.solve(COV+noise*np.eye(2),COV).T


def train(noise=.25):
    w=np.eye(2)
    for _ in range(200):w-=.2*objective(w,noise)[1]
    return w


if __name__ == '__main__':
    w=train();ref=optimum();print('trained denoising map',w.round(9).tolist(),'closed-form discrepancy',float(np.max(np.abs(w-ref))))
    print('identity / denoising expected half-MSE',objective(np.eye(2))[0],round(objective(w)[0],9))
    eigen=np.linalg.eigvalsh(COV);print('signal eigenvalues',eigen.round(9).tolist(),'shrinkage',(eigen/(eigen+.25)).round(9).tolist())
    print('corrupted input (1,0) reconstruction',(w@np.array([1.,0])).round(9).tolist(),'zero-noise optimum',optimum(0).round(9).tolist())
