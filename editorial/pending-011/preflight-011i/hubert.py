"""Offline cluster targets and a tiny masked cosine head; not HuBERT inference."""
import json
import numpy as np


def real(values, ndim):
    raw = np.asarray(values)
    if raw.ndim != ndim or raw.dtype.kind not in 'fiu':
        raise ValueError('Real numeric array of the declared rank required')
    x = raw.astype(float)
    if not np.isfinite(x).all() or np.max(np.abs(x), initial=0) > 20:
        raise ValueError('Finite entries within +/-20 required')
    return x


def labels_for(values, count, classes):
    y = np.asarray(values)
    if y.shape != (count,) or y.dtype.kind not in 'iu' or not ((y >= 0) & (y < classes)).all():
        raise ValueError('One valid integer class per frame required')
    return y.astype(int)


def mask_for(values, count):
    mask = np.asarray(values)
    if mask.shape != (count,) or mask.dtype.kind != 'b':
        raise ValueError('An explicit Boolean frame mask is required')
    return mask


def cluster(values, initial_centers, iterations=6):
    x, centers = real(values, 2), real(initial_centers, 2)
    if not (1 <= len(x) <= 32 and 1 <= x.shape[1] <= 8 and 1 <= len(centers) <= min(6,len(x))) or centers.shape[1] != x.shape[1]:
        raise ValueError('Bounded observations and matching cluster centers required')
    if type(iterations) is not int or not 0 <= iterations <= 16:
        raise ValueError('Use 0..16 Lloyd iterations')
    centers = centers.copy(); history=[]; assignments=[]
    for step in range(iterations+1):
        distance = ((x[:,None,:]-centers[None,:,:])**2).sum(axis=-1)
        labels = np.argmin(distance, axis=1)
        history.append(float(distance[np.arange(len(x)),labels].sum()))
        assignments.append(labels.copy())
        if step < iterations:
            for k in range(len(centers)):
                if np.any(labels == k): centers[k] = x[labels == k].mean(axis=0)
                # An empty cluster retains its previous center.
    return dict(centers=centers, labels=labels, inertia=history,
                assignments=assignments, tie_policy='lowest center index')


def masked_context(values, mask, radius=2):
    x = real(values, 2)
    if not (1 <= len(x) <= 32 and 1 <= x.shape[1] <= 8) or type(radius) is not int or not 1 <= radius <= 4:
        raise ValueError('Use a bounded sequence and radius1..4')
    mask = mask_for(mask, len(x)); output=x.copy()
    for t in np.flatnonzero(mask):
        neighbors=np.arange(max(0,t-radius),min(len(x),t+radius+1))
        visible=neighbors[~mask[neighbors]]
        if not len(visible): raise ValueError('A masked position has no visible local context')
        output[t]=x[visible].mean(axis=0)
    # Unmasked rows pass through; masked rows cannot access any masked input value.
    return output


def prediction(features, labels, embeddings, mask, weights=(1.,0.), tau=.2):
    x, e = real(features, 2), real(embeddings, 2)
    if not (1 <= len(x) <= 32 and 1 <= x.shape[1] <= 8 and 1 <= len(e) <= 6) or e.shape[1] != x.shape[1]:
        raise ValueError('Matching finite head dimensions required')
    y=labels_for(labels,len(x),len(e)); mask=mask_for(mask,len(x)); w=real(weights,1)
    if w.shape != (2,) or not ((w>=0)&(w<=2)).all() or w.sum() == 0:
        raise ValueError('Nonnegative masked/unmasked weights, at least one positive')
    if isinstance(tau,(bool,np.bool_)) or not isinstance(tau,(int,float,np.integer,np.floating)) or not .05 <= tau <= 5:
        raise ValueError('Temperature must be in [0.05,5]')
    xn,en=np.linalg.norm(x,axis=1),np.linalg.norm(e,axis=1)
    if (xn<1e-8).any() or (en<1e-8).any():raise ValueError('Cosine vectors must be nonzero')
    a,b=x/xn[:,None],e/en[:,None]; cosine=a@b.T; logits=cosine/tau
    peak=logits.max(axis=1,keepdims=True); exp=np.exp(logits-peak); p=exp/exp.sum(axis=1,keepdims=True)
    losses=(peak[:,0]+np.log(exp.sum(axis=1))-logits[np.arange(len(x)),y])
    row_weight=np.zeros(len(x)); means=[]
    for select,weight in zip((mask,~mask),w):
        count=int(select.sum());means.append(float(losses[select].mean()) if count else None)
        if weight and not count:raise ValueError('A positively weighted partition is empty')
        if count:row_weight[select]=weight/count
    ds=p.copy();ds[np.arange(len(x)),y]-=1;ds*=row_weight[:,None]/tau
    dx=(ds@b-(ds*cosine).sum(axis=1)[:,None]*a)/xn[:,None]
    de=(ds.T@a-(ds*cosine).sum(axis=0)[:,None]*b)/en[:,None]
    return dict(loss=float(row_weight@losses),masked_mean=means[0],unmasked_mean=means[1],
                probabilities=p, predictions=p.argmax(axis=1), row_weights=row_weight,
                feature_gradient=dx,embedding_gradient=de)


def align_labels(labels, feature_frames, ratio=2):
    raw=np.asarray(labels)
    if raw.ndim!=1 or raw.dtype.kind not in 'iu' or not 1<=len(raw)<=64 or not ((raw>=0)&(raw<6)).all():
        raise ValueError('Finite integer pseudo-label sequence required')
    if type(feature_frames) is not int or not 1<=feature_frames<=32 or type(ratio) is not int or not 1<=ratio<=4:
        raise ValueError('Integer label/feature rate ratio1..4 required')
    count=min(feature_frames,len(raw)//ratio)
    if not count:raise ValueError('No complete feature/target step remains')
    indices=np.arange(count)*ratio
    return dict(labels=raw[indices],indices=indices,retained_frames=count)


def conditional_entropy(keys, labels):
    if not isinstance(keys,(list,tuple)) or not 1<=len(keys)<=32 or any(not isinstance(k,str) or not 1<=len(k)<=20 for k in keys):
        raise ValueError('Short explicit context keys required')
    y=labels_for(labels,len(keys),6);total=0.
    for key in sorted(set(keys)):
        part=y[[k==key for k in keys]];counts=np.bincount(part,minlength=6);p=counts[counts>0]/len(part)
        total+=len(part)/len(keys)*float(-(p*np.log(p)).sum())
    return total


def clean(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.generic):return x.item()
    return x


def demo():
    centers=np.array([[1,-1],[1,0],[1,1]],float)
    noise=np.array([[-.04,.02],[.02,-.03],[.03,.03],[-.01,-.02]])
    x=np.vstack([c+noise for c in centers]);teacher=cluster(x,x[[0,4,8]])
    mask=np.tile([False,True,True,False],3);context=masked_context(x,mask)
    projection=np.array([[.5,.8],[-.7,.4]]);initial=prediction(context@projection,teacher['labels'],teacher['centers'],mask)
    trace=[];w=projection.copy()
    for step in range(13):
        r=prediction(context@w,teacher['labels'],teacher['centers'],mask);trace.append(r['loss'])
        if step<12:w-=.03*(context.T@r['feature_gradient'])
    final=prediction(context@w,teacher['labels'],teacher['centers'],mask)
    # A new offline clustering pass on this toy head's features; no improvement guarantee.
    refined=cluster(x@w,teacher['centers']@w)
    keys=['A']*4+['B']*4;stable=[0]*4+[1]*4
    return clean(dict(features=x,teacher=teacher,mask=mask,context=context,initial=initial,
        initial_projection=projection,trained_projection=w,training_losses=trace,final=final,
        next_teacher=refined,aligned=align_labels(np.repeat(teacher['labels'],2),12),
        entropy=dict(stable=conditional_entropy(keys,stable),
                     global_relabel=conditional_entropy(keys,[1-k for k in stable]),
                     inconsistent=conditional_entropy(keys,[0,1]*4))))


if __name__=='__main__':
    print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
