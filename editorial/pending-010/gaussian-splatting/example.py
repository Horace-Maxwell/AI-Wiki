"""Original NumPy Gaussian-splatting teaching model; no upstream code copied.

Full gradients for centers, anisotropic scales, normalized quaternions, opacity
and degree-one directional colors. Fixed count during training; separate density
control demonstrations. No CUDA tiling, frustum culling, SSIM or benchmark claim.
"""
import json
import numpy as np


def finite(value, shape=None):
    a=np.asarray(value,dtype=float)
    if not np.isfinite(a).all() or (shape is not None and a.shape!=shape):
        raise ValueError('Finite values with matching shapes required')
    return a


def sigmoid(x):
    x=np.asarray(x);z=np.exp(-np.abs(x));return np.where(x>=0,1/(1+z),z/(1+z))


def cross_matrix(v):
    x,y,z=v;return np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])


def rotation(raw):
    raw=finite(raw,(4,));norm=np.linalg.norm(raw)
    if not np.isfinite(norm) or norm<1e-12:raise ValueError('Nonzero finite quaternion required')
    q=raw/norm;w=q[0];v=q[1:]
    r=(w*w-v@v)*np.eye(3)+2*np.outer(v,v)+2*w*cross_matrix(v)
    return r,(q,norm)


def rotation_vjp(g,cache):
    q,norm=cache;w=q[0];v=q[1:];eye=np.eye(3)
    derivatives=[2*w*eye+2*cross_matrix(v)]
    for j,e in enumerate(eye):
        derivatives.append(-2*v[j]*eye+2*(np.outer(e,v)+np.outer(v,e))+2*w*cross_matrix(e))
    dq=np.array([np.sum(g*d) for d in derivatives])
    return (dq-q*(q@dq))/norm


def covariance(log_scale,quaternion):
    logs=finite(log_scale,(3,))
    if np.any(np.abs(logs)>12):raise ValueError('Teaching scales outside stable range')
    r,rc=rotation(quaternion);variance=np.exp(2*logs)
    cov=(r*variance)@r.T
    return cov,(r,variance,rc)


def covariance_vjp(g,cache):
    r,variance,rc=cache;dlogs=2*variance*np.diag(r.T@g@r)
    dr=((g+g.T)@r)*variance
    return dlogs,rotation_vjp(dr,rc)


def camera(angle,size=8):
    if isinstance(size,bool) or not isinstance(size,int) or not 2<=size<=64:raise ValueError('Image size must be an integer in [2,64]')
    angle=float(finite(angle,()));center=np.array([2.5*np.cos(angle),.35,2.5*np.sin(angle)])
    forward=-center/np.linalg.norm(center);right=np.cross(forward,[0.,1,0]);right/=np.linalg.norm(right);up=np.cross(right,forward)
    return {'center':center,'rotation':np.stack([right,-up,forward]),'focal':np.array([size*1.2]*2),'principal':np.array([(size-1)/2]*2),'size':size}


def project(mean,cov,cam,blur=.3):
    mean=finite(mean,(3,));cov=finite(cov,(3,3));r=finite(cam['rotation'],(3,3));center=finite(cam['center'],(3,));f=finite(cam['focal'],(2,));principal=finite(cam['principal'],(2,))
    if np.any(f<=0) or not np.isfinite(blur) or blur<=0:raise ValueError('Positive focal lengths and blur variance required')
    if not np.allclose(r@r.T,np.eye(3),atol=1e-10) or np.linalg.det(r)<0:raise ValueError('Proper world-to-camera rotation required')
    if not np.allclose(cov,cov.T,atol=1e-12) or np.linalg.eigvalsh(cov).min()<=0:raise ValueError('Positive definite covariance required')
    q=r@(mean-center);x,y,z=q
    if z<=.05:raise ValueError('This teaching renderer requires centers in front of the near plane')
    uv=f*q[:2]/z+principal;j=np.array([[f[0]/z,0,-f[0]*x/z**2],[0,f[1]/z,-f[1]*y/z**2]])
    mc=r@cov@r.T;screen=j@mc@j.T+blur*np.eye(2)
    return uv,screen,z,(r,q,f,j,mc)


def project_vjp(du,gs,cache):
    r,q,f,j,mc=cache;x,y,z=q;dj=(gs+gs.T)@j@mc;dq=j.T@du
    dq[0]+=-f[0]*dj[0,2]/z**2;dq[1]+=-f[1]*dj[1,2]/z**2
    dq[2]+=-f[0]*dj[0,0]/z**2+2*f[0]*x*dj[0,2]/z**3-f[1]*dj[1,1]/z**2+2*f[1]*y*dj[1,2]/z**3
    return r.T@dq,r.T@(j.T@gs@j)@r


def color(mean,coefficients,center):
    mean=finite(mean,(3,));coefficients=finite(coefficients,(4,3));center=finite(center,(3,))
    d=mean-center;norm=np.linalg.norm(d)
    if norm<1e-12 or not np.isfinite(norm):raise ValueError('Camera and Gaussian center must differ')
    unit=d/norm;x,y,z=unit;k=np.sqrt(3/(4*np.pi));basis=np.array([1/np.sqrt(4*np.pi),-k*y,k*z,-k*x])
    rgb=sigmoid(basis@coefficients)
    return rgb,(basis,unit,norm,k,coefficients,rgb)


def color_vjp(g,cache):
    basis,unit,norm,k,coeff,rgb=cache;dz=g*rgb*(1-rgb);db=coeff@dz
    du=k*np.array([-db[3],-db[1],db[2]])
    return (du-unit*(unit@du))/norm,np.outer(basis,dz)


def validate(p):
    if set(p)!={'mean','log_scale','quaternion','opacity','sh'}:raise ValueError('All Gaussian parameter arrays required')
    if not all(isinstance(v,np.ndarray) and np.issubdtype(v.dtype,np.floating) for v in p.values()):raise ValueError('Floating NumPy parameter arrays required')
    mean=finite(p['mean'])
    if mean.ndim!=2 or mean.shape[1]!=3:raise ValueError('N by 3 centers required')
    n=len(mean)
    for key,shape in [('log_scale',(n,3)),('quaternion',(n,4)),('opacity',(n,)),('sh',(n,4,3))]:finite(p[key],shape)
    return n


def render(p,cam,background=(1.,1.,1.),blur=.3):
    n=validate(p);background=finite(background,(3,));size=cam['size']
    if isinstance(size,bool) or not isinstance(size,int) or not 2<=size<=64:raise ValueError('Image size must be an integer in [2,64]')
    yy,xx=np.mgrid[:size,:size];pixels=np.c_[xx.ravel(),yy.ravel()];count=len(pixels)
    records=[]
    for i in range(n):
        cov,cc=covariance(p['log_scale'][i],p['quaternion'][i]);uv,screen,z,pc=project(p['mean'][i],cov,cam,blur)
        rgb,cl=color(p['mean'][i],p['sh'][i],cam['center']);opacity=float(sigmoid(p['opacity'][i]))
        delta=pixels-uv;v=np.linalg.solve(screen,delta.T).T;kernel=np.exp(-.5*np.sum(delta*v,axis=1));raw=opacity*kernel;alpha=np.minimum(raw,.99)
        records.append((z,rgb,alpha,raw,kernel,v,opacity,cc,pc,cl))
    order=np.argsort([r[0] for r in records],kind='stable');trans=np.ones(count);rgb_out=np.zeros((count,3));before=[]
    for i in order:
        _,rgb,alpha,*_=records[i];before.append(trans.copy());rgb_out+=trans[:,None]*alpha[:,None]*rgb;trans*=1-alpha
    rgb_out+=trans[:,None]*background
    return rgb_out,(p,records,order,before,trans,background)


def render_vjp(upstream,cache):
    p,records,order,before,trans,background=cache;upstream=finite(upstream,(len(trans),3));grad={k:np.zeros_like(v) for k,v in p.items()};tail=np.broadcast_to(background,upstream.shape).copy()
    for position in range(len(order)-1,-1,-1):
        i=order[position];z,rgb,alpha,raw,kernel,v,opacity,cc,pc,cl=records[i];t=before[position]
        da=t*np.sum(upstream*(rgb-tail),axis=1);dc=np.sum((t*alpha)[:,None]*upstream,axis=0)
        # Exact derivative of this cap away from the kink, unlike the pinned CUDA backward approximation.
        draw=da*(raw<.99);dpower=draw*raw;du=np.sum(dpower[:,None]*v,axis=0);gs=.5*np.einsum('p,pi,pj->ij',dpower,v,v)
        dm,gcov=project_vjp(du,gs,pc);dlogs,dq=covariance_vjp(gcov,cc);dm_color,dsh=color_vjp(dc,cl)
        grad['mean'][i]=dm+dm_color;grad['log_scale'][i]=dlogs;grad['quaternion'][i]=dq;grad['sh'][i]=dsh
        grad['opacity'][i]=np.sum(draw*kernel)*opacity*(1-opacity)
        tail=alpha[:,None]*rgb+(1-alpha[:,None])*tail
    return grad,np.sum(trans[:,None]*upstream,axis=0)


def initialize(truth=False):
    # Coarse initial centers are given, analogous to an imperfect sparse initialization.
    means=np.array([[-.32,-.06,-.14],[.27,.09,.14],[.02,.31,-.03]]) if truth else np.array([[-.4,0,-.1],[.4,0,.2],[0,.4,0]])
    scales=np.array([[.19,.3,.23],[.25,.17,.3],[.17,.19,.14]]) if truth else np.full((3,3),.25)
    quat=np.array([[1.,.2,-.1,.3],[1.,-.1,.3,.1],[1.,.1,.2,-.2]]) if truth else np.tile([1.,.05,.03,-.02],(3,1))
    sh=np.zeros((3,4,3));colors=np.array([[.8,.17,.12],[.13,.25,.8],[.22,.7,.25]]) if truth else np.full((3,3),.5)
    sh[:,0]=np.log(colors/(1-colors))*np.sqrt(4*np.pi)
    if truth:sh[:,1:]=np.random.default_rng(4).normal(0,.25,(3,3,3))
    return {'mean':means,'log_scale':np.log(scales),'quaternion':quat,'opacity':np.full(3,1.2 if truth else .5),'sh':sh}


def scene_loss(p,cameras,targets):
    if not len(cameras) or len(cameras)!=len(targets):raise ValueError('Matching nonempty camera and target collections required')
    grad={k:np.zeros_like(v) for k,v in p.items()};loss=0.
    for cam,target in zip(cameras,targets):
        prediction,cache=render(p,cam);target=finite(target,prediction.shape);error=prediction-target;loss+=float(np.mean(error**2))/len(cameras)
        local,_=render_vjp(2*error/error.size/len(cameras),cache)
        for key in grad:grad[key]+=local[key]
    return loss,grad


def train(steps=160,rate=.03):
    if isinstance(steps,bool) or not isinstance(steps,int) or steps<1 or not np.isfinite(rate) or rate<=0:raise ValueError('Positive step count and rate required')
    cameras=[camera(a) for a in [0.,1.6,3.3,4.9]];targets=[render(initialize(True),c)[0] for c in cameras]
    p=initialize();first={k:np.zeros_like(v) for k,v in p.items()};second={k:np.zeros_like(v) for k,v in p.items()};history=[]
    for step in range(1,steps+1):
        loss,gradient=scene_loss(p,cameras,targets);history.append(loss)
        for key in p:
            first[key]=.9*first[key]+.1*gradient[key];second[key]=.999*second[key]+.001*gradient[key]**2
            p[key]-=rate*(first[key]/(1-.9**step))/(np.sqrt(second[key]/(1-.999**step))+1e-8)
    return p,cameras,targets,history


def prune(p,keep):
    n=validate(p);keep=np.asarray(keep)
    if keep.dtype!=bool or keep.shape!=(n,):raise ValueError('One boolean per Gaussian required')
    return {k:v[keep].copy() for k,v in p.items()}


def clone(p,index):
    n=validate(p)
    if isinstance(index,bool) or not isinstance(index,int) or not 0<=index<n:raise ValueError('Valid Gaussian index required')
    return {k:np.concatenate([v,v[index:index+1]],axis=0) for k,v in p.items()}


def split(p,index,seed=7):
    n=validate(p)
    if isinstance(index,bool) or not isinstance(index,int) or not 0<=index<n:raise ValueError('Valid Gaussian index required')
    children={k:np.repeat(v[index:index+1],2,axis=0) for k,v in p.items()};r,_=rotation(p['quaternion'][index])
    children['mean']+= (np.random.default_rng(seed).normal(size=(2,3))*np.exp(p['log_scale'][index]))@r.T
    children['log_scale']-=np.log(1.6)
    return {k:np.concatenate([np.delete(v,index,axis=0),children[k]],axis=0) for k,v in p.items()}


def demo():
    p,cameras,targets,history=train();final,_=scene_loss(p,cameras,targets);tests=[camera(a) for a in [.8,4.1]]
    expected=[render(initialize(True),c)[0] for c in tests];predictions=[render(p,c)[0] for c in tests];mean=np.concatenate(targets).mean(axis=0)
    mse=float(np.mean((np.array(predictions)-expected)**2));baseline=float(np.mean((mean-np.array(expected))**2))
    return {'gaussians':3,'parameters':sum(v.size for v in p.values()),'train_views':4,'test_views':2,'pixels_per_view':64,'initial_train_mse':history[0],'final_train_mse':final,'heldout_mse':mse,'training_mean_baseline_mse':baseline,'heldout_psnr':float(-10*np.log10(mse)),'two_child_volume_ratio':2/1.6**3}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
