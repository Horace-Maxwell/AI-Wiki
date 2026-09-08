"""Original tiny NeRF-style scene learner with complete NumPy gradients.

Two small networks, unit-direction color conditioning, finite ray intervals,
stratified coarse samples, inverse-CDF fine samples with stopped proposal
feedback. Midpoint cell boundaries cover the full near/far interval; this differs
from the original NeRF implementation's terminal 1e10 interval. Not a benchmark.
"""
import json
import numpy as np


def finite(value,shape=None):
    a=np.asarray(value,dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape!=shape):
        raise ValueError('Finite values with matching shapes required')
    return a


def integer(n,minimum=1,maximum=10000):
    if isinstance(n,(bool,np.bool_)) or not isinstance(n,(int,np.integer)) or not minimum<=n<=maximum:
        raise ValueError('Integer count outside the supported range')
    return int(n)


def sigmoid(x):
    z=np.exp(-np.abs(x));return np.where(x>=0,1/(1+z),z/(1+z))


def unit_vectors(d):
    d=finite(d)
    if d.ndim!=2 or d.shape[1]!=3:raise ValueError('N by 3 directions required')
    length=np.linalg.norm(d,axis=1,keepdims=True)
    if not np.isfinite(length).all() or np.any(length<1e-12):raise ValueError('Finite nonzero direction lengths required')
    return d/length,length


def encode(x,levels):
    x=finite(x);levels=integer(levels,0,12)
    if x.ndim!=2 or x.shape[1]!=3:raise ValueError('N by 3 coordinates required')
    frequencies=np.pi*2.**np.arange(levels)
    output=[x]
    for f in frequencies:output.extend([np.sin(f*x),np.cos(f*x)])
    return np.concatenate(output,axis=1),(x,frequencies)


def encode_vjp(upstream,cache):
    x,frequencies=cache;upstream=finite(upstream,(len(x),3+6*len(frequencies)));dx=upstream[:,:3].copy()
    for i,f in enumerate(frequencies):
        start=3+6*i;dx+=f*(upstream[:,start:start+3]*np.cos(f*x)-upstream[:,start+3:start+6]*np.sin(f*x))
    return dx


def initialize(hidden=12,position_levels=2,direction_levels=1,seed=1):
    h=integer(hidden,1,128);lx=integer(position_levels,0,12);ld=integer(direction_levels,0,12);rng=np.random.default_rng(seed)
    return {'w1':rng.normal(0,.3,(3+6*lx,h)),'b1':np.zeros(h),'w2':rng.normal(0,.3,(h,h)),'b2':np.zeros(h),
            'ws':rng.normal(0,.15,h),'bs':np.array(-.7),'wc':rng.normal(0,.2,(h+3+6*ld,3)),'bc':np.zeros(3)}


def field(x,d,p):
    x=finite(x);direction,norm=unit_vectors(d)
    if x.shape!=direction.shape or not len(x):raise ValueError('Matching nonempty coordinates and directions required')
    if set(p)!={'w1','b1','w2','b2','ws','bs','wc','bc'}:raise ValueError('All model arrays required')
    if np.ndim(p['b1'])!=1 or not len(p['b1']) or np.ndim(p['w1'])!=2 or np.ndim(p['wc'])!=2:raise ValueError('Positive hidden dimension and matrix weights required')
    h=len(p['b1']);lx=(np.shape(p['w1'])[0]-3)//6;ld=(np.shape(p['wc'])[0]-h-3)//6
    shapes={'w1':(3+6*lx,h),'b1':(h,),'w2':(h,h),'b2':(h,),'ws':(h,),'bs':(),'wc':(h+3+6*ld,3),'bc':(3,)}
    for key,shape in shapes.items():finite(p[key],shape)
    ex,cx=encode(x,lx);ed,cd=encode(direction,ld)
    a=np.tanh(ex@p['w1']+p['b1']);b=np.tanh(a@p['w2']+p['b2'])
    raw=b@p['ws']+p['bs'];sigma=np.logaddexp(0,raw);features=np.c_[b,ed];rgb=sigmoid(features@p['wc']+p['bc'])
    return sigma,rgb,(p,ex,cx,cd,direction,norm,a,b,raw,features,rgb)


def field_vjp(ds,dc,cache):
    p,ex,cx,cd,direction,norm,a,b,raw,features,rgb=cache
    ds=finite(ds,(len(a),));dc=finite(dc,rgb.shape);dr=ds*sigmoid(raw);dz=dc*rgb*(1-rgb)
    grad={'ws':b.T@dr,'bs':np.array(dr.sum()),'wc':features.T@dz,'bc':dz.sum(axis=0)}
    df=dz@p['wc'].T;db=dr[:,None]*p['ws']+df[:,:b.shape[1]];db*=1-b*b
    grad.update(w2=a.T@db,b2=db.sum(axis=0));da=(db@p['w2'].T)*(1-a*a)
    grad.update(w1=ex.T@da,b1=da.sum(axis=0))
    dx=encode_vjp(da@p['w1'].T,cx);dd=encode_vjp(df[:,b.shape[1]:],cd)
    dd=(dd-direction*np.sum(dd*direction,axis=1,keepdims=True))/norm
    return grad,dx,dd


def composite(sigma,color,distance,background):
    sigma=finite(sigma);color=finite(color);distance=finite(distance,sigma.shape);background=finite(background,(3,))
    if sigma.ndim!=2 or not sigma.size or color.shape!=sigma.shape+(3,) or np.any(sigma<0) or np.any(distance<0):
        raise ValueError('Nonempty ray samples, nonnegative density and distance required')
    with np.errstate(over='ignore'):tau=sigma*distance
    if not np.isfinite(tau).all():raise ValueError('Optical thickness overflow')
    transmission=np.exp(-np.c_[np.zeros(len(tau)),np.cumsum(tau,axis=1)[:,:-1]])
    remainder=np.exp(-tau.sum(axis=1));attenuation=np.exp(-tau);alpha=-np.expm1(-tau);weights=transmission*alpha
    output=np.sum(weights[:,:,None]*color,axis=1)+remainder[:,None]*background
    return output,weights,(sigma,color,distance,background,transmission,attenuation,alpha,remainder,weights)


def composite_vjp(upstream,cache):
    sigma,color,distance,background,transmission,attenuation,alpha,remainder,weights=cache
    upstream=finite(upstream,(len(sigma),3));tail=np.broadcast_to(background,upstream.shape).copy();dtau=np.zeros_like(sigma)
    for i in range(sigma.shape[1]-1,-1,-1):
        da=transmission[:,i]*np.sum(upstream*(color[:,i]-tail),axis=1)
        dtau[:,i]=da*attenuation[:,i]
        tail=alpha[:,i,None]*color[:,i]+attenuation[:,i,None]*tail
    return dtau*distance,weights[:,:,None]*upstream[:,None,:],dtau*sigma,np.sum(remainder[:,None]*upstream,axis=0)


def cells(samples,near,far):
    samples=finite(samples)
    if samples.ndim!=2 or not samples.size or not np.isfinite([near,far]).all() or not near<far:
        raise ValueError('Ordered finite ray interval required')
    if np.any(np.diff(samples,axis=1)<0) or np.any(samples<near) or np.any(samples>far):raise ValueError('Samples must be ordered inside bounds')
    # Voronoi-like cell boundaries, including both finite domain boundaries.
    edges=np.c_[np.full(len(samples),near),.5*(samples[:,1:]+samples[:,:-1]),np.full(len(samples),far)]
    return edges,np.diff(edges,axis=1)


def stratified(rays,n,near,far,rng=None):
    rays=integer(rays);n=integer(n)
    if not np.isfinite([near,far]).all() or near>=far:raise ValueError('Valid near/far bounds required')
    u=np.full((rays,n),.5) if rng is None else rng.random((rays,n))
    return near+(np.arange(n)+u)*(far-near)/n


def sample_pdf(edges,weights,n,rng=None):
    weights=finite(weights);edges=finite(edges);n=integer(n)
    if weights.ndim!=2 or not weights.size or edges.shape!=(len(weights),weights.shape[1]+1) or np.any(np.diff(edges,axis=1)<=0) or np.any(weights<0):
        raise ValueError('Strict bin edges and nonnegative weights required')
    mass=weights+1e-5;mass/=mass.max(axis=1,keepdims=True);mass/=mass.sum(axis=1,keepdims=True);cdf=np.c_[np.zeros(len(weights)),np.cumsum(mass,axis=1)];cdf[:,-1]=1
    u=np.broadcast_to((np.arange(n)+.5)/n,(len(weights),n)) if rng is None else rng.random((len(weights),n))
    result=np.empty_like(u)
    for row in range(len(weights)):
        index=np.minimum(np.searchsorted(cdf[row],u[row],side='right')-1,weights.shape[1]-1)
        fraction=(u[row]-cdf[row,index])/(cdf[row,index+1]-cdf[row,index])
        result[row]=edges[row,index]+fraction*(edges[row,index+1]-edges[row,index])
    return result


def render(origins,directions,samples,p,near,far,background):
    origins=finite(origins);directions=finite(directions);direction,length=unit_vectors(directions);samples=finite(samples)
    if origins.shape!=direction.shape or samples.ndim!=2 or samples.shape[0]!=len(origins):raise ValueError('Matching ray and sample batches required')
    edges,width=cells(samples,near,far)
    # t is a ray parameter; multiply intervals by |directions| to get lengths.
    locations=origins[:,None]+directions[:,None]*samples[:,:,None]
    dirs=np.broadcast_to(direction[:,None],locations.shape)
    sigma,color,network=field(locations.reshape(-1,3),dirs.reshape(-1,3),p)
    output,weights,volume=composite(sigma.reshape(samples.shape),color.reshape(samples.shape+(3,)),width*length,background)
    return output,weights,edges,(network,volume)


def ray_loss(target,cache,prediction):
    target=finite(target,prediction.shape);error=prediction-target;loss=float(np.mean(error**2));network,volume=cache
    ds,dc,_,_=composite_vjp(2*error/error.size,volume)
    grad,_,_=field_vjp(ds.ravel(),dc.reshape(-1,3),network)
    return loss,grad


def camera_rays(angle,size=6):
    size=integer(size,2,64);origin=np.array([2.2*np.cos(angle),.25,2.2*np.sin(angle)])
    forward=-origin/np.linalg.norm(origin);right=np.cross(forward,[0.,1,0]);right/=np.linalg.norm(right);up=np.cross(right,forward)
    yy,xx=np.mgrid[:size,:size];u=(xx-(size-1)/2)/(size*1.2);v=-(yy-(size-1)/2)/(size*1.2)
    directions=forward+u[:,:,None]*right+v[:,:,None]*up
    directions,_=unit_vectors(directions.reshape(-1,3))
    return np.broadcast_to(origin,directions.shape).copy(),directions


def truth_field(x,d):
    a=3.0*np.exp(-np.sum(((x-[-.23,0,0])/[.28,.35,.3])**2,axis=1)/2)
    b=2.5*np.exp(-np.sum(((x-[.28,.08,.03])/[.23,.25,.38])**2,axis=1)/2)
    sigma=a+b;rgb=(a[:,None]*[.8,.18,.1]+b[:,None]*[.1,.3,.8])/(sigma[:,None]+1e-30)
    rgb+=.06*(d[:,1,None]+1);return sigma,np.clip(rgb,0,1)


def dataset(angles,near=.7,far=3.8):
    origins=[];directions=[]
    for angle in angles:
        o,d=camera_rays(angle);origins.append(o);directions.append(d)
    o=np.concatenate(origins);d=np.concatenate(directions);t=stratified(len(o),256,near,far);_,width=cells(t,near,far)
    x=o[:,None]+d[:,None]*t[:,:,None];v=np.broadcast_to(d[:,None],x.shape)
    sigma,c=truth_field(x.reshape(-1,3),v.reshape(-1,3))
    target,_,_=composite(sigma.reshape(t.shape),c.reshape(t.shape+(3,)),width,np.ones(3))
    return o,d,target


def hierarchical(o,d,coarse,fine,near=.7,far=3.8,nc=12,nf=12,rng=None):
    t=stratified(len(o),nc,near,far,rng);rgbc,w,edges,cc=render(o,d,t,coarse,near,far,np.ones(3))
    proposal=sample_pdf(edges,w,nf,rng);merged=np.sort(np.c_[t,proposal],axis=1)
    rgbf,_,_,cf=render(o,d,merged,fine,near,far,np.ones(3))
    return rgbc,rgbf,cc,cf,merged


def train(steps=180,rate=.01):
    steps=integer(steps);rng=np.random.default_rng(13);data=dataset([0,1.7,3.4,5.1]);o,d,target=data
    models=[initialize(seed=1),initialize(seed=2)];moments=[({k:np.zeros_like(v) for k,v in p.items()},{k:np.zeros_like(v) for k,v in p.items()}) for p in models];history=[]
    if not np.isfinite(rate) or rate<=0:raise ValueError('Positive finite learning rate required')
    initial=hierarchical(o,d,*models);initial_loss=float(np.mean((initial[1]-target)**2))
    for step in range(1,steps+1):
        ids=rng.choice(len(o),48,replace=False);a,b,ca,cb,_=hierarchical(o[ids],d[ids],*models,rng=rng)
        lc,gc=ray_loss(target[ids],ca,a);lf,gf=ray_loss(target[ids],cb,b);history.append(lc+lf)
        # Separate losses: no gradient through coarse proposal positions into fine loss.
        for p,grad,(first,second) in zip(models,[gc,gf],moments):
            for key in p:
                first[key]=.9*first[key]+.1*grad[key];second[key]=.999*second[key]+.001*grad[key]**2
                p[key]-=rate*(first[key]/(1-.9**step))/(np.sqrt(second[key]/(1-.999**step))+1e-8)
    return models,data,initial_loss,history


def demo():
    models,data,initial,history=train();o,d,target=data;train_rgb=hierarchical(o,d,*models)[1]
    ot,dt,test=dataset([.8,4.2]);pred=hierarchical(ot,dt,*models)[1];baseline=np.broadcast_to(target.mean(axis=0),test.shape)
    mse=float(np.mean((pred-test)**2))
    return {'train_views':4,'test_views':2,'pixels_per_view':36,'coarse_samples':12,'fine_total_samples':24,
            'parameters_per_network':sum(v.size for v in models[0].values()),'initial_train_fine_mse':initial,
            'final_train_fine_mse':float(np.mean((train_rgb-target)**2)),'heldout_fine_mse':mse,'heldout_psnr':float(-10*np.log10(mse)),
            'training_mean_rgb_baseline_mse':float(np.mean((baseline-test)**2)),
            'first_training_loss':history[0],'last_training_loss':history[-1]}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
