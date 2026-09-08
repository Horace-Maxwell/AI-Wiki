"""Original calibrated stereo, matching and small learned-cost computations."""
import json
import numpy as np


def finite(value,shape=None):
    a=np.asarray(value,dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape!=shape):raise ValueError('Finite data with the stated shape required')
    return a


def fundamental(k_left,k_right,rotation,translation):
    kl,kr=finite(k_left,(3,3)),finite(k_right,(3,3));r=finite(rotation,(3,3));t=finite(translation,(3,))
    if np.linalg.norm(t)==0 or not np.allclose(r.T@r,np.eye(3)) or not np.isclose(np.linalg.det(r),1):raise ValueError('Nonzero baseline and proper rotation required')
    x,y,z=t;skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    f=np.linalg.solve(kr.T,skew@r)@np.linalg.inv(kl)
    return f/np.linalg.norm(f)


def triangulate(left,right,p_left,p_right):
    l,r=finite(left,(2,)),finite(right,(2,));pl,pr=finite(p_left,(3,4)),finite(p_right,(3,4))
    a=np.array([l[0]*pl[2]-pl[0],l[1]*pl[2]-pl[1],r[0]*pr[2]-pr[0],r[1]*pr[2]-pr[1]])
    _,s,v=np.linalg.svd(a)
    if s[-2]<=1e-12*max(1.,s[0]) or abs(v[-1,3])<1e-12:raise ValueError('Degenerate or infinite triangulation')
    point=v[-1]/v[-1,3]
    if (pl@point)[2]<=0 or (pr@point)[2]<=0:raise ValueError('Triangulation behind a camera')
    return point[:3]


def disparity_depth(disparity,focal,baseline,principal_offset=0.,sigma_disparity=1.):
    d=np.asarray(disparity,dtype=float)
    if not np.isfinite([focal,baseline,principal_offset,sigma_disparity]).all() or focal<=0 or baseline<=0 or sigma_disparity<0:
        raise ValueError('Positive calibration and nonnegative disparity uncertainty required')
    corrected=d-principal_offset;valid=np.isfinite(corrected)&(corrected>0)
    z=np.full(d.shape,np.nan);sigma=np.full(d.shape,np.nan)
    z[valid]=focal*baseline/corrected[valid]
    sigma[valid]=focal*baseline*sigma_disparity/(corrected[valid]**2)
    return z,sigma,valid


def cost_volume(base,other,max_disparity,radius=0,direction=-1):
    """SSD patch mean. Other coordinate = base x + direction*d; d is nonnegative."""
    a=finite(base);b=finite(other,a.shape)
    if a.ndim not in [2,3] or not min(a.shape) or type(max_disparity) is not int or max_disparity<0 or type(radius) is not int or radius<0 or direction not in [-1,1]:
        raise ValueError('Invalid stereo image or search parameters')
    h,w=a.shape[:2];c=np.full((h,w,max_disparity+1),np.inf)
    for y in range(radius,h-radius):
        for x in range(radius,w-radius):
            for d in range(max_disparity+1):
                xr=x+direction*d
                if radius<=xr<w-radius:
                    left=a[y-radius:y+radius+1,x-radius:x+radius+1]
                    right=b[y-radius:y+radius+1,xr-radius:xr+radius+1]
                    c[y,x,d]=np.mean((left-right)**2)
    return c


DIRECTIONS=((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1))


def path_costs(cost,direction,p1,p2):
    """Normalized SGM recurrence along one direction, with explicit invalid states."""
    c=np.asarray(cost,dtype=float)
    if c.ndim!=3 or not min(c.shape) or np.isnan(c).any() or np.isneginf(c).any() or np.any(c<0):raise ValueError('Nonnegative HWD costs, optionally positive infinity, required')
    if direction not in DIRECTIONS or not np.isfinite([p1,p2]).all() or not 0<=p1<=p2:raise ValueError('Invalid direction or penalties')
    h,w,d=c.shape;dy,dx=direction;l=np.full_like(c,np.inf)
    rows=range(h) if dy>=0 else range(h-1,-1,-1)
    cols=range(w) if dx>=0 else range(w-1,-1,-1)
    for y in rows:
        for x in cols:
            py,px=y-dy,x-dx
            if not (0<=py<h and 0<=px<w) or not np.isfinite(l[py,px]).any():
                l[y,x]=c[y,x];continue
            previous=l[py,px];minimum=previous.min()
            lower=np.r_[np.inf,previous[:-1]+p1];upper=np.r_[previous[1:]+p1,np.inf]
            transition=np.minimum.reduce([previous,lower,upper,np.full(d,minimum+p2)])
            l[y,x]=c[y,x]+transition-minimum
    return l


def sgm(cost,p1=.02,p2=.1,directions=DIRECTIONS):
    if not directions or len(set(directions))!=len(directions):raise ValueError('Nonempty unique directions required')
    total=np.zeros_like(np.asarray(cost,dtype=float))
    for direction in directions:total+=path_costs(cost,direction,p1,p2)
    valid=np.isfinite(total).any(axis=-1)
    disparity=total.argmin(axis=-1).astype(float);disparity[~valid]=np.nan
    return disparity,total


def left_right_check(left,right,tolerance=0.):
    """Integer disparity consistency; both maps store nonnegative magnitudes."""
    l=np.asarray(left,dtype=float);r=np.asarray(right,dtype=float)
    if l.ndim!=2 or l.shape!=r.shape or not min(l.shape) or not np.isfinite(tolerance) or tolerance<0:raise ValueError('Matching disparity maps required')
    for v in [l,r]:
        ok=np.isfinite(v)
        if np.any(v[ok]<0) or np.any(v[ok]!=np.floor(v[ok])):raise ValueError('Integer nonnegative disparities required')
    yy,xx=np.indices(l.shape);safe=np.where(np.isfinite(l),l,0)
    xr=xx-safe;inside=(xr>=0)&(xr<l.shape[1])
    ix=np.clip(xr,0,l.shape[1]-1).astype(int)
    matched=r[yy,ix]
    return np.isfinite(l)&inside&np.isfinite(matched)&(np.abs(l-matched)<=tolerance)


def soft_argmin(cost,temperature=1.):
    c=np.asarray(cost,dtype=float)
    if c.ndim<1 or not c.shape[-1] or np.isnan(c).any() or np.isneginf(c).any() or not np.isfinite(temperature) or temperature<=0:raise ValueError('Valid costs and positive temperature required')
    valid=np.isfinite(c).any(axis=-1)
    minimum=np.min(c,axis=-1,keepdims=True);minimum=np.where(np.isfinite(minimum),minimum,0)
    weight=np.exp(-(c-minimum)/temperature);total=weight.sum(axis=-1,keepdims=True)
    prob=np.divide(weight,total,out=np.zeros_like(weight),where=total>0)
    mean=np.sum(prob*np.arange(c.shape[-1]),axis=-1)
    derivative=-prob*(np.arange(c.shape[-1])-mean[...,None])/temperature
    mean=np.where(valid,mean,np.nan)
    return mean,prob,derivative,valid


def learned_cost_loss(left,right,weights,truth,mask,temperature=.5,max_disparity=2):
    """Six-parameter shared RGB-to-two-feature model, with full pixel/weight gradients.

    No 3D cost regularizer, CNN feature tower or full GC-Net is claimed.
    """
    a=finite(left);b=finite(right,a.shape);w=finite(weights,(3,2))
    if a.ndim!=3 or a.shape[2]!=3 or type(max_disparity) is not int or max_disparity<0:raise ValueError('RGB pair and nonnegative integer disparity limit required')
    y=finite(truth,a.shape[:2]);mask=np.asarray(mask,dtype=bool)
    if mask.shape!=y.shape or not mask.any():raise ValueError('Nonempty training mask required')
    fl,fr=a@w,b@w;h,width=y.shape;c=np.full((h,width,max_disparity+1),np.inf)
    for d in range(min(max_disparity,width-1)+1):c[:,d:,d]=np.sum((fl[:,d:]-fr[:,:width-d])**2,axis=-1)
    predicted,_,dc,_=soft_argmin(c,temperature)
    error=predicted-y;dp=np.zeros_like(error);dp[mask]=2*error[mask]/mask.sum()
    gc=dc*dp[:,:,None];gl=np.zeros_like(fl);gr=np.zeros_like(fr)
    for d in range(min(max_disparity,width-1)+1):
        delta=2*gc[:,d:,d,None]*(fl[:,d:]-fr[:,:width-d])
        gl[:,d:]+=delta;gr[:,:width-d]-=delta
    dw=np.einsum('hwi,hwj->ij',a,gl)+np.einsum('hwi,hwj->ij',b,gr)
    return float(np.mean(error[mask]**2)),dw,gl@w.T,gr@w.T,predicted


def render_scene(height=6,width=18):
    """Integer forward projection with a disparity z-buffer, not a real dataset."""
    rng=np.random.default_rng(21);left=rng.uniform(0,1,(height,width));right=rng.uniform(0,1,(height,width))
    truth=np.full((height,width),2,dtype=int);truth[:,8:12]=4
    owners=np.full((height,width),-1,dtype=int);closest=np.full((height,width),-1,dtype=int)
    for y,x in np.ndindex(truth.shape):
        xr=x-truth[y,x]
        if 0<=xr<width and truth[y,x]>closest[y,xr]:
            right[y,xr]=left[y,x];owners[y,xr]=x;closest[y,xr]=truth[y,x]
    visible=np.zeros_like(truth,dtype=bool)
    for y,xr in np.ndindex(owners.shape):
        if owners[y,xr]>=0:visible[y,owners[y,xr]]=True
    return left,right,truth,visible


def demo():
    focal,baseline=800.,.1;k=np.array([[focal,0,320],[0,focal,240],[0,0,1.]])
    pl=k@np.c_[np.eye(3),np.zeros(3)];pr=k@np.c_[np.eye(3),[-baseline,0,0]]
    point=np.array([.2,.1,4.,1.]);ql=pl@point;qr=pr@point;left_uv=ql[:2]/ql[2];right_uv=qr[:2]/qr[2]
    f=fundamental(k,k,np.eye(3),[-baseline,0,0])
    depth,sigma,_=disparity_depth([20,5],focal,baseline)
    a,b,truth,visible=render_scene();dl,_=sgm(cost_volume(a,b,5));dr,_=sgm(cost_volume(b,a,5,direction=1));valid=left_right_check(dl,dr)
    ambiguous=np.array([0.,10.,0.]);mean,prob,gradient,_=soft_argmin(ambiguous,.2)
    rgb=np.random.default_rng(37).normal(size=(2,5,3));other=np.roll(rgb,-1,axis=1);other[:,-1]=0
    weights=np.random.default_rng(12).normal(0,.3,(3,2));target=np.ones((2,5));mask=np.ones((2,5),dtype=bool);mask[:,0]=False
    loss,dw,_,_,_=learned_cost_loss(rgb,other,weights,target,mask);after=learned_cost_loss(rgb,other,weights-.1*dw,target,mask)[0]
    return {'projected_disparity':float(left_uv[0]-right_uv[0]),'triangulated_point':triangulate(left_uv,right_uv,pl,pr).tolist(),
            'epipolar_residual':float(np.r_[right_uv,1]@f@np.r_[left_uv,1]),'depths_for_disparities_20_5':depth.tolist(),'sigma_depth_for_one_pixel':sigma.tolist(),
            'principal_offset_example_depth':disparity_depth([40],focal,baseline,principal_offset=20)[0].tolist(),
            'visible_pixels':int(visible.sum()),'sgm_visible_mae':float(np.mean(np.abs(dl[visible]-truth[visible]))),
            'consistency_retained':int(valid.sum()),'consistent_visible_pixels':int((valid&visible).sum()),
            'consistent_but_occluded':int((valid&~visible).sum()),
            'soft_bimodal_mean':float(mean),'soft_bimodal_probabilities':prob.tolist(),'soft_bimodal_cost_derivative':gradient.tolist(),
            'learned_feature_parameters':weights.size,'learned_loss_before':loss,'learned_loss_after':after,
            'example_truth_row':truth[2].tolist(),'example_prediction_row':dl[2].tolist(),'example_visible_row':visible[2].tolist(),'example_consistency_row':valid[2].tolist()}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
