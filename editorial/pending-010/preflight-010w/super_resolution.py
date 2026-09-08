"""Original small SRCNN-style learner, explicit sampling and matched evaluation.

3-1-3 valid convolutions, six channels per hidden layer; complete gradients.
Targets use block averaging, not the original Gaussian/bicubic degradation.
No benchmark, perceptual reconstruction or exact MATLAB bicubic claim.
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


def downsample(x,scale=2):
    x=finite(x);r=count(scale)
    if x.ndim!=4 or x.shape[1]%r or x.shape[2]%r or not x.size:raise ValueError('Nonempty NHWC image with divisible height/width required')
    n,h,w,c=x.shape;return x.reshape(n,h//r,r,w//r,r,c).mean(axis=(2,4))


def downsample_adjoint(y,scale=2):
    y=finite(y);r=count(scale)
    if y.ndim!=4 or not y.size:raise ValueError('Nonempty NHWC image required')
    return np.repeat(np.repeat(y,r,axis=1),r,axis=2)/(r*r)


def cubic_kernel(x,a=-.5):
    t=np.abs(x);return np.where(t<=1,(a+2)*t**3-(a+3)*t**2+1,np.where(t<2,a*t**3-5*a*t**2+8*a*t-4*a,0))


def resize_matrix(length,scale=2,kind='cubic'):
    length=count(length);r=count(scale)
    if kind not in ['nearest','linear','cubic']:raise ValueError('Unknown interpolation method')
    source=(np.arange(length*r)+.5)/r-.5;matrix=np.zeros((length*r,length))
    for row,x in enumerate(source):
        if kind=='nearest':matrix[row,int(np.clip(np.floor(x+.5),0,length-1))]=1;continue
        base=int(np.floor(x));indices=np.array([base,base+1]) if kind=='linear' else np.arange(base-1,base+3)
        weights=np.maximum(0,1-np.abs(x-indices)) if kind=='linear' else cubic_kernel(x-indices)
        # Edge replication accumulates weights that address the same boundary pixel.
        np.add.at(matrix[row],np.clip(indices,0,length-1),weights)
    return matrix


def resize(x,scale=2,kind='cubic'):
    x=finite(x)
    if x.ndim!=4 or not x.size:raise ValueError('Nonempty NHWC image required')
    h=resize_matrix(x.shape[1],scale,kind);w=resize_matrix(x.shape[2],scale,kind)
    return np.einsum('ai,nijc,bj->nabc',h,x,w),(h,w)


def resize_vjp(g,cache):
    h,w=cache;g=finite(g)
    if g.ndim!=4 or g.shape[1:3]!=(len(h),len(w)):raise ValueError('Gradient shape must match resized image')
    return np.einsum('ai,nabc,bj->nijc',h,g,w)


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


def initialize(hidden=6,seed=3):
    h=count(hidden);rng=np.random.default_rng(seed)
    return {'w1':rng.normal(0,.2,(3,3,1,h)),'b1':np.full(h,.1),'w2':rng.normal(0,.2,(1,1,h,h)),
            'b2':np.full(h,.1),'w3':rng.normal(0,.05,(3,3,h,1)),'b3':np.array([.4])}


def forward(x,p):
    if set(p)!={'w1','b1','w2','b2','w3','b3'}:raise ValueError('All three layers required')
    a,c1=convolve(x,p['w1'],p['b1']);b,c2=convolve(np.maximum(a,0),p['w2'],p['b2']);y,c3=convolve(np.maximum(b,0),p['w3'],p['b3'])
    return y,(a,b,c1,c2,c3)


def backward(g,cache):
    a,b,c1,c2,c3=cache;db,w3,b3=convolve_vjp(g,c3);da,w2,b2=convolve_vjp(db*(b>0),c2);dx,w1,b1=convolve_vjp(da*(a>0),c1)
    return {'w1':w1,'b1':b1,'w2':w2,'b2':b2,'w3':w3,'b3':b3},dx


def center_crop(x,border=2):
    x=finite(x);border=count(border,0)
    if x.ndim!=4 or not x.size or min(x.shape[1:3])<=2*border:raise ValueError('Crop must leave a nonempty image')
    return x if border==0 else x[:,border:-border,border:-border,:]


def loss(x,target,p):
    predicted,cache=forward(x,p);target=finite(target,predicted.shape);error=predicted-target
    gradient,dx=backward(2*error/error.size,cache)
    return float(np.mean(error**2)),gradient,dx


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


def train(steps=250,rate=.01):
    steps=count(steps)
    if not np.isfinite(rate) or rate<=0:raise ValueError('Positive finite rate required')
    hr=dataset(24,10);low=downsample(hr);inputs,_=resize(low);targets=center_crop(hr)
    p=initialize();first={k:np.zeros_like(v) for k,v in p.items()};second={k:np.zeros_like(v) for k,v in p.items()};history=[]
    for step in range(1,steps+1):
        value,gradient,_=loss(inputs,targets,p);history.append(value)
        for key in p:
            first[key]=.9*first[key]+.1*gradient[key];second[key]=.999*second[key]+.001*gradient[key]**2
            p[key]-=rate*(first[key]/(1-.9**step))/(np.sqrt(second[key]/(1-.999**step))+1e-8)
    return p,hr,history


def demo():
    p,train_hr,history=train();test=dataset(8,29);low=downsample(test);up,_=resize(low);pred,_=forward(up,p);target=center_crop(test)
    nearest=center_crop(resize(low,kind='nearest')[0]);linear=center_crop(resize(low,kind='linear')[0]);cubic=center_crop(up)
    train_up=resize(downsample(train_hr))[0];final=loss(train_up,center_crop(train_hr),p)[0]
    # Alternating signs cancel within every 2x2 block: distinct HR images, identical observations.
    checker=(-1.)**np.indices((12,12)).sum(axis=0);pair=np.stack([.5+.1*checker,.5-.1*checker])[:,:,:,None]
    ambiguous=downsample(pair);null_difference=float(np.max(np.abs(ambiguous[0]-ambiguous[1])))
    return {'parameters':sum(v.size for v in p.values()),'train_images':24,'test_images':8,'hr_size':12,'lr_size':6,'evaluated_size':8,
            'initial_train_mse':history[0],'final_train_mse':final,'learned':metrics(pred,target),'nearest':metrics(nearest,target),
            'linear':metrics(linear,target),'cubic':metrics(cubic,target),'raw_prediction_range':[float(pred.min()),float(pred.max())],
            'nullspace_observation_difference':null_difference}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
