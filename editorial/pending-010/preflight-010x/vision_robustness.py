"""Original complete small vision model and declared robustness evaluations.

Custom synthetic corruptions, reference-normalized errors, sequence stability,
calibration and a white-box Linf candidate pool. No ImageNet or certified claim.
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


def evaluate(x,labels,p):
    logits=forward(x,p)[0];value,_=cross_entropy(logits,labels)
    return {'accuracy':float(np.mean(logits.argmax(axis=1)==labels)),'cross_entropy':value}


def train(steps=120,shift=True):
    steps=count(steps);x,labels=dataset(40,11);p=initialize();rng=np.random.default_rng(17);history=[]
    first={k:np.zeros_like(v) for k,v in p.items()};second={k:np.zeros_like(v) for k,v in p.items()}
    for step in range(1,steps+1):
        images=np.array([translate(x[i:i+1],*rng.integers(-2,3,2))[0] for i in range(len(x))]) if shift else x
        logits,cache=forward(images,p);value,g=cross_entropy(logits,labels);grads,_=backward(g,cache);history.append(value)
        for key in p:
            first[key]=.9*first[key]+.1*grads[key];second[key]=.999*second[key]+.001*grads[key]**2
            p[key]-=.01*(first[key]/(1-.9**step))/(np.sqrt(second[key]/(1-.999**step))+1e-8)
    return p,history


def corruption(x,kind,severity,rng):
    x=finite(x);level=count(severity)
    if x.ndim!=4 or x.shape[1:]!=(8,8,1) or not len(x) or level>3:raise ValueError('Synthetic images and severity 1..3 required')
    if kind=='noise':return np.clip(x+rng.normal(0,.08*level,x.shape),0,1)
    if kind=='contrast':return .5+(x-.5)/(1+level)
    if kind=='blur':
        padded=np.pad(x,((0,0),(1,1),(1,1),(0,0)),mode='reflect')
        blurred=sum(padded[:,i:i+8,j:j+8] for i in range(3) for j in range(3))/9
        return (1-level/3)*x+level/3*blurred
    raise ValueError('Unknown synthetic corruption')


def corruption_errors(errors,reference,clean=None,reference_clean=None):
    errors=finite(errors);reference=finite(reference,errors.shape)
    if errors.ndim!=2 or not errors.size or np.any((errors<0)|(errors>1)|(reference<0)|(reference>1)):raise ValueError('Type x severity error rates in [0,1] required')
    denominator=reference.sum(axis=1)
    if np.any(denominator<=0):raise ValueError('Reference severity sum must be positive')
    ce=errors.sum(axis=1)/denominator;result={'per_type_ce':ce.tolist(),'mean_ce':float(ce.mean()),'raw_mean_error':float(errors.mean())}
    if clean is not None or reference_clean is not None:
        if clean is None or reference_clean is None or not np.isfinite([clean,reference_clean]).all() or not 0<=clean<=1 or not 0<=reference_clean<=1:raise ValueError('Both clean error rates required')
        # Paper single-clean-subtraction convention, generalized to the supplied severity count.
        denom=denominator-reference_clean
        if np.any(denom<=0):raise ValueError('Relative reference denominator must be positive')
        relative=(errors.sum(axis=1)-clean)/denom
        result['paper_relative_ce']=relative.tolist();result['paper_relative_mean_ce']=float(relative.mean())
    return result


def flip_probability(predictions,comparison='adjacent'):
    predictions=np.asarray(predictions)
    if predictions.ndim!=2 or predictions.shape[1]<2 or not predictions.size or not np.issubdtype(predictions.dtype,np.integer):raise ValueError('Integer sequence x time predictions required')
    if comparison=='adjacent':reference=predictions[:,:-1]
    elif comparison=='clean-reference':reference=predictions[:,:1]
    else:raise ValueError('Unknown sequence comparison')
    return float(np.mean(predictions[:,1:]!=reference))


def calibration(logits,labels,bins=5):
    bins=count(bins);logits=finite(logits);nll,_=cross_entropy(logits,labels);labels=np.asarray(labels)
    probabilities=np.exp(log_probabilities(logits));pred=probabilities.argmax(axis=1);confidence=probabilities.max(axis=1);correct=pred==labels
    indices=np.minimum((confidence*bins).astype(int),bins-1);ece=0.;rows=[]
    for i in range(bins):
        mask=indices==i;n=int(mask.sum())
        if n:
            accuracy=float(correct[mask].mean());conf=float(confidence[mask].mean());ece+=n/len(labels)*abs(conf-accuracy)
            rows.append({'bin':i,'count':n,'accuracy':accuracy,'confidence':conf})
    onehot=np.eye(logits.shape[1])[labels]
    return {'accuracy':float(correct.mean()),'nll':nll,'brier_sum_over_classes':float(np.mean(np.sum((probabilities-onehot)**2,axis=1))),'ece':float(ece),'bins':bins,'nonempty_bins':rows}


def per_image_loss_and_gradient(x,labels,p):
    """Individual losses, gradient of their mean, and predicted classes."""
    logits,cache=forward(x,p);_,g=cross_entropy(logits,labels);_,dx=backward(g,cache)
    logp=log_probabilities(logits)
    return -logp[np.arange(len(labels)),labels],dx,logits.argmax(axis=1)


def project(candidate,original,epsilon):
    original=finite(original);candidate=finite(candidate,original.shape)
    if not np.isfinite(epsilon) or not 0<=epsilon<=1 or np.any((original<0)|(original>1)):raise ValueError('Pixel-domain input and epsilon in [0,1] required')
    return np.clip(candidate,np.maximum(0,original-epsilon),np.minimum(1,original+epsilon))


def attack_pool(x,labels,p,epsilon=.2,steps=12,restarts=3,step_size=.04,seed=31):
    x=finite(x);steps=count(steps);restarts=count(restarts)
    if not np.isfinite(step_size) or step_size<=0:raise ValueError('Positive finite step size required')
    project(x,x,epsilon);best=x.copy();best_loss,gradient,pred=per_image_loss_and_gradient(x,labels,p);wrong=pred!=labels;history=[float(best_loss.mean())]
    def consider(candidate):
        nonlocal best,best_loss,wrong
        values,_,prediction=per_image_loss_and_gradient(candidate,labels,p);improved=values>best_loss
        best[improved]=candidate[improved];best_loss=np.maximum(best_loss,values);wrong|=prediction!=labels;history.append(float(best_loss.mean()))
    # Include clean and FGSM candidates before random-start PGD, keeping all observed failures.
    fgsm=project(x+epsilon*np.sign(gradient),x,epsilon);consider(fgsm);fgsm_wrong=per_image_loss_and_gradient(fgsm,labels,p)[2]!=labels
    rng=np.random.default_rng(seed)
    for _ in range(restarts):
        candidate=project(x+rng.uniform(-epsilon,epsilon,x.shape),x,epsilon);consider(candidate)
        for _ in range(steps):
            _,g,_=per_image_loss_and_gradient(candidate,labels,p);candidate=project(candidate+step_size*np.sign(g),x,epsilon);consider(candidate)
    return best,{'candidate_pool_robust_accuracy':float(np.mean(~wrong)),'fgsm_accuracy':float(np.mean(~fgsm_wrong)),
                 'found_wrong':wrong.tolist(),'best_loss_trace':history,'max_linf':float(np.max(np.abs(best-x))),
                 'candidates_per_image':len(history),'note':'Clean + FGSM + random-start PGD candidates. Observed robust accuracy is an upper bound on true worst-case robust accuracy, not a certificate.'}


def demo():
    x,labels=dataset(80,29,spread=2);results={}
    for mode in [False,True]:
        p,history=train(shift=mode);clean=calibration(forward(x,p)[0],labels);rng=np.random.default_rng(37);errors=[]
        for kind in ['noise','contrast','blur']:
            errors.append([1-evaluate(corruption(x,kind,level,rng),labels,p)['accuracy'] for level in [1,2,3]])
        normalized=corruption_errors(errors,np.full((3,3),.5),1-clean['accuracy'],.5)
        sequence_source,_=dataset(80,47)
        sequence=np.stack([forward(translate(sequence_source,0,dx),p)[0].argmax(axis=1) for dx in [-2,-1,0,1,2]],axis=1)
        noisy=corruption(x,'noise',3,np.random.default_rng(43));noisy_calibration=calibration(forward(noisy,p)[0],labels)
        best,attack=attack_pool(x,labels,p)
        results['shift_trained' if mode else 'center_trained']={'clean_shifted_distribution':clean,'corruption_types':['noise','contrast','blur'],
            'severity_errors':errors,'reference_normalized':normalized,'translation_flip_probability':flip_probability(sequence),
            'noisy_calibration':noisy_calibration,'attack':attack,'first_last_training_ce':[history[0],history[-1]]}
    return {'parameters':sum(v.size for v in initialize().values()),'train_images':40,'test_images':80,'severity_levels':3,
            'sequence_source_seed':47,'sequence_sources_are_centered':True,'epsilon_in_pixel_units':.2,'pgd_steps':12,'pgd_restarts':3,'pgd_step_size':.04,'results':results,
            'scope':'Custom 8x8 bar data, three synthetic corruption types. Reference is constant-class prediction (error 0.5), not AlexNet. No ImageNet-C/P reproduction, physical threat claim or robustness certificate.'}


if __name__=='__main__':print(json.dumps(demo(),indent=2))
