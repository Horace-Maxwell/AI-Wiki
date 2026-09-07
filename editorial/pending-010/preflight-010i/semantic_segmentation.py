"""Original small fully convolutional pixel classifier, loss, gradients and metrics."""
import numpy as np


def initialize(channels=1,hidden=4,classes=2,seed=4):
    if any(type(n) is not int or n < 1 for n in [channels,hidden,classes]) or classes < 2:
        raise ValueError('positive channel widths and at least two classes required')
    rng=np.random.default_rng(seed)
    return {'kernel':rng.normal(0,np.sqrt(2/(9*channels)),(3,3,channels,hidden)),
            'bias':np.zeros(hidden),'head':rng.normal(0,1/np.sqrt(hidden),(hidden,classes)),
            'head_bias':np.zeros(classes)}


def forward(image,parameters):
    """HWC image -> HWC class logits; zero-padded 3x3 cross-correlation then 1x1 head."""
    x=np.asarray(image,float)
    if x.ndim != 3 or min(x.shape) < 1 or not np.isfinite(x).all():
        raise ValueError('nonempty finite HWC image required')
    kernel,bias,head,head_bias=[np.asarray(parameters[k],float) for k in ['kernel','bias','head','head_bias']]
    if kernel.ndim != 4 or kernel.shape[:3] != (3,3,x.shape[2]) or kernel.shape[3] < 1:
        raise ValueError('3x3 input-by-hidden kernel required')
    hidden=kernel.shape[3]
    if bias.shape != (hidden,) or head.ndim != 2 or head.shape[0] != hidden or head.shape[1] < 2 or head_bias.shape != (head.shape[1],):
        raise ValueError('compatible hidden and class-head shapes required')
    if not all(np.isfinite(a).all() for a in [kernel,bias,head,head_bias]):
        raise ValueError('finite parameters required')
    height,width=x.shape[:2]
    padded=np.pad(x,((1,1),(1,1),(0,0)))
    activation=np.broadcast_to(bias,(height,width,hidden)).copy()
    for dy in range(3):
        for dx in range(3):
            activation+=padded[dy:dy+height,dx:dx+width] @ kernel[dy,dx]
    features=np.maximum(activation,0)
    logits=features @ head+head_bias
    return logits,(padded,activation,features)


def pixel_loss(logits,labels,class_weights=None,ignore=255):
    """Weighted mean CE; all-ignored images explicitly return zero loss/gradient."""
    z,y=np.asarray(logits,float),np.asarray(labels)
    if z.ndim != 3 or min(z.shape) < 1 or z.shape[-1] < 2 or not np.isfinite(z).all():
        raise ValueError('finite HWC logits with at least two classes required')
    if y.shape != z.shape[:2] or y.dtype.kind not in 'iu':
        raise ValueError('integer HW labels required')
    classes=z.shape[-1]
    if type(ignore) is not int or 0 <= ignore < classes:
        raise ValueError('ignore label must be outside the class indices')
    valid=y != ignore
    if ((y[valid] < 0) | (y[valid] >= classes)).any():
        raise ValueError('nonignored targets must be valid class indices')
    weights=np.ones(classes) if class_weights is None else np.asarray(class_weights,float)
    if weights.shape != (classes,) or not np.isfinite(weights).all() or (weights <= 0).any():
        raise ValueError('one positive finite weight per class required')
    gradient=np.zeros_like(z)
    if not valid.any():return 0.,gradient,0
    selected=z[valid];truth=y[valid].astype(int)
    shifted=selected-selected.max(axis=1,keepdims=True)
    logp=shifted-np.log(np.exp(shifted).sum(axis=1,keepdims=True))
    pixel_weights=weights[truth];denominator=pixel_weights.sum()
    loss=-np.sum(pixel_weights*logp[np.arange(len(truth)),truth])/denominator
    residual=np.exp(logp);residual[np.arange(len(truth)),truth]-=1
    gradient[valid]=residual*pixel_weights[:,None]/denominator
    return float(loss),gradient,int(valid.sum())


def backward(cache,parameters,logit_gradient):
    """All parameter gradients plus input gradient; ReLU derivative is zero at zero."""
    padded,activation,features=cache
    dz=np.asarray(logit_gradient,float)
    if dz.shape != (*features.shape[:2],parameters['head'].shape[1]) or not np.isfinite(dz).all():
        raise ValueError('finite logit gradient matching the forward shape required')
    dh=(dz @ parameters['head'].T)*(activation > 0)
    height,width=features.shape[:2]
    grads={'head':np.einsum('hwf,hwc->fc',features,dz),'head_bias':dz.sum(axis=(0,1)),
           'bias':dh.sum(axis=(0,1)),'kernel':np.zeros_like(parameters['kernel'])}
    dpadded=np.zeros_like(padded)
    for dy in range(3):
        for dx in range(3):
            patch=padded[dy:dy+height,dx:dx+width]
            grads['kernel'][dy,dx]=np.einsum('hwc,hwf->cf',patch,dh)
            dpadded[dy:dy+height,dx:dx+width]+=dh @ parameters['kernel'][dy,dx].T
    return grads,dpadded[1:-1,1:-1]


def confusion(truth,prediction,classes,ignore=255):
    """Rows=true class, columns=predicted class; ignored truth contributes no count."""
    y,p=np.asarray(truth),np.asarray(prediction)
    if type(classes) is not int or classes < 1 or type(ignore) is not int or 0 <= ignore < classes:
        raise ValueError('positive class count and out-of-range ignore label required')
    if y.shape != p.shape or y.dtype.kind not in 'iu' or p.dtype.kind not in 'iu':
        raise ValueError('same-shape integer truth and predictions required')
    if ((p < 0) | (p >= classes)).any():raise ValueError('predictions must be valid class indices')
    valid=y != ignore
    if ((y[valid] < 0) | (y[valid] >= classes)).any():raise ValueError('invalid nonignored truth')
    return np.bincount(classes*y[valid].astype(np.int64)+p[valid].astype(np.int64),minlength=classes**2).reshape(classes,classes)


def metrics(histogram):
    """Omit zero-union classes; keep an absent truth class with false positives."""
    h=np.asarray(histogram,float)
    if h.ndim != 2 or h.shape[0] != h.shape[1] or len(h) == 0 or not np.isfinite(h).all() or (h < 0).any() or (h != np.floor(h)).any():
        raise ValueError('nonempty square nonnegative integer counts required')
    union=h.sum(axis=1)+h.sum(axis=0)-np.diag(h)
    iou=np.divide(np.diag(h),union,out=np.full(len(h),np.nan),where=union > 0)
    total=h.sum()
    return {'accuracy':float(np.trace(h)/total) if total else None,
            'class_iou':[float(v) if np.isfinite(v) else None for v in iou],
            'mean_iou':float(iou[union > 0].mean()) if (union > 0).any() else None}


def scene(seed,top,left):
    """Synthetic bright rectangle in noise; labels are generated, not human annotations."""
    mask=np.zeros((9,10),dtype=int);mask[top:top+3,left:left+4]=1
    image=(.1+.8*mask+np.random.default_rng(seed).normal(0,.18,mask.shape))[...,None]
    labels=mask.copy();labels[0]=255
    return image,labels


if __name__ == '__main__':
    image,labels=scene(11,3,3)
    test_image,test_labels=scene(29,4,2)
    parameters=initialize()
    weights=np.array([1.,3.])
    first=pixel_loss(forward(image,parameters)[0],labels,weights)[0]
    for _ in range(120):
        logits,cache=forward(image,parameters)
        loss,dz,count=pixel_loss(logits,labels,weights)
        grads,_=backward(cache,parameters,dz)
        for name in parameters:parameters[name]-=.15*grads[name]
    last=pixel_loss(forward(image,parameters)[0],labels,weights)[0]
    predicted=forward(test_image,parameters)[0].argmax(axis=-1)
    learned=metrics(confusion(test_labels,predicted,2))
    majority=metrics(confusion(test_labels,np.zeros_like(test_labels),2))
    threshold=metrics(confusion(test_labels,(test_image[...,0] > .5).astype(int),2))
    print('training valid pixels:',count,'parameters:',sum(v.size for v in parameters.values()))
    print('weighted training CE:',round(first,6),'->',round(last,6))
    print('held-out confusion:',confusion(test_labels,predicted,2).tolist())
    print('held-out mean IoU:',round(learned['mean_iou'],6))
    print('all-background mean IoU:',round(majority['mean_iou'],6))
    print('intensity-threshold mean IoU:',round(threshold['mean_iou'],6))
