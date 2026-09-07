"""Original NumPy SSD teaching head; fixed priors, explicit Caffe-style matching profile."""
import numpy as np


def boxes(value):
    a = np.asarray(value, float)
    if a.ndim != 2 or a.shape[1] != 4 or not np.isfinite(a).all() or (a[:,2:] <= a[:,:2]).any():
        raise ValueError('finite N-by-4 xyxy boxes with positive width/height required')
    return a


def default_grid(side, scale, next_scale, ratios=(2.,3.), step=None):
    """Square image; scales and center step are image-normalized; no clipping."""
    step = 1/side if step is None and type(side) is int and side > 0 else step
    if type(side) is not int or side < 1 or step is None:
        raise ValueError('positive integer grid side required')
    if not np.isfinite([scale,next_scale,step]).all() or not 0 < scale < next_scale or step <= 0:
        raise ValueError('finite positive step and increasing scales required')
    if any(not np.isfinite(r) or r <= 1 for r in ratios) or len(set(ratios)) != len(ratios):
        raise ValueError('supply distinct aspect ratios greater than one; reciprocals are added')
    shapes = [(scale,scale), (np.sqrt(scale*next_scale),)*2]
    for ratio in ratios:
        w,h = scale*np.sqrt(ratio), scale/np.sqrt(ratio)
        shapes.extend([(w,h),(h,w)])
    size = np.asarray(shapes)
    row,col = np.indices((side,side))
    centers = (np.stack([col,row],axis=-1)+.5)*step
    return np.concatenate([centers[...,None,:]-size/2,
                           centers[...,None,:]+size/2],axis=-1).reshape(-1,4)


def iou_matrix(first, second):
    a,b = boxes(first),boxes(second)
    area_a = np.prod(a[:,2:]-a[:,:2],axis=1)
    area_b = np.prod(b[:,2:]-b[:,:2],axis=1)
    inter = np.maximum(0,np.minimum(a[:,None,2:],b[None,:,2:])-np.maximum(a[:,None,:2],b[None,:,:2])).prod(axis=-1)
    return inter/(area_a[:,None]+area_b[None,:]-inter)


def match(priors, truth, threshold=.5):
    """Greedy distinct pairs, then per-prior threshold matching; zero-overlap pairs excluded."""
    overlap = iou_matrix(priors,truth)
    count, targets = overlap.shape
    if not np.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError('overlap threshold must lie in [0,1]')
    assigned = np.full(count,-1,dtype=int)
    if count == 0 or targets == 0:
        return assigned,np.zeros(count)
    remaining = np.where(overlap > 1e-6,overlap,-1.)
    for _ in range(min(count,targets)):
        i,j = np.unravel_index(np.argmax(remaining),remaining.shape)
        if remaining[i,j] < 0:
            break
        assigned[i] = j
        remaining[i,:] = -1
        remaining[:,j] = -1
    best = np.argmax(overlap,axis=1)
    quality = overlap[np.arange(count),best]
    eligible = (assigned < 0) & (quality >= threshold) & (quality > 1e-6)
    assigned[eligible] = best[eligible]
    return assigned,quality


def variance_vector(value):
    v = np.asarray(value,float)
    if v.shape != (4,) or not np.isfinite(v).all() or (v <= 0).any():
        raise ValueError('four positive finite offset scale factors required')
    return v


def encode(priors, truth, variance=(.1,.1,.2,.2)):
    d,g,v = boxes(priors),boxes(truth),variance_vector(variance)
    if d.shape != g.shape:
        raise ValueError('one target per supplied prior required')
    ds,gs = d[:,2:]-d[:,:2],g[:,2:]-g[:,:2]
    dc,gc = (d[:,2:]+d[:,:2])/2,(g[:,2:]+g[:,:2])/2
    return np.c_[(gc-dc)/ds,np.log(gs/ds)]/v


def decode(priors, offsets, variance=(.1,.1,.2,.2)):
    d,l,v = boxes(priors),np.asarray(offsets,float),variance_vector(variance)
    if l.shape != d.shape or not np.isfinite(l).all():
        raise ValueError('finite four offsets per prior required')
    ds,dc = d[:,2:]-d[:,:2],(d[:,2:]+d[:,:2])/2
    with np.errstate(over='ignore',invalid='ignore'):
        center = dc+l[:,:2]*v[:2]*ds
        size = ds*np.exp(l[:,2:]*v[2:])
        result = np.c_[center-size/2,center+size/2]
    return boxes(result)


def log_probabilities(logits):
    z = np.asarray(logits,float)
    if z.ndim != 2 or z.shape[1] < 2 or not np.isfinite(z).all():
        raise ValueError('finite P-by-C logits, including background class zero, required')
    shifted = z-z.max(axis=1,keepdims=True)
    return shifted-np.log(np.exp(shifted).sum(axis=1,keepdims=True))


def prepare(priors, truth, target_classes, logits, neg_ratio=3):
    """Freeze matches and hard-negative selection; default thresholds .5, no ignored boxes."""
    d,g = boxes(priors),boxes(truth)
    classes = np.asarray(target_classes)
    lp = log_probabilities(logits)
    if lp.shape[0] != len(d) or classes.shape != (len(g),):
        raise ValueError('target/class or prior/logit count mismatch')
    if len(classes) and (classes.dtype.kind not in 'iu' or (classes < 1).any() or (classes >= lp.shape[1]).any()):
        raise ValueError('target classes must be foreground integer indices')
    if type(neg_ratio) is not int or neg_ratio < 0:
        raise ValueError('nonnegative integer negative-to-positive ratio required')
    assigned,quality = match(d,g)
    positive = np.flatnonzero(assigned >= 0)
    candidates = np.flatnonzero((assigned < 0) & (quality < .5))
    # Larger background cross-entropy first; stable ties retain prior order.
    order = np.argsort(lp[candidates,0],kind='stable')
    negative = candidates[order[:neg_ratio*len(positive)]]
    labels = np.zeros(len(d),dtype=int)
    labels[positive] = classes[assigned[positive]].astype(int)
    targets = np.zeros((len(d),4))
    targets[positive] = encode(d[positive],g[assigned[positive]])
    return {'positive':positive,'negative':negative,'labels':labels,'targets':targets}


def objective(offsets, logits, plan, alpha=1.):
    """Sum selected cross-entropy and positive Smooth L1, divided by positive count."""
    l = np.asarray(offsets,float)
    lp = log_probabilities(logits)
    if l.shape != (len(lp),4) or not np.isfinite(l).all() or not np.isfinite(alpha) or alpha < 0:
        raise ValueError('finite offsets and nonnegative localization weight required')
    pos,neg = plan['positive'],plan['negative']
    dl,dz = np.zeros_like(l),np.zeros_like(lp)
    n = len(pos)
    if n == 0:
        return 0.,{'classification':0.,'localization':0.},dl,dz
    selected = np.r_[pos,neg]
    labels = plan['labels'][selected]
    classification = -lp[selected,labels].sum()/n
    dz[selected] = np.exp(lp[selected])/n
    dz[selected,labels] -= 1/n
    error = l[pos]-plan['targets'][pos]
    magnitude = np.abs(error)
    a = np.minimum(magnitude,1.)
    localization = alpha*np.sum(.5*a*a+(magnitude-a))/n
    dl[pos] = alpha*np.clip(error,-1,1)/n
    parts = {'classification':float(classification),'localization':float(localization)}
    return float(classification+localization),parts,dl,dz


def conv3x3(feature, kernel, bias):
    """HWC input; 3x3xCxO kernels, stride one and zero padding."""
    x,w,b = np.asarray(feature,float),np.asarray(kernel,float),np.asarray(bias,float)
    if x.ndim != 3 or min(x.shape) < 1 or w.ndim != 4 or w.shape[:3] != (3,3,x.shape[2]) or b.shape != (w.shape[3],):
        raise ValueError('incompatible convolution shapes')
    if not all(np.isfinite(a).all() for a in [x,w,b]):
        raise ValueError('finite convolution inputs required')
    padded = np.pad(x,((1,1),(1,1),(0,0)))
    output = np.empty((*x.shape[:2],len(b)))
    for row,col in np.ndindex(x.shape[:2]):
        patch = padded[row:row+3,col:col+3]
        output[row,col] = np.einsum('ijc,ijco->o',patch,w)+b
    return output


def conv_parameter_gradient(feature, output_gradient):
    """Gradient for kernel and bias, holding the provided feature map fixed."""
    x,dy = np.asarray(feature,float),np.asarray(output_gradient,float)
    if x.ndim != 3 or dy.ndim != 3 or x.shape[:2] != dy.shape[:2]:
        raise ValueError('feature/output-gradient grids must match')
    padded = np.pad(x,((1,1),(1,1),(0,0)))
    dw = np.zeros((3,3,x.shape[2],dy.shape[2]))
    for row,col in np.ndindex(x.shape[:2]):
        patch = padded[row:row+3,col:col+3]
        dw += np.einsum('ijc,o->ijco',patch,dy[row,col])
    return dw,dy.sum(axis=(0,1))


if __name__ == '__main__':
    rng = np.random.default_rng(17)
    features = [np.arange(4.).reshape(2,2,1)/4,np.ones((1,1,1))*.5]
    priors = np.concatenate([default_grid(2,.2,.5,(2.,)),default_grid(1,.6,.9,(2.,))])
    anchors,classes = 4,3  # three classes include background
    kernels = [rng.normal(0,.02,(3,3,1,anchors*(4+classes))) for _ in features]
    biases = [np.zeros(anchors*(4+classes)) for _ in features]

    def forward():
        raw = [conv3x3(x,w,b).reshape(-1,4+classes) for x,w,b in zip(features,kernels,biases)]
        joined = np.concatenate(raw)
        return joined[:,:4],joined[:,4:]

    offsets,logits = forward()
    truth = priors[[0]].copy()
    plan = prepare(priors,truth,[1],logits)
    value,parts,dl,dz = objective(offsets,logits,plan)
    gradient = np.concatenate([dl,dz],axis=1)
    cursor = 0
    for i,x in enumerate(features):
        count = x.shape[0]*x.shape[1]*anchors
        dy = gradient[cursor:cursor+count].reshape(*x.shape[:2],-1)
        dw,db = conv_parameter_gradient(x,dy)
        kernels[i] -= .01*dw
        biases[i] -= .01*db
        cursor += count
    print('priors:',len(priors),'positive:',plan['positive'].tolist(),'negative:',plan['negative'].tolist())
    print('loss parts:',{k:round(v,6) for k,v in parts.items()})
    print('fixed-plan loss:',round(value,6),'->',round(objective(*forward(),plan)[0],6))
    print('first decoded box:',np.round(decode(priors,offsets)[0],6).tolist())
