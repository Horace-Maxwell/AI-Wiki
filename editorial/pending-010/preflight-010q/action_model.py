"""Original 24-parameter video classifier and one-class temporal evaluation."""
import json
import numpy as np


def conv3d(x, kernel, bias):
    x,k,b=np.asarray(x,float),np.asarray(kernel,float),np.asarray(bias,float)
    if x.ndim != 4 or k.ndim != 5 or not all(x.shape+k.shape) or x.shape[-1] != k.shape[-2] or b.shape != (k.shape[-1],):
        raise ValueError('Expected THWC input, kthkwCO kernel and O bias')
    if not all(np.isfinite(v).all() for v in [x,k,b]):
        raise ValueError('Nonfinite convolution input')
    shape=tuple(a-c+1 for a,c in zip(x.shape[:3],k.shape[:3]))
    if min(shape)<1:raise ValueError('Kernel exceeds input')
    out=np.empty(shape+(k.shape[-1],))
    kt,kh,kw=k.shape[:3]
    for t,h,w in np.ndindex(shape):
        patch=x[t:t+kt,h:h+kh,w:w+kw]
        out[t,h,w]=np.tensordot(patch,k,axes=((0,1,2,3),(0,1,2,3)))+b
    return out,(x,k)


def conv3d_backward(cache, gradient):
    x,k=cache;dx=np.zeros_like(x);dk=np.zeros_like(k);db=gradient.sum(axis=(0,1,2))
    kt,kh,kw=k.shape[:3]
    for t,h,w in np.ndindex(gradient.shape[:3]):
        g=gradient[t,h,w];patch=x[t:t+kt,h:h+kh,w:w+kw]
        dk+=patch[...,None]*g
        dx[t:t+kt,h:h+kh,w:w+kw]+=np.tensordot(k,g,axes=(-1,0))
    return dx,dk,db


def softmax(logits):
    z=np.asarray(logits,float)
    if not z.size or not np.isfinite(z).all():raise ValueError('Finite logits required')
    e=np.exp(z-z.max(axis=-1,keepdims=True));return e/e.sum(axis=-1,keepdims=True)


def classifier(x, parameters):
    k,b,w,c=parameters
    z,cache=conv3d(x,k,b);a=np.tanh(z);pooled=a.mean(axis=(0,1,2))
    if w.shape != (len(pooled),len(c)) or not np.isfinite(w).all() or not np.isfinite(c).all():
        raise ValueError('Invalid classifier head')
    logits=pooled@w+c
    return logits,(cache,a,pooled,w)


def loss_and_gradients(x, label, parameters):
    logits,cache=classifier(x,parameters)
    if not isinstance(label,(int,np.integer)) or isinstance(label,bool) or not 0 <= label < len(logits):
        raise ValueError('Invalid class label')
    probabilities=softmax(logits)
    shifted=logits-logits.max()
    loss=float(np.log(np.exp(shifted).sum())-shifted[label])
    g=probabilities.copy();g[label]-=1
    cc,a,pooled,w=cache
    dw=np.outer(pooled,g);dc=g
    da=np.broadcast_to((g@w.T)/np.prod(a.shape[:3]),a.shape)
    dx,dk,db=conv3d_backward(cc,da*(1-a*a))
    return loss,probabilities,dx,[dk,db,dw,dc]


def multilabel_bce(logits, target):
    z,y=np.asarray(logits,float),np.asarray(target,float)
    if z.shape != y.shape or not z.size or not np.isfinite(z).all() or not np.isfinite(y).all() or ((y<0)|(y>1)).any():
        raise ValueError('Matching finite logits and targets in [0,1] required')
    probability=np.exp(-np.logaddexp(0,-z))
    loss=np.maximum(z,0)-z*y+np.log1p(np.exp(-np.abs(z)))
    return float(loss.mean()),(probability-y)/z.size


def temporal_iou(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float)
    if a.shape != (2,) or b.shape != (2,) or not np.isfinite(a).all() or not np.isfinite(b).all() or a[1]<=a[0] or b[1]<=b[0]:
        raise ValueError('Positive-duration finite intervals required')
    overlap=max(0.,min(a[1],b[1])-max(a[0],b[0]))
    return float(overlap/((a[1]-a[0])+(b[1]-b[0])-overlap))


def temporal_ap(ground_truth, predictions, threshold=.5):
    """One class, arbitrary videos, stable score ties, continuous intervals.

    Ground truth: (video_id, start, end); predictions add a final score.
    No ignore regions, absent-class averaging or AVA person-box evaluation.
    """
    if not np.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError('IoU threshold must be in (0,1]')
    for row in ground_truth:temporal_iou(row[1:3],row[1:3])
    for row in predictions:
        temporal_iou(row[1:3],row[1:3])
        if not np.isfinite(row[3]):raise ValueError('Nonfinite prediction score')
    order=sorted(range(len(predictions)),key=lambda i:-predictions[i][3])
    matched=set();tp=[];matched_ids=[]
    for i in order:
        video,start,end,score=predictions[i]
        candidates=[(temporal_iou((start,end),row[1:3]),j) for j,row in enumerate(ground_truth) if row[0]==video]
        candidates.sort(key=lambda value:(-value[0],value[1]))
        chosen=next((j for overlap,j in candidates if overlap>=threshold and j not in matched),None)
        tp.append(int(chosen is not None));matched_ids.append(chosen)
        if chosen is not None:matched.add(chosen)
    positives=len(ground_truth)
    if not positives:return {'ap':None,'tp':tp,'order':order,'matched':matched_ids}
    if not tp:return {'ap':0.,'tp':[],'order':[],'matched':[]}
    cumulative=np.cumsum(tp);recall=cumulative/positives;precision=cumulative/np.arange(1,len(tp)+1)
    envelope=np.maximum.accumulate(precision[::-1])[::-1]
    ap=float(np.sum(np.diff(np.r_[0.,recall])*envelope))
    return {'ap':ap,'tp':tp,'order':order,'matched':matched_ids}


def moving_dot():
    video=np.zeros((4,3,5,1))
    for t in range(4):video[t,1,t,0]=1
    return video


def initial_parameters(seed=37):
    rng=np.random.default_rng(seed)
    return [rng.normal(0,.5,(2,2,2,1,2)),np.zeros(2),rng.normal(0,.5,(2,2)),np.zeros(2)]


def demo():
    right=moving_dot();left=right[::-1].copy();params=initial_parameters()
    first=[loss_and_gradients(x,y,params) for x,y in [(right,1),(left,0)]]
    gradients=[sum(result[3][i] for result in first)/2 for i in range(4)]
    updated=[p-.3*g for p,g in zip(params,gradients)]
    second=[loss_and_gradients(x,y,updated) for x,y in [(right,1),(left,0)]]
    # Inflation equality is an interior/valid-window statement here.
    image=np.arange(12,dtype=float).reshape(3,4,1)
    k2=np.arange(1,5,dtype=float).reshape(1,2,2,1,1)
    k3=np.repeat(k2,3,axis=0)/3
    static=np.repeat(image[None],3,axis=0)
    response2=conv3d(image[None],k2,np.zeros(1))[0][0]
    response3=conv3d(static,k3,np.zeros(1))[0][0]
    edge=conv3d(np.pad(static,((1,1),(0,0),(0,0),(0,0))),k3,np.zeros(1))[0][0]
    logits=np.array([[10.,0.],[-4.,0.],[-4.,0.]])
    scores_first=softmax(logits.mean(axis=0));probabilities_first=softmax(logits).mean(axis=0)
    gt=[('v',0.,2.),('v',4.,6.)]
    pred=[('v',0.,2.,.9),('v',0.,2.,.8),('v',4.,6.,.7)]
    return {'right_pixels':right[:,:,:,0].tolist(),'left_pixels':left[:,:,:,0].tolist(),
            'mean_frame_difference':float(np.max(np.abs(right.mean(axis=0)-left.mean(axis=0)))),
            'training':{'parameters':sum(p.size for p in params),'loss_before':float(np.mean([r[0] for r in first])),'loss_after':float(np.mean([r[0] for r in second])),
                        'before_probabilities':[r[1].tolist() for r in first],'after_probabilities':[r[1].tolist() for r in second],
                        'after_predicted_classes':[int(r[1].argmax()) for r in second],'true_classes':[1,0]},
            'inflation':{'valid_max_difference':float(np.max(np.abs(response2-response3))),'zero_padded_first_ratio':float(edge[0,0,0]/response2[0,0,0])},
            'consensus':{'mean_scores_then_softmax':scores_first.tolist(),'softmax_then_mean':probabilities_first.tolist()},
            'duplicate_temporal_detection':temporal_ap(gt,pred),
            'long_interval_tiou':temporal_iou((0.,10.),(2.,4.)),
            'multilabel_zero_logits_loss':multilabel_bce([0.,0.,0.],[1.,1.,0.])[0]}


if __name__ == '__main__':
    print(json.dumps({k:v for k,v in demo().items() if not k.endswith('_pixels')},indent=2))
