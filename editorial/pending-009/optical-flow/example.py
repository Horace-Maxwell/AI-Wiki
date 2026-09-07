import numpy as np

def local_flow_step(ix,iy,it,min_eigenvalue=1e-6,max_condition=1e6):
    fields=[np.asarray(x,dtype=float) for x in (ix,iy,it)]
    if fields[0].ndim!=2 or fields[0].size<2 or any(x.shape!=fields[0].shape or not np.isfinite(x).all() for x in fields):
        raise ValueError('need matching finite 2D derivative fields')
    if not np.isfinite(min_eigenvalue) or min_eigenvalue<=0 or not np.isfinite(max_condition) or max_condition<1:
        raise ValueError('invalid conditioning thresholds')
    a=np.column_stack((fields[0].ravel(),fields[1].ravel()))
    b=-fields[2].ravel()
    information=a.T@a
    if not np.isfinite(information).all():
        raise ValueError('rescale derivatives: information matrix overflowed')
    eigenvalues=np.linalg.eigvalsh(information)
    if eigenvalues[0]<min_eigenvalue or eigenvalues[-1]/eigenvalues[0]>max_condition:
        return None,eigenvalues
    flow=np.linalg.lstsq(a,b,rcond=None)[0]
    return flow,eigenvalues

if __name__=='__main__':
    y,x=np.mgrid[-2:3,-2:3].astype(float)
    ix,iy=2*x,2*y
    reference=np.array([.2,-.1])
    it=-(ix*reference[0]+iy*reference[1])
    flow,eigenvalues=local_flow_step(ix,iy,it)
    print('linearized flow:',flow.round(6).tolist())
    print('information eigenvalues:',eigenvalues.round(6).tolist())
    print('single edge rejected:',local_flow_step(np.ones((5,5)),np.zeros((5,5)),np.ones((5,5)))[0] is None)
