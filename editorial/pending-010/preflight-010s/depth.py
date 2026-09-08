"""Original depth teaching computations. No pretrained model or external data."""
import json
import numpy as np


def finite(value, shape=None):
    a=np.asarray(value,dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape!=shape):
        raise ValueError('Finite values with the stated shape required')
    return a


def intrinsics(k):
    k=finite(k,(3,3))
    if not np.allclose(k[2],[0,0,1]) or k[0,0]<=0 or k[1,1]<=0 or k[1,0]!=0:
        raise ValueError('Pinhole intrinsics with positive focal lengths required')
    return k


def rays(pixels,k):
    p=finite(pixels)
    if p.ndim!=2 or p.shape[1]!=2:raise ValueError('Pixel array must be N by 2')
    return np.linalg.solve(intrinsics(k),np.c_[p,np.ones(len(p))].T).T


def backproject(pixels,depth,k):
    ray=rays(pixels,k);z=finite(depth,(len(ray),))
    if np.any(z<=0):raise ValueError('Positive optical-axis depth required')
    return ray*z[:,None]


def project(points,k):
    x=finite(points)
    if x.ndim!=2 or x.shape[1]!=3 or np.any(x[:,2]<=0):raise ValueError('Points must be in front of the camera')
    q=x@intrinsics(k).T
    return q[:,:2]/q[:,2:]


def warp_coordinates(pixels,depth,k,rotation,translation):
    """Target-to-source rigid transform; derivative of source pixels w.r.t. Z."""
    k=intrinsics(k);ray=rays(pixels,k);z=finite(depth,(len(ray),));r=finite(rotation,(3,3));t=finite(translation,(3,))
    if np.any(z<=0) or not np.allclose(r.T@r,np.eye(3),atol=1e-9) or not np.isclose(np.linalg.det(r),1):
        raise ValueError('Positive depths and a proper rotation required')
    direction=(ray@r.T)@k.T
    q=direction*z[:,None]+t@k.T
    visible=q[:,2]>0
    denom=np.where(visible,q[:,2],1)
    uv=q[:,:2]/denom[:,None]
    derivative=(direction[:,:2]*q[:,2:]-q[:,:2]*direction[:,2:])/(denom[:,None]**2)
    uv[~visible]=np.nan;derivative[~visible]=0
    return uv,derivative,visible


def bilinear(image,coordinates):
    """Interior samples only. No border padding; last row/column are excluded."""
    image=finite(image);uv=np.asarray(coordinates,dtype=float)
    if image.ndim!=2 or min(image.shape)<2 or uv.ndim!=2 or uv.shape[1]!=2:
        raise ValueError('At least 2 by 2 image and N by 2 coordinates required')
    h,w=image.shape
    valid=np.isfinite(uv).all(1)&(uv[:,0]>=0)&(uv[:,0]<w-1)&(uv[:,1]>=0)&(uv[:,1]<h-1)
    safe=np.where(np.isfinite(uv),uv,0)
    x=np.clip(safe[:,0],0,w-2);y=np.clip(safe[:,1],0,h-2)
    # Keep fractional coordinates up to the last interior cell.
    x=np.where(valid,safe[:,0],x);y=np.where(valid,safe[:,1],y)
    ix=np.floor(x).astype(int);iy=np.floor(y).astype(int);u=x-ix;v=y-iy
    a,b,c,d=image[iy,ix],image[iy,ix+1],image[iy+1,ix],image[iy+1,ix+1]
    value=(1-u)*(1-v)*a+u*(1-v)*b+(1-u)*v*c+u*v*d
    gradient=np.c_[(1-v)*(b-a)+v*(d-c),(1-u)*(c-a)+u*(d-b)]
    value[~valid]=0;gradient[~valid]=0
    return value,gradient,valid


def photometric_depth_loss(pixels,depth,target,source,k,rotation,translation):
    uv,duv,front=warp_coordinates(pixels,depth,k,rotation,translation)
    sampled,image_gradient,inside=bilinear(source,uv);target=finite(target,(len(sampled),))
    mask=front&inside;n=int(mask.sum())
    if not n:raise ValueError('No valid photometric samples')
    error=sampled-target;grad=np.zeros(len(sampled))
    grad[mask]=2*error[mask]*np.sum(image_gradient[mask]*duv[mask],axis=1)/n
    return float(np.mean(error[mask]**2)),grad,mask


def reprojection_selection(warped_errors,identity_errors):
    """Paper-style strict auto-mask; no random tie noise and no loss reduction."""
    a=finite(warped_errors);b=finite(identity_errors,a.shape)
    if a.ndim!=2 or not min(a.shape) or np.any(a<0) or np.any(b<0):
        raise ValueError('Nonnegative source-by-pixel errors required')
    minimum=a.min(axis=0)
    return minimum,minimum<b.min(axis=0)


def log_depth_loss(log_prediction,truth,mask=None,lam=0.5):
    """Mean squared log error minus lambda times squared mean log error.

    lambda=1 is invariant to global log shifts; lambda=.5 retains a scale term.
    """
    p=finite(log_prediction);y=np.asarray(truth,dtype=float)
    valid=np.ones(p.shape,dtype=bool) if mask is None else np.asarray(mask,dtype=bool)
    if y.shape!=p.shape or valid.shape!=p.shape or not valid.any() or not 0<=lam<=1:
        raise ValueError('Compatible shapes, nonempty mask and lambda in [0,1] required')
    if not np.isfinite(y[valid]).all() or np.any(y[valid]<=0):raise ValueError('Valid truth depths must be positive')
    error=p[valid]-np.log(y[valid]);mean=error.mean();grad=np.zeros_like(p)
    grad[valid]=2*(error-lam*mean)/len(error)
    return float(np.mean(error**2)-lam*mean*mean),grad


def initialize(seed=31):
    rng=np.random.default_rng(seed)
    return {'kernel':rng.normal(0,.15,(2,2,3,2)), 'bias':rng.normal(0,.05,2),
            'head':rng.normal(0,.2,2),'offset':np.array([.1])}


def forward(image,parameters):
    x=finite(image)
    if x.ndim!=3 or x.shape[2]!=3 or min(x.shape[:2])<2:raise ValueError('At least 2 by 2 RGB image required')
    w=finite(parameters['kernel'],(2,2,3,2));b=finite(parameters['bias'],(2,))
    head=finite(parameters['head'],(2,));offset=finite(parameters['offset'],(1,))
    a=np.empty((x.shape[0]-1,x.shape[1]-1,2))
    for y,z in np.ndindex(a.shape[:2]):
        a[y,z]=np.tanh(np.tensordot(x[y:y+2,z:z+2],w,axes=3)+b)
    prediction=a@head+offset[0]
    return prediction,(x,a,parameters)


def backward(incoming,cache):
    x,a,p=cache;g=finite(incoming,a.shape[:2])
    dz=g[:,:,None]*p['head']*(1-a*a)
    dw=np.zeros_like(p['kernel']);dx=np.zeros_like(x)
    for y,z in np.ndindex(g.shape):
        dw+=x[y:y+2,z:z+2,:,None]*dz[y,z]
        dx[y:y+2,z:z+2]+=np.tensordot(p['kernel'],dz[y,z],axes=([3],[0]))
    gradients={'kernel':dw,'bias':dz.sum((0,1)),'head':np.sum(g[:,:,None]*a,axis=(0,1)),
               'offset':np.array([g.sum()])}
    return dx,gradients


def depth_metrics(prediction,truth,mask=None):
    p=np.asarray(prediction,dtype=float);y=np.asarray(truth,dtype=float)
    valid=np.ones(p.shape,dtype=bool) if mask is None else np.asarray(mask,dtype=bool)
    if y.shape!=p.shape or valid.shape!=p.shape or not valid.any():raise ValueError('Nonempty compatible mask required')
    p,y=p[valid],y[valid]
    if not np.isfinite(p).all() or not np.isfinite(y).all() or np.any(p<=0) or np.any(y<=0):
        raise ValueError('Positive finite valid predictions and truth required')
    ratio=np.maximum(p/y,y/p)
    return {'AbsRel':float(np.mean(np.abs(p-y)/y)),'SqRel':float(np.mean((p-y)**2/y)),
            'RMSE':float(np.sqrt(np.mean((p-y)**2))),'log_RMSE':float(np.sqrt(np.mean((np.log(p)-np.log(y))**2))),
            'delta1':float(np.mean(ratio<1.25))}


def median_scale(prediction,truth):
    p=finite(prediction);y=finite(truth,p.shape)
    if not p.size or np.any(p<=0) or np.any(y<=0):raise ValueError('Positive nonempty depths required')
    scale=float(np.median(y)/np.median(p))
    return scale*p,scale


def affine_alignment(prediction,target):
    """OLS scale/shift in the caller's stated domain; not metric calibration."""
    p=finite(prediction);y=finite(target,p.shape)
    if p.size<2:raise ValueError('At least two values required')
    centered=p-p.mean();den=float(np.sum(centered**2))
    if den<=np.finfo(float).eps*max(1.,float(np.sum(p*p))):raise ValueError('Scale is not identifiable for constant predictions')
    scale=float(np.sum(centered*(y-y.mean()))/den);shift=float(y.mean()-scale*p.mean())
    return scale*p+shift,scale,shift


def demo():
    k=np.array([[4.,0,3],[0,4,2],[0,0,1]])
    pixels=np.array([[1.,1.],[2.,1.],[3.,1.],[1.,2.],[2.,2.],[3.,2.]])
    z=np.full(6,2.);r=np.eye(3);t=np.array([.2,0,0])
    uv,_,_=warp_coordinates(pixels,z,k,r,t)
    rescaled,_,_=warp_coordinates(pixels,7*z,k,r,7*t)
    angle=.1;rotation=np.array([[np.cos(angle),0,np.sin(angle)],[0,1,0],[-np.sin(angle),0,np.cos(angle)]])
    pure1,d_pure,_=warp_coordinates(pixels,z,k,rotation,np.zeros(3))
    pure2,_,_=warp_coordinates(pixels,3*z,k,rotation,np.zeros(3))
    yy,xx=np.mgrid[:5,:7];source=.1*xx+.04*yy+.01*xx*yy
    target=bilinear(source,uv)[0]
    photo_before,photo_gradient,_=photometric_depth_loss(pixels,np.ones(6),target,source,k,r,t)
    photo_after=photometric_depth_loss(pixels,np.ones(6)-photo_gradient,target,source,k,r,t)[0]
    image=np.random.default_rng(13).normal(size=(3,4,3));p=initialize();truth=np.array([[1.,2.,3.],[2.,3.,4.]])
    pred,cache=forward(image,p);loss,grad=log_depth_loss(pred,truth);dx,dp=backward(grad,cache)
    trained={key:value-.2*dp[key] for key,value in p.items()};new,_=forward(image,trained)
    invariant_before=log_depth_loss(pred,truth,lam=1)[0];invariant_after=log_depth_loss(pred+2,truth,lam=1)[0]
    aligned,scale=median_scale(2*truth,truth)
    inverse=np.array([1.,2.,4.]);inverse_target=2*inverse+1
    _,s,b=affine_alignment(inverse,inverse_target)
    mins,mask=reprojection_selection([[.1,10],[5,.2]],[[.3,.1],[.4,.8]])
    return {'camera_scale_uv_max_difference':float(np.max(np.abs(uv-rescaled))),
            'pure_rotation_depth_uv_max_difference':float(np.max(np.abs(pure1-pure2))),
            'pure_rotation_depth_derivative_max':float(np.max(np.abs(d_pure))),
            'ray_depth_two_range':np.linalg.norm(backproject(pixels[:1],[2.],k),axis=1).tolist(),
            'photometric_loss_before':photo_before,'photometric_loss_after_depth_update':photo_after,
            'network_parameters':sum(v.size for v in p.values()),'supervised_loss_before':loss,
            'supervised_loss_after':log_depth_loss(new,truth)[0],'input_gradient_norm':float(np.linalg.norm(dx)),
            'lambda_one_loss_before_log_shift':invariant_before,'lambda_one_loss_after_log_shift':invariant_after,
            'raw_twice_depth':depth_metrics(2*truth,truth),'median_scale':scale,'aligned_twice_depth':depth_metrics(aligned,truth),
            'inverse_depth_alignment':[s,b],'minimum_reprojection':mins.tolist(),'auto_mask':mask.tolist()}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
