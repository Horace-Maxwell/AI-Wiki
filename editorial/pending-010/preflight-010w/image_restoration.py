"""Original tiny residual denoiser and circular inverse-problem solvers.

All 233 CNN parameters differentiated; calibrated population BN inference.
A quadratic-prior solution is explicit. Learned plug-in iterations are a separate
experiment, not a claim that this CNN is a proximal map or converges in general.
"""
import json
import numpy as np

def finite(x,shape=None):
    x=np.asarray(x,dtype=float)
    if not np.isfinite(x).all() or (shape is not None and x.shape!=shape):raise ValueError('Finite matching arrays required')
    return x

def count(n,minimum=1):
    if isinstance(n,(bool,np.bool_)) or not isinstance(n,(int,np.integer)) or not minimum<=n<=4096:raise ValueError('Integer count out of range')
    return int(n)

def convolve(x,w,b):
    x=finite(x);w=finite(w);b=finite(b)
    if x.ndim!=4 or w.ndim!=4 or b.shape!=(w.shape[3],) or x.shape[-1]!=w.shape[2] or not x.size:raise ValueError('NHWC image and HWIO kernel required')
    kh,kw,ci,co=w.shape;n,h,width,_=x.shape;oh=h-kh+1;ow=width-kw+1
    if min(kh,kw,ci,co,oh,ow)<1:raise ValueError('Kernel does not fit input')
    patches=np.stack([x[:,i:i+oh,j:j+ow,:] for i in range(kh) for j in range(kw)],axis=-2)
    result=patches.reshape(-1,kh*kw*ci)@w.reshape(-1,co)+b
    return result.reshape(n,oh,ow,co),(x,w,patches)

def convolve_vjp(g,cache):
    x,w,patches=cache;n,oh,ow=patches.shape[:3];kh,kw,ci,co=w.shape;g=finite(g,(n,oh,ow,co))
    flat=g.reshape(-1,co);dw=(patches.reshape(-1,kh*kw*ci).T@flat).reshape(w.shape);db=flat.sum(axis=0)
    dp=(flat@w.reshape(-1,co).T).reshape(n,oh,ow,kh*kw,ci);dx=np.zeros_like(x)
    for i in range(kh):
        for j in range(kw):dx[:,i:i+oh,j:j+ow,:]+=dp[:,:,:,i*kw+j,:]
    return dx,dw,db

def dataset(number,seed,size=12):
    n=count(number);size=count(size,6)
    if size%2:raise ValueError('Even HR size required')
    rng=np.random.default_rng(seed);yy,xx=np.mgrid[:size,:size]/size;images=[]
    for _ in range(n):
        image=np.full((size,size),.25)
        for j in range(3):
            cx,cy=rng.uniform(.1,.9,2);sx,sy=rng.uniform(.12,.3,2)
            image+=rng.uniform(-.15,.35)*np.exp(-.5*((xx-cx)**2/sx**2+(yy-cy)**2/sy**2))
        image+=rng.uniform(-.05,.05)*xx+rng.uniform(-.05,.05)*yy
        images.append(np.clip(image,0,1))
    return np.array(images)[:,:,:,None]

def metrics(prediction,target):
    prediction=finite(prediction);target=finite(target,prediction.shape)
    if prediction.ndim!=4 or not prediction.size:raise ValueError('Nonempty NHWC paired images required')
    mse=float(np.mean((prediction-target)**2));each=np.mean((prediction-target)**2,axis=(1,2,3))
    with np.errstate(divide='ignore'):
        return {'mse':mse,'psnr_from_global_mse':float(-10*np.log10(mse)),'mean_image_psnr':float(np.mean(-10*np.log10(each)))}

def same_convolution(x,w,b):
    if w.shape[:2]!=(3,3):raise ValueError('This denoiser uses 3x3 kernels')
    return convolve(np.pad(x,((0,0),(1,1),(1,1),(0,0))),w,b)


def same_vjp(g,cache):
    dx,dw,db=convolve_vjp(g,cache);return dx[:,1:-1,1:-1],dw,db


def batch_norm(x,gamma,beta,statistics=None):
    x=finite(x)
    if x.ndim!=4 or not x.size:raise ValueError('Nonempty NHWC activations required')
    gamma=finite(gamma,(x.shape[-1],));beta=finite(beta,gamma.shape)
    mean=x.mean(axis=(0,1,2)) if statistics is None else finite(statistics['mean'],gamma.shape)
    variance=x.var(axis=(0,1,2)) if statistics is None else finite(statistics['variance'],gamma.shape)
    if np.any(variance<0):raise ValueError('Nonnegative variance required')
    inverse=1/np.sqrt(variance+1e-5);normalized=(x-mean)*inverse
    return normalized*gamma+beta,(normalized,inverse,gamma,statistics is None),{'mean':mean,'variance':variance}


def batch_norm_vjp(g,cache):
    normalized,inverse,gamma,training=cache;g=finite(g,normalized.shape);dx=g*gamma;axes=(0,1,2)
    if training:dx-=dx.mean(axis=axes)+normalized*np.mean(dx*normalized,axis=axes)
    return dx*inverse,np.sum(g*normalized,axis=axes),np.sum(g,axis=axes)


def initialize(seed=4):
    rng=np.random.default_rng(seed);h=4
    return {'w1':rng.normal(0,.15,(3,3,1,h)),'b1':np.full(h,.1),'w2':rng.normal(0,.15,(3,3,h,h)),
            'b2':np.zeros(h),'gamma':np.ones(h),'beta':np.zeros(h),'w3':rng.normal(0,.015,(3,3,h,1)),'b3':np.zeros(1)}


def forward(y,p,statistics=None):
    if set(p)!={'w1','b1','w2','b2','gamma','beta','w3','b3'}:raise ValueError('All CNN parameter arrays required')
    y=finite(y);a,c1=same_convolution(y,p['w1'],p['b1']);b,c2=same_convolution(np.maximum(a,0),p['w2'],p['b2'])
    normalized,bnc,stats=batch_norm(b,p['gamma'],p['beta'],statistics);residual,c3=same_convolution(np.maximum(normalized,0),p['w3'],p['b3'])
    return residual,(a,normalized,c1,c2,c3,bnc),stats


def backward(g,cache):
    a,normalized,c1,c2,c3,bnc=cache;dn,w3,b3=same_vjp(g,c3);db,gamma,beta=batch_norm_vjp(dn*(normalized>0),bnc)
    da,w2,b2=same_vjp(db,c2);dy,w1,b1=same_vjp(da*(a>0),c1)
    return {'w1':w1,'b1':b1,'w2':w2,'b2':b2,'gamma':gamma,'beta':beta,'w3':w3,'b3':b3},dy


def denoise(y,p,statistics):
    return y-forward(y,p,statistics)[0]


def train(steps=160,sigma=.08):
    steps=count(steps)
    if not np.isfinite(sigma) or sigma<=0:raise ValueError('Positive finite noise standard deviation required')
    clean=dataset(24,41);rng=np.random.default_rng(42);p=initialize();first={k:np.zeros_like(v) for k,v in p.items()};second={k:np.zeros_like(v) for k,v in p.items()};history=[]
    for step in range(1,steps+1):
        noise=rng.normal(0,sigma,clean.shape);noisy=clean+noise;prediction,cache,_=forward(noisy,p);error=prediction-noise
        history.append(float(np.mean(error**2)));gradient,_=backward(2*error/error.size,cache)
        for key in p:
            first[key]=.9*first[key]+.1*gradient[key];second[key]=.999*second[key]+.001*gradient[key]**2
            p[key]-=.008*(first[key]/(1-.9**step))/(np.sqrt(second[key]/(1-.999**step))+1e-8)
    # Explicit post-training population calibration, using training images only.
    calibration=clean+np.random.default_rng(43).normal(0,sigma,clean.shape);_,_,statistics=forward(calibration,p)
    return p,statistics,clean,history


def transfer(kernel,shape):
    kernel=finite(kernel)
    if kernel.ndim!=2 or min(kernel.shape)<1 or any(n%2==0 for n in kernel.shape):raise ValueError('Odd nonempty 2D kernel required')
    if len(shape)!=2 or any(not isinstance(n,(int,np.integer)) or isinstance(n,(bool,np.bool_)) or n<1 for n in shape):raise ValueError('Two positive image dimensions required')
    if any(k>n for k,n in zip(kernel.shape,shape)):raise ValueError('Kernel must fit image')
    canvas=np.zeros(shape);canvas[:kernel.shape[0],:kernel.shape[1]]=kernel
    canvas=np.roll(canvas,(-(kernel.shape[0]//2),-(kernel.shape[1]//2)),axis=(0,1))
    return np.fft.fft2(canvas)


def blur(x,kernel,adjoint=False):
    x=finite(x)
    if x.ndim!=4 or not x.size:raise ValueError('Nonempty NHWC image required')
    h=transfer(kernel,x.shape[1:3]);h=h.conj() if adjoint else h
    return np.fft.ifft2(np.fft.fft2(x,axes=(1,2))*h[None,:,:,None],axes=(1,2)).real


def data_step(y,z,kernel,mu):
    y=finite(y);z=finite(z,y.shape)
    if y.ndim!=4 or not y.size or not np.isfinite(mu) or mu<=0:raise ValueError('Images and positive penalty required')
    h=transfer(kernel,y.shape[1:3]);fy=np.fft.fft2(y,axes=(1,2));fz=np.fft.fft2(z,axes=(1,2))
    solution=(h.conj()[None,:,:,None]*fy+mu*fz)/(np.abs(h)[None,:,:,None]**2+mu)
    return np.fft.ifft2(solution,axes=(1,2)).real


def laplacian_spectrum(shape):
    h,w=shape
    return 4*np.sin(np.pi*np.arange(h)/h)[:,None]**2+4*np.sin(np.pi*np.arange(w)/w)[None,:]**2


def quadratic_restore(y,kernel,weight=.02):
    y=finite(y)
    if y.ndim!=4 or not y.size or not np.isfinite(weight) or weight<=0:raise ValueError('Image and positive prior weight required')
    h=transfer(kernel,y.shape[1:3]);denom=np.abs(h)**2+weight*laplacian_spectrum(y.shape[1:3])
    if denom.min()<1e-14:raise ValueError('Unidentifiable frequency under this prior')
    solution=h.conj()[None,:,:,None]*np.fft.fft2(y,axes=(1,2))/denom[None,:,:,None]
    return np.fft.ifft2(solution,axes=(1,2)).real


def learned_restore(y,kernel,p,statistics,steps=12,mu=.3):
    steps=count(steps);z=finite(y).copy();history=[]
    for _ in range(steps):
        x=data_step(y,z,kernel,mu);z=denoise(x,p,statistics)
        history.append(float(np.mean((blur(z,kernel)-y)**2)))
    return z,history



def denoiser_jacobian(y,p,statistics):
    y=finite(y)
    if y.ndim!=4 or y.shape[0]!=1 or not y.size or y.size>64:raise ValueError('One small probe with at most 64 scalars required')
    _,cache,_=forward(y,p,statistics);jacobian=np.empty((y.size,y.size))
    for i in range(y.size):
        basis=np.zeros_like(y);basis.ravel()[i]=1
        _,dr=backward(basis,cache);jacobian[i]=basis.ravel()-dr.ravel()
    return jacobian


def demo():
    p,statistics,clean,history=train();test=dataset(8,61);rng=np.random.default_rng(62);noisy=test+rng.normal(0,.08,test.shape)
    prediction=denoise(noisy,p,statistics);kernel=np.array([[0.,.05,.05],[.1,.35,.1],[.05,.1,.2]])
    degraded=blur(test,kernel)+rng.normal(0,.02,test.shape);ridge=quadratic_restore(degraded,kernel);restored,trace=learned_restore(degraded,kernel,p,statistics)
    jacobian=denoiser_jacobian(noisy[:1,:4,:4],p,statistics)
    return {'parameters':sum(v.size for v in p.values()),'train_images':24,'test_images':8,'pixels_per_image':144,
            'training_noise_sigma':.08,'deblurring_noise_sigma':.02,'first_batch_residual_mse':history[0],'last_batch_residual_mse':history[-1],
            'noisy':metrics(noisy,test),'denoised':metrics(prediction,test),'blurred_noisy':metrics(degraded,test),
            'quadratic_prior':metrics(ridge,test),'learned_plugin':metrics(restored,test),'plugin_data_residual_first_last':[trace[0],trace[-1]],'probe_jacobian_asymmetry':float(np.max(np.abs(jacobian-jacobian.T))),'probe_jacobian_operator_norm':float(np.linalg.norm(jacobian,2))}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
