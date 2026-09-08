"""Original 330-parameter visual classifier with label-aware teaching augmentation.

Synthetic bars, custom restricted operators and complete parameter/input gradients.
AugMix-style mixing and full three-view JS loss; not the paper operation pool,
RandAugment search implementation or ImageNet benchmark reproduction.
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


def dataset(number,seed,spread=0):
    n=count(number);s=count(spread,0)
    if s>2:raise ValueError('This bar generator supports spread at most two')
    rng=np.random.default_rng(seed);labels=np.arange(n)%2;images=np.full((n,8,8,1),.12)
    for i,label in enumerate(labels):
        row,col=np.array([3,3])+rng.integers(-s,s+1,size=2)
        if label==0:images[i,max(0,row-2):min(8,row+3),col,0]=rng.uniform(.7,.95)
        else:images[i,row,max(0,col-2):min(8,col+3),0]=rng.uniform(.7,.95)
    return np.clip(images+rng.normal(0,.015,images.shape),0,1),labels


def translate(x,dy,dx):
    x=finite(x)
    if x.ndim!=4 or not x.size:raise ValueError('Nonempty NHWC images required')
    for value in [dy,dx]:
        if isinstance(value,(bool,np.bool_)) or not isinstance(value,(int,np.integer)):raise ValueError('Integer shifts required')
    h,w=x.shape[1:3];out=np.zeros_like(x)
    if abs(dy)>=h or abs(dx)>=w:return out
    sy=slice(max(0,-dy),min(h,h-dy));sx=slice(max(0,-dx),min(w,w-dx))
    ty=slice(max(0,dy),min(h,h+dy));tx=slice(max(0,dx),min(w,w+dx))
    out[:,ty,tx]=x[:,sy,sx];return out


def flip_annotations(image,mask,boxes):
    image=finite(image);mask=np.asarray(mask);boxes=finite(boxes)
    if image.ndim!=3 or mask.shape!=image.shape[:2] or boxes.ndim!=2 or boxes.shape[1]!=4:raise ValueError('HWC image, HW mask and N x 4 boxes required')
    if not np.issubdtype(mask.dtype,np.integer):raise ValueError('Categorical mask must use integer IDs')
    width=image.shape[1];height=image.shape[0]
    if np.any(boxes[:,2:]<boxes[:,:2]) or np.any(boxes<0) or np.any(boxes[:,[0,2]]>width) or np.any(boxes[:,[1,3]]>height):raise ValueError('Half-open boxes must lie inside the image')
    flipped=boxes.copy();flipped[:,0]=width-boxes[:,2];flipped[:,2]=width-boxes[:,0]
    return image[:,::-1].copy(),mask[:,::-1].copy(),flipped


def augment(x,labels,rng,mode='shift',magnitude=2):
    x=finite(x);labels=np.asarray(labels);m=count(magnitude,0)
    if x.ndim!=4 or labels.shape!=(len(x),) or not np.isin(labels,[0,1]).all() or m>2:raise ValueError('Binary paired images and magnitude in 0..2 required')
    if mode not in ['none','shift','wrong90','right90']:raise ValueError('Unknown augmentation mode')
    out=x.copy();target=labels.copy()
    for i in range(len(x)):
        if mode=='shift':out[i]=translate(x[i:i+1],*rng.integers(-m,m+1,2))[0]
        if mode in ['wrong90','right90'] and rng.random()<.5:
            out[i]=np.rot90(x[i],axes=(0,1))
            if mode=='right90':target[i]=1-target[i]
    return out,target


def mixed_views(x,rng,width=3,max_depth=3,magnitude=1):
    x=finite(x);width=count(width);depth=count(max_depth);mag=count(magnitude,0)
    if x.ndim!=4 or not x.size or width>8 or depth>3 or mag>2:raise ValueError('Small NHWC mixing configuration required')
    output=np.zeros_like(x)
    for i in range(len(x)):
        weights=rng.dirichlet(np.ones(width));mix=rng.beta(1,1);combined=np.zeros_like(x[i])
        for weight in weights:
            chain=x[i:i+1].copy()
            for _ in range(rng.integers(1,depth+1)):
                op=rng.integers(3)
                if op==0:chain=translate(chain,0,int(rng.integers(-mag,mag+1)))
                elif op==1:chain=translate(chain,int(rng.integers(-mag,mag+1)),0)
                else:chain=chain[:,:,::-1,:].copy()
            combined+=weight*chain[0]
        output[i]=mix*x[i]+(1-mix)*combined
    return output


def initialize(seed=7):
    rng=np.random.default_rng(seed)
    return {'conv':rng.normal(0,.15,(3,3,1,4)),'bias':np.full(4,.1),'head':rng.normal(0,.08,(144,2)),'output_bias':np.zeros(2)}


def forward(x,p):
    x=finite(x)
    if x.ndim!=4 or x.shape[1:]!=(8,8,1) or not len(x):raise ValueError('N x 8 x 8 x 1 input required')
    if set(p)!={'conv','bias','head','output_bias'}:raise ValueError('All classifier parameter arrays required')
    head=finite(p['head'],(144,2));bias=finite(p['output_bias'],(2,))
    activations,cache=convolve(x,finite(p['conv'],(3,3,1,4)),finite(p['bias'],(4,)))
    features=np.maximum(activations,0).reshape(len(x),-1)
    return features@head+bias,(activations,features,cache,head)


def backward(g,cache):
    a,features,conv,head=cache;g=finite(g,(len(features),2));dh=(g@head.T).reshape(a.shape)*(a>0)
    dx,dw,db=convolve_vjp(dh,conv)
    return {'conv':dw,'bias':db,'head':features.T@g,'output_bias':g.sum(axis=0)},dx


def log_probabilities(logits):
    logits=finite(logits)
    if logits.ndim<2 or logits.shape[-1]<2 or not logits.size:raise ValueError('Nonempty logits with at least two classes required')
    shifted=logits-logits.max(axis=-1,keepdims=True)
    return shifted-np.log(np.exp(shifted).sum(axis=-1,keepdims=True))


def cross_entropy(logits,labels):
    logits=finite(logits);labels=np.asarray(labels)
    if logits.ndim!=2 or labels.shape!=(len(logits),) or not np.issubdtype(labels.dtype,np.integer) or np.any(labels<0) or np.any(labels>=logits.shape[-1]):raise ValueError('Integer class labels required')
    logp=log_probabilities(logits);gradient=np.exp(logp);gradient[np.arange(len(labels)),labels]-=1
    return float(-logp[np.arange(len(labels)),labels].mean()),gradient/len(labels)


def js_loss(logits):
    logits=finite(logits)
    if logits.ndim!=3 or not logits.size:raise ValueError('Views x batch x classes required')
    logp=log_probabilities(logits);prob=np.exp(logp);shift=logp.max(axis=0,keepdims=True)
    logmean=shift[0]+np.log(np.exp(logp-shift).mean(axis=0));ratio=logp-logmean
    value=float(np.sum(prob*ratio)/np.prod(logits.shape[:2]))
    u=ratio/np.prod(logits.shape[:2]);gradient=prob*(u-np.sum(prob*u,axis=-1,keepdims=True))
    return value,gradient


def loss(views,labels,p,consistency=0.):
    if not len(views) or not np.isfinite(consistency) or consistency<0:raise ValueError('Views and nonnegative consistency weight required')
    outputs=[forward(x,p) for x in views];stack=np.array([a for a,_ in outputs]);value,g=cross_entropy(stack[0],labels)
    js,djs=js_loss(stack);allg=consistency*djs;allg[0]+=g;grads={k:np.zeros_like(v) for k,v in p.items()};inputs=[]
    for derivative,(_,cache) in zip(allg,outputs):
        local,dx=backward(derivative,cache);inputs.append(dx)
        for key in p:grads[key]+=local[key]
    return value+consistency*js,grads,inputs


def evaluate(x,labels,p):
    logits=forward(x,p)[0];value,_=cross_entropy(logits,labels)
    return {'accuracy':float(np.mean(logits.argmax(axis=1)==labels)),'cross_entropy':value}


def train(mode='none',steps=120,magnitude=2,consistency=2.):
    steps=count(steps)
    if mode not in ['none','shift','wrong90','right90','mixed']:raise ValueError('Unknown training mode')
    x,y=dataset(40,11);p=initialize();rng=np.random.default_rng(17)
    first={k:np.zeros_like(v) for k,v in p.items()};second={k:np.zeros_like(v) for k,v in p.items()};history=[]
    for step in range(1,steps+1):
        if mode=='mixed':views=[x,mixed_views(x,rng,magnitude=1),mixed_views(x,rng,magnitude=1)];labels=y;weight=consistency
        else:
            image,labels=augment(x,y,rng,mode,magnitude);views=[image];weight=0
        value,grads,_=loss(views,labels,p,weight);history.append(value)
        for key in p:
            first[key]=.9*first[key]+.1*grads[key];second[key]=.999*second[key]+.001*grads[key]**2
            p[key]-=.01*(first[key]/(1-.9**step))/(np.sqrt(second[key]/(1-.999**step))+1e-8)
    return p,history


def demo():
    clean,labels=dataset(80,23);shifted,shift_labels=dataset(80,29,spread=2);results={}
    for mode in ['none','shift','wrong90','right90','mixed']:
        p,history=train(mode)
        results[mode]={'clean':evaluate(clean,labels,p),'shifted':evaluate(shifted,shift_labels,p),'rotated_with_correct_labels':evaluate(np.rot90(clean,axes=(1,2)),1-labels,p),'first_last_training_objective':[history[0],history[-1]]}
    return {'parameters':sum(v.size for v in initialize().values()),'train_images':40,'test_images_per_condition':80,'training_steps':120,'results':results,
            'notes':'Same initial parameters and source training images; mode-specific training randomness/objectives. Test seeds fixed; no hyperparameter selection on these tests. Mixed uses restricted shifts/flips, not the AugMix paper operation pool. Wrong90 intentionally retains incorrect orientation labels.'}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
