"""Original small calibrated SfM from supplied correspondences.

Eight-point initialization, nonminimal pose DLT, Huber bundle adjustment and
point-block Schur elimination. Not a COLMAP implementation or image frontend.
"""
import json
import numpy as np


def finite(x,shape=None):
    a=np.asarray(x,dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape!=shape):
        raise ValueError('Finite values with the stated shape required')
    return a


def intrinsics(value):
    k=finite(value,(3,3))
    if k[0,0]<=0 or k[1,1]<=0 or not np.allclose(k[2],[0,0,1],atol=1e-12,rtol=0) or abs(k[1,0])>1e-12:
        raise ValueError('Positive focal lengths and standard upper-triangular pinhole K required')
    return k


def skew(v):
    x,y,z=finite(v,(3,))
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])


def rotation(w):
    w=finite(w,(3,));angle=np.linalg.norm(w);a=skew(w)
    if angle<1e-8:return np.eye(3)+a+.5*a@a
    return np.eye(3)+np.sin(angle)/angle*a+(1-np.cos(angle))/angle**2*(a@a)


def project(points,r,t,k):
    x=finite(points);r=finite(r,(3,3));t=finite(t,(3,));k=intrinsics(k)
    if x.ndim!=2 or x.shape[1]!=3:raise ValueError('N by 3 points required')
    camera=x@r.T+t
    if np.any(camera[:,2]<=1e-8):raise ValueError('Point behind or too close to camera')
    q=camera@k.T
    return q[:,:2]/q[:,2,None]


def normalize_pixels(p,k):
    p=finite(p);k=intrinsics(k)
    if p.ndim!=2 or p.shape[1]!=2:raise ValueError('N by 2 pixels required')
    q=np.linalg.solve(k,np.c_[p,np.ones(len(p))].T).T
    return q[:,:2]/q[:,2,None]


def center_scale(p):
    center=p.mean(axis=0);distance=np.linalg.norm(p-center,axis=1).mean()
    if distance<1e-12:raise ValueError('Coincident image points')
    scale=np.sqrt(2)/distance
    transform=np.array([[scale,0,-scale*center[0]],[0,scale,-scale*center[1]],[0,0,1]])
    return (p-center)*scale,transform


def essential(left,right):
    """Normalized eight-point fit, then project to the essential-matrix manifold."""
    a=finite(left);b=finite(right,a.shape)
    if a.ndim!=2 or a.shape[1]!=2 or len(a)<8:raise ValueError('At least eight normalized correspondences required')
    a,ta=center_scale(a);b,tb=center_scale(b);x,y=a.T;u,v=b.T
    design=np.c_[u*x,u*y,u,v*x,v*y,v,x,y,np.ones(len(a))]
    _,s,vh=np.linalg.svd(design)
    if s[7]<1e-10*s[0]:raise ValueError('Degenerate eight-point configuration')
    estimate=tb.T@vh[-1].reshape(3,3)@ta
    u,s,vh=np.linalg.svd(estimate);scale=(s[0]+s[1])/2
    result=u@np.diag([scale,scale,0])@vh
    return result/np.linalg.norm(result)


def sampson(left,right,e):
    left=finite(left);right=finite(right,left.shape);e=finite(e,(3,3))
    if left.ndim!=2 or left.shape[1]!=2:raise ValueError('Matching N by 2 coordinates required')
    a=np.c_[left,np.ones(len(left))];b=np.c_[right,np.ones(len(right))]
    ea=a@e.T;eb=b@e;residual=np.sum(b*ea,axis=1)
    denom=np.sum(ea[:,:2]**2+eb[:,:2]**2,axis=1)
    return np.divide(residual**2,denom,out=np.full(len(a),np.inf),where=denom>1e-20)


def ransac_essential(left,right,threshold=.003,trials=300,seed=9):
    """Fixed trial budget, normalized-coordinate Sampson distance; no confidence guarantee."""
    a=finite(left);b=finite(right,a.shape)
    if a.ndim!=2 or a.shape[1]!=2 or len(a)<8 or threshold<=0 or not np.isfinite(threshold) or type(trials) is not int or trials<1:
        raise ValueError('Valid points, threshold and trial count required')
    rng=np.random.default_rng(seed);best=None;best_score=(-1,-np.inf)
    def score(e):
        errors=sampson(a,b,e);mask=errors<threshold**2
        return (int(mask.sum()),-float(np.median(errors[mask])) if mask.any() else -np.inf),mask
    for _ in range(trials):
        ids=rng.choice(len(a),8,replace=False)
        try:e=essential(a[ids],b[ids])
        except (ValueError,np.linalg.LinAlgError):continue
        value,mask=score(e)
        if value>best_score:best_score=value;best=(e,mask)
    if best is None or best_score[0]<8:raise ValueError('No supported essential matrix')
    e,mask=best
    try:refined=essential(a[mask],b[mask])
    except (ValueError,np.linalg.LinAlgError):return e,mask
    value,new_mask=score(refined)
    return (refined,new_mask) if value>=best_score else (e,mask)


def triangulate(a,b,r,t):
    pl=np.c_[np.eye(3),np.zeros(3)];pr=np.c_[r,t]
    design=np.array([a[0]*pl[2]-pl[0],a[1]*pl[2]-pl[1],b[0]*pr[2]-pr[0],b[1]*pr[2]-pr[1]])
    _,s,vh=np.linalg.svd(design)
    if s[-2]<1e-12*max(s[0],1) or abs(vh[-1,3])<1e-12:raise ValueError('Degenerate triangulation')
    x=vh[-1,:3]/vh[-1,3]
    if x[2]<=0 or (r@x+t)[2]<=0:raise ValueError('Negative triangulated depth')
    return x


def recover_pose(left,right,e,min_angle=.2):
    """Cheirality choice among four poses; min median parallax is in degrees."""
    u,_,vh=np.linalg.svd(e)
    if np.linalg.det(u)<0:u[:,-1]*=-1
    if np.linalg.det(vh)<0:vh[-1]*=-1
    w=np.array([[0,-1,0],[1,0,0],[0,0,1]])
    best=None
    for r in [u@w@vh,u@w.T@vh]:
        for t in [u[:,2],-u[:,2]]:
            points=[];ids=[];angles=[];center=-r.T@t
            for i,(a,b) in enumerate(zip(left,right)):
                try:x=triangulate(a,b,r,t)
                except (ValueError,np.linalg.LinAlgError):continue
                v=x-center;cosine=np.dot(x,v)/(np.linalg.norm(x)*np.linalg.norm(v))
                angles.append(np.degrees(np.arccos(np.clip(cosine,-1,1))));points.append(x);ids.append(i)
            if best is None or len(ids)>len(best[3]):best=(r,t,np.array(points),np.array(ids,dtype=int),angles)
    r,t,points,ids,angles=best
    if len(ids)<8 or np.median(angles)<min_angle:raise ValueError('Insufficient positive depth or parallax')
    return r,t,points,ids


def pose_dlt(points,pixels,k):
    """Nonminimal calibrated pose DLT; requires at least six nondegenerate 3D points."""
    x=finite(points);p=normalize_pixels(pixels,k)
    if x.shape!=(len(p),3) or len(x)<6:raise ValueError('At least six 3D-2D correspondences required')
    rows=[]
    for point,(u,v) in zip(np.c_[x,np.ones(len(x))],p):
        rows.extend([np.r_[point,np.zeros(4),-u*point],np.r_[np.zeros(4),point,-v*point]])
    _,s,vh=np.linalg.svd(rows)
    if s[10]<1e-10*s[0]:raise ValueError('Degenerate pose DLT configuration')
    matrix=vh[-1].reshape(3,4)
    if np.linalg.det(matrix[:,:3])<0:matrix=-matrix
    u,s,vh=np.linalg.svd(matrix[:,:3]);r=u@np.diag([1,1,np.linalg.det(u@vh)])@vh;t=matrix[:,3]/s.mean()
    if np.median((x@r.T+t)[:,2])<=0:raise ValueError('Pose faces away from points')
    return r,t


def residual_jacobian(rotations,translations,points,observations,k):
    """Pixel residual/Jacobian for left pose retraction; first camera is fixed."""
    r=finite(rotations);t=finite(translations);x=finite(points);o=np.asarray(observations,dtype=float);k=intrinsics(k)
    if r.ndim!=3 or r.shape[1:]!=(3,3) or len(r)<2 or t.shape!=(len(r),3) or x.ndim!=2 or x.shape[1]!=3 or o.shape!=(len(r),len(x),2):
        raise ValueError('Compatible cameras, observations and points required')
    valid=np.isfinite(o).all(axis=2);missing=np.isnan(o).all(axis=2)
    if not np.all(valid|missing) or np.any(valid.sum(axis=0)<2) or np.any(valid.sum(axis=1)<3):
        raise ValueError('Missing observations use two NaNs; each point needs two views and each view three points')
    adjacency=valid.astype(int)@valid.astype(int).T>0;reachable={0}
    while True:
        grown=reachable|{j for i in reachable for j in range(len(r)) if adjacency[i,j]}
        if grown==reachable:break
        reachable=grown
    if len(reachable)!=len(r):raise ValueError('Disconnected view graph has independent gauges')
    if not np.allclose(r[0],np.eye(3)) or not np.allclose(t[0],0):raise ValueError('Gauge requires first camera [I|0]')
    if not np.allclose(r@r.transpose(0,2,1),np.eye(3)) or not np.allclose(np.linalg.det(r),1):raise ValueError('Proper rotations required')
    nc=6*(len(r)-1);j=np.zeros((2*int(valid.sum())+1,nc+3*len(x)));residual=np.empty(len(j));row=0
    for camera in range(len(r)):
        for point in range(len(x)):
            if not valid[camera,point]:continue
            q=r[camera]@x[point]+t[camera]
            if q[2]<=1e-8:raise ValueError('Bundle point behind camera')
            h=k@q;uv=h[:2]/h[2];projector=(k[:2]*h[2]-h[:2,None]*k[2])/h[2]**2
            residual[row:row+2]=uv-o[camera,point]
            if camera:j[row:row+2,6*(camera-1):6*camera]=projector@np.c_[-skew(q),np.eye(3)]
            j[row:row+2,nc+3*point:nc+3*point+3]=projector@r[camera]
            row+=2
    length=np.linalg.norm(t[1])
    if length<1e-12:raise ValueError('Second camera cannot share first center')
    residual[-1]=100*(length-1);j[-1,3:6]=100*t[1]/length
    return residual,j


def huber_system(residual,jacobian,delta=2.):
    if not np.isfinite(delta) or delta<=0:raise ValueError('Positive Huber threshold required')
    norms=np.linalg.norm(residual[:-1].reshape(-1,2),axis=1)
    weights=np.minimum(1,delta/np.maximum(norms,1e-30));weights=np.r_[np.repeat(weights,2),1.]
    loss=np.where(norms<=delta,.5*norms**2,delta*(norms-.5*delta)).sum()+.5*residual[-1]**2
    root=np.sqrt(weights);return float(loss),root*residual,root[:,None]*jacobian


def schur_step(h,g,n_camera):
    """Eliminate independent 3x3 point blocks; compare against a dense solve in tests."""
    n=len(g)-n_camera
    if h.shape!=(len(g),len(g)) or n_camera<1 or n%3:raise ValueError('Camera and 3D point blocks required')
    s=h[:n_camera,:n_camera].copy();rhs=-g[:n_camera].copy();blocks=[]
    for start in range(n_camera,len(g),3):
        sl=slice(start,start+3);v=h[sl,sl];w=h[:n_camera,sl]
        cross=h[sl,n_camera:].copy();cross[:,start-n_camera:start-n_camera+3]=0
        if not np.allclose(cross,0,atol=1e-12):raise ValueError('Point block must be independent')
        inverse_cross=np.linalg.solve(v,w.T);inverse_gradient=np.linalg.solve(v,g[sl])
        s-=w@inverse_cross;rhs+=w@inverse_gradient;blocks.append((sl,inverse_cross,inverse_gradient))
    dc=np.linalg.solve(s,rhs);step=np.empty_like(g);step[:n_camera]=dc
    for sl,cross,gradient in blocks:step[sl]=-gradient-cross@dc
    return step


def retract(rotations,translations,points,step,normalize=False):
    r=rotations.copy();t=translations.copy();x=points.copy();nc=6*(len(r)-1)
    for camera in range(1,len(r)):
        d=step[6*(camera-1):6*camera];a=rotation(d[:3]);r[camera]=a@r[camera];t[camera]=a@t[camera]+d[3:]
    x+=step[nc:].reshape(x.shape)
    if normalize:
        scale=np.linalg.norm(t[1])
        if scale<1e-12:raise ValueError('Collapsed baseline')
        x/=scale;t/=scale
    return r,t,x


def bundle_adjust(rotations,translations,points,observations,k,iterations=35,delta=2.):
    """Huber IRLS/LM with [I|0] fixed and arbitrary second-baseline length one."""
    if type(iterations) is not int or iterations<1:raise ValueError('Positive integer iteration budget required')
    r=rotations.copy();t=translations.copy();x=points.copy();nc=6*(len(r)-1);damping=1e-3;history=[]
    for _ in range(iterations):
        residual,j=residual_jacobian(r,t,x,observations,k);loss,weighted,jw=huber_system(residual,j,delta)
        h=jw.T@jw;g=jw.T@weighted;regularized=h+damping*np.diag(np.maximum(np.diag(h),1e-6))
        step=schur_step(regularized,g,nc)
        try:
            candidate=retract(r,t,x,step,normalize=True);rr,jj=residual_jacobian(*candidate,observations,k);new=huber_system(rr,jj,delta)[0]
        except (ValueError,np.linalg.LinAlgError):new=np.inf
        if new<loss:
            r,t,x=candidate;history.append(new);damping=max(damping/3,1e-9)
            if np.linalg.norm(step)<1e-9:break
        else:damping=min(damping*10,1e12)
    return r,t,x,history


def feature_tracks(matches):
    """Greedy union of supplied observation IDs; reject a repeated image in a track."""
    parent={};images={};rejected=[]
    def find(a):
        if parent[a]!=a:parent[a]=find(parent[a])
        return parent[a]
    for first,second in matches:
        a,b=tuple(first),tuple(second)
        for obs in [a,b]:
            if len(obs)!=2 or any(type(v) is not int or v<0 for v in obs):raise ValueError('Nonnegative integer image/keypoint IDs required')
            if obs not in parent:parent[obs]=obs;images[obs]={obs[0]}
        ra,rb=find(a),find(b)
        if ra==rb:continue
        if images[ra]&images[rb]:rejected.append((a,b));continue
        parent[rb]=ra;images[ra]|=images[rb]
    groups={}
    for obs in parent:groups.setdefault(find(obs),[]).append(obs)
    return sorted([sorted(g) for g in groups.values()]),rejected


def synthetic_scene(noise=.2,seed=41):
    rng=np.random.default_rng(seed);points=rng.uniform([-1,-.7,4],[1,.7,7],size=(24,3))
    rotations=np.array([np.eye(3),rotation([.015,.07,-.01]),rotation([-.025,-.06,.02])])
    centers=np.array([[0.,0,0],[.8,.05,.02],[-.65,.12,.1]])
    translations=-np.einsum('nij,nj->ni',rotations,centers);k=np.array([[700.,0,320],[0,700,240],[0,0,1.]])
    clean=np.array([project(points,r,t,k) for r,t in zip(rotations,translations)])
    observed=clean+rng.normal(0,noise,clean.shape)
    return rotations,translations,points,observed,k


def demo():
    _,_,_,observed,k=synthetic_scene();corrupt=observed.copy();corrupt[1,:4]=corrupt[1,[7,11,15,19]];corrupt[2,4:7]=np.nan
    left=normalize_pixels(corrupt[0],k);right=normalize_pixels(corrupt[1],k)
    e,inlier=ransac_essential(left,right,threshold=2/700)
    r1,t1,points,valid=recover_pose(left[inlier],right[inlier],e)
    ids=np.flatnonzero(inlier)[valid];seen=np.isfinite(corrupt[2,ids]).all(axis=1);r2,t2=pose_dlt(points[seen],corrupt[2,ids][seen],k)
    rotations=np.array([np.eye(3),r1,r2]);translations=np.array([np.zeros(3),t1,t2]);measurements=corrupt[:,ids]
    before,j=residual_jacobian(rotations,translations,points,measurements,k)
    _,weighted,jw=huber_system(before,j);h=jw.T@jw+.01*np.eye(j.shape[1]);g=jw.T@weighted
    dense=-np.linalg.solve(h,g);reduced=schur_step(h,g,12)
    refined_r,refined_t,refined_x,history=bundle_adjust(rotations,translations,points,measurements,k)
    after,_=residual_jacobian(refined_r,refined_t,refined_x,measurements,k)
    groups,rejected=feature_tracks([((0,0),(1,2)),((1,2),(2,4)),((0,1),(2,4))])
    return {'input_tracks':24,'corrupted_first_pair':4,'essential_inliers':int(inlier.sum()),'wrong_matches_retained':int(inlier[:4].sum()),'triangulated_points':len(points),'bundle_observations':int(np.isfinite(measurements).all(axis=2).sum()),
            'pixel_coordinate_rmse_before':float(np.sqrt(np.mean(before[:-1]**2))),'pixel_coordinate_rmse_after':float(np.sqrt(np.mean(after[:-1]**2))),
            'accepted_bundle_steps':len(history),'final_second_baseline':float(np.linalg.norm(refined_t[1])),
            'dense_schur_max_difference':float(np.max(np.abs(dense-reduced))),'bundle_robust_losses':history,
            'feature_tracks':groups,'rejected_track_merges':len(rejected)}

if __name__=='__main__':print(json.dumps(demo(),indent=2))
