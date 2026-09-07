import numpy as np

X=np.array([[1.,.3],[1,-.3],[-1,.4],[-1,-.4]])
POS=[(0,1),(2,3)];NEG=[(0,2),(1,3)]


def objective(weight,positive=POS,negative=NEG):
    w=np.asarray(weight,dtype=float)
    if w.shape!=(2,2) or not np.isfinite(w).all():raise ValueError('Use a finite 2x2 encoder.')
    z=X@w;grad_z=np.zeros_like(z);loss=0.
    for pairs,is_positive in ((positive,True),(negative,False)):
        for i,j in pairs:
            delta=z[i]-z[j];distance2=float(delta@delta)
            if is_positive:value=distance2;derivative=1.
            else:value=float(np.logaddexp(0,1-distance2));derivative=-float(np.exp(-np.logaddexp(0,distance2-1)))
            loss+=value;g=2*derivative*delta;grad_z[i]+=g;grad_z[j]-=g
    count=len(positive)+len(negative)
    if not count:raise ValueError('At least one declared pair is required.')
    return loss/count+.005*np.sum(w*w),X.T@grad_z/count+.01*w,z


if __name__=='__main__':
    w=np.diag([.5,1.]);start=objective(w)[0]
    for _ in range(500):w-=.05*objective(w)[1]
    loss,g,z=objective(w);print('loss before/after',round(start,9),round(loss,9),'encoder',w.round(9).tolist());print('positive squared distances',[round(float(np.sum((z[i]-z[j])**2)),9) for i,j in POS]);print('negative squared distances',[round(float(np.sum((z[i]-z[j])**2)),9) for i,j in NEG])
    zero=np.zeros((2,2));loss,g,z=objective(zero);print('collapsed loss',round(loss,9),'collapsed gradient norm',round(float(np.linalg.norm(g)),12))
