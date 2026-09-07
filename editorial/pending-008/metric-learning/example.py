import numpy as np

X=np.array([[-1.,-4],[-1,4],[1,-3],[1,3]]);Y=np.array([0,0,1,1]);TARGET=np.array([1,0,3,2])


def objective(metric):
    m=np.asarray(metric,dtype=float);loss=.01*np.trace(m);gradient=.01*np.eye(2);active=0
    for i,j in enumerate(TARGET):
        difference=X[i]-X[j];positive=np.outer(difference,difference);loss+=.5*np.sum(m*positive)/4;gradient+=.5*positive/4
        for k in np.flatnonzero(Y!=Y[i]):
            delta=X[i]-X[k];constraint=positive-np.outer(delta,delta);hinge=1+np.sum(m*constraint)
            if hinge>0:loss+=.5*hinge/4;gradient+=.5*constraint/4;active+=1
    return float(loss),gradient,active


def project_psd(matrix):
    symmetric=(matrix+matrix.T)/2;values,vectors=np.linalg.eigh(symmetric);return (vectors*np.maximum(values,0))@vectors.T


def nearest(metric):
    delta=X[:,None,:]-X[None,:,:];distance=np.einsum('ijd,df,ijf->ij',delta,metric,delta);np.fill_diagonal(distance,np.inf);ids=distance.argmin(axis=1);return ids,float(np.mean(Y[ids]==Y))


def train():
    m=np.eye(2);start=objective(m)[0]
    for _ in range(1500):m=project_psd(m-.01*objective(m)[1])
    return m,start,objective(m)[0]


if __name__=='__main__':
    m,start,end=train();print('metric',m.round(9).tolist(),'eigenvalues',np.linalg.eigvalsh(m).round(9).tolist(),'objective',round(start,9),round(end,9));print('training-table nearest nonself neighbors and accuracy',nearest(np.eye(2)),nearest(m))
    print('distinct points with zero learned distance',round(float((X[0]-X[1])@m@(X[0]-X[1])),9))
    print('feasible comparison objective',objective(np.diag([.25,0.]))[0],'fixed-budget run is not globally optimal')
