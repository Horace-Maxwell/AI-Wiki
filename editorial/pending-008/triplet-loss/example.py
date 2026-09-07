import numpy as np


def objective(raw,margin=.2):
    raw=np.asarray(raw,dtype=float);norm=np.linalg.norm(raw,axis=1,keepdims=True)
    if raw.shape!=(3,2) or not np.isfinite(raw).all() or np.any(norm<1e-10) or not np.isfinite(margin) or margin<0:raise ValueError('Use three nonzero 2D vectors and a nonnegative margin.')
    z=raw/norm;a,p,n=z;positive=float(np.sum((a-p)**2));negative=float(np.sum((a-n)**2));hinge=positive-negative+margin
    if hinge>0:gz=np.array([2*(n-p),2*(p-a),2*(a-n)]);gradient=(gz-z*np.sum(gz*z,axis=1,keepdims=True))/norm
    else:gradient=np.zeros_like(raw)
    return max(0.,hinge),gradient,positive,negative


def semi_hard(positive,negatives,margin):
    values=np.asarray(negatives,dtype=float);eligible=np.flatnonzero((values>positive)&(values<positive+margin));return None if not len(eligible) else int(eligible[np.argmin(values[eligible])])


def initial():return np.array([[1.,0],[.8,.6],[.9,-.1]])


if __name__=='__main__':
    raw=initial();start=objective(raw)[0]
    for _ in range(30):raw-=.05*objective(raw)[1]
    loss,g,dp,dn=objective(raw);print('triplet loss before/after',round(start,9),round(loss,9),'positive / negative squared distance',round(dp,9),round(dn,9))
    print('semi-hard choice',semi_hard(.4,[.1,.5,.8,1.4],.5),'no eligible choice',semi_hard(.4,[.1,1.4],.5))
    best=np.array([[1.,0],[1,0],[-1,0]]);print('margin-five best-geometry loss',objective(best,5)[0],'unit-vector distance maximum',4)
