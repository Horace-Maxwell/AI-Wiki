"""Original synthetic-pattern embedding, angular loss and evaluation operators.

Complete small CNN forward/backward; no real faces, detector, alignment,
pretrained recognition model, anti-spoofing system or benchmark reproduction.
"""
import json
import numpy as np


def finite(value, rank):
    x = np.asarray(value, float)
    if x.ndim != rank or not np.isfinite(x).all():
        raise ValueError('finite array of specified rank required')
    return x


def normalize(x, epsilon=1e-12):
    x = finite(x, 2)
    if min(x.shape) < 1 or not np.isfinite(epsilon) or epsilon <= 0:
        raise ValueError('nonempty row vectors and positive epsilon required')
    length = np.linalg.norm(x, axis=1, keepdims=True)
    if np.any(length <= epsilon):
        raise ValueError('zero or near-zero vectors have no usable direction')
    return x/length, length


def normalize_backward(gradient, unit, length):
    return (gradient-unit*(gradient*unit).sum(axis=1, keepdims=True))/length


def cosine_matrix(a, b):
    a, _ = normalize(a); b, _ = normalize(b)
    if a.shape[1] != b.shape[1]:
        raise ValueError('matching embedding dimensions required')
    return np.clip(a @ b.T, -1, 1)


def labels_of(labels, count, classes):
    y = np.asarray(labels)
    if y.shape != (count,) or y.dtype.kind not in 'iu' or np.any(y < 0) or np.any(y >= classes):
        raise ValueError('one valid integer class per sample required')
    return y


def angular_loss(features, weights, labels, scale=4., margin=.2):
    """Exact analytic gradient on the smooth interior of this angular objective.

    Target cosines are clipped to +/- (1-1e-7), with zero clip derivative outside.
    Require theta+margin<pi; reject the nonmonotonic tail instead of silently
    adding a fallback branch. This is not fixed InsightFace detached backward.
    """
    e, er = normalize(features); w, wr = normalize(weights)
    if e.shape[1] != w.shape[1] or len(w) < 2 or not np.isfinite(scale) or scale <= 0:
        raise ValueError('matching dimensions, >=2 classes and positive scale required')
    if not np.isfinite(margin) or not 0 <= margin < np.pi/2:
        raise ValueError('margin in [0,pi/2) required')
    y = labels_of(labels, len(e), len(w)); row = np.arange(len(e))
    cosine = e @ w.T
    raw = cosine[row, y]
    c = np.clip(raw, -1+1e-7, 1-1e-7)
    if np.any(np.arccos(c)+margin >= np.pi):
        raise ValueError('target angle outside the declared monotonic margin domain')
    sine = np.sqrt(1-c*c)
    target = c*np.cos(margin)-sine*np.sin(margin)
    logits = scale*cosine.copy(); logits[row, y] = scale*target
    shifted = logits-logits.max(axis=1, keepdims=True)
    probability = np.exp(shifted); probability /= probability.sum(axis=1, keepdims=True)
    loss = float(np.mean(np.log(np.exp(shifted).sum(axis=1))-shifted[row, y]))
    dc = probability.copy(); dc[row, y] -= 1; dc *= scale/len(e)
    derivative = np.cos(margin)+c/sine*np.sin(margin)
    derivative *= (raw > -1+1e-7) & (raw < 1-1e-7)
    dc[row, y] *= derivative
    de = normalize_backward(dc @ w, e, er)
    dw = normalize_backward(dc.T @ e, w, wr)
    return loss, de, dw, logits


def triplet_loss(embedding, triplets, margin=.2):
    """Mean squared-distance hinge; caller may supply unit-normalized embeddings."""
    e = finite(embedding, 2); t = np.asarray(triplets)
    if min(e.shape) < 1 or t.ndim != 2 or t.shape[1] != 3 or t.dtype.kind not in 'iu' or np.any(t < 0) or np.any(t >= len(e)):
        raise ValueError('embeddings and integer anchor/positive/negative indices required')
    if not np.isfinite(margin) or margin < 0:
        raise ValueError('nonnegative margin required')
    grad = np.zeros_like(e)
    if len(t) == 0:
        return 0., grad
    value = 0.
    for a, p, n in t:
        hinge = np.sum((e[a]-e[p])**2)-np.sum((e[a]-e[n])**2)+margin
        if hinge > 0:
            value += hinge
            grad[a] += 2*(e[n]-e[p])/len(t)
            grad[p] += 2*(e[p]-e[a])/len(t)
            grad[n] += 2*(e[a]-e[n])/len(t)
    return float(value/len(t)), grad


def semi_hard(embedding, labels, margin=.2):
    """Deterministic nearest eligible negative per ordered anchor-positive pair.

    Strict d_ap < d_an < d_ap+margin. No eligible negative means skip, not an
    automatic hardest-negative fallback; this is a declared small-batch policy.
    """
    e = finite(embedding, 2); y = np.asarray(labels)
    if min(e.shape) < 1 or y.shape != (len(e),) or not np.isfinite(margin) or margin <= 0:
        raise ValueError('nonempty embeddings, labels and positive margin required')
    dist = ((e[:, None]-e[None])**2).sum(axis=-1)
    chosen = []
    for a in range(len(e)):
        for p in range(len(e)):
            if a == p or y[a] != y[p]:
                continue
            possible = np.flatnonzero((y != y[a]) & (dist[a] > dist[a,p]) & (dist[a] < dist[a,p]+margin))
            if len(possible):
                n = possible[np.argmin(dist[a,possible])]
                chosen.append((a,p,int(n)))
    return np.asarray(chosen, dtype=int).reshape(-1,3)


def verification(genuine, impostor, threshold):
    g, i = finite(genuine,1), finite(impostor,1)
    if not np.isfinite(threshold):
        raise ValueError('finite threshold required')
    false_match, false_nonmatch = int((i >= threshold).sum()), int((g < threshold).sum())
    return {'genuine':len(g),'impostor':len(i),'falseMatches':false_match,
            'falseNonmatches':false_nonmatch,'FMR':false_match/len(i) if len(i) else None,
            'FNMR':false_nonmatch/len(g) if len(g) else None}


def choose_threshold(validation_impostor, max_fmr=0.):
    """Smallest next-representable score boundary meeting empirical validation FMR.

    Accept score>=threshold. Fits validation impostors only; it is not a
    confidence guarantee and must never be refitted on the reported test set.
    """
    scores = finite(validation_impostor,1)
    if len(scores) == 0 or not np.isfinite(max_fmr) or not 0 <= max_fmr < 1:
        raise ValueError('nonempty validation scores and FMR in [0,1) required')
    for threshold in np.nextafter(np.unique(scores), np.inf):
        if np.isfinite(threshold) and float((scores >= threshold).mean()) <= max_fmr:
            return float(threshold)
    raise ValueError('no finite threshold can reject the highest score')


def identify(probes, gallery, identity_labels, threshold):
    """One best-template score per identity (max aggregation), then top1 or reject.

    Ties choose the first enrolled identity. No candidate from an empty gallery.
    This is exhaustive search with explicit unknown handling, not a full NIST evaluator.
    """
    p = finite(probes,2); g = finite(gallery,2)
    ids = np.asarray(identity_labels)
    if p.shape[1] != g.shape[1] or p.shape[1] == 0 or ids.shape != (len(g),) or ids.dtype.kind not in 'iu' or np.any(ids < 0) or not np.isfinite(threshold):
        raise ValueError('matching dimensions, nonnegative integer identities and finite threshold required')
    if len(g) == 0:
        return [None]*len(p), [None]*len(p)
    normalize(g)
    if len(p) == 0:
        return [], []
    scores = cosine_matrix(p,g)
    unique = list(dict.fromkeys(ids.tolist()))
    grouped = np.stack([scores[:,ids==label].max(axis=1) for label in unique],axis=1)
    best = grouped.argmax(axis=1); value = grouped[np.arange(len(p)),best]
    result = [unique[k] if score >= threshold else None for k,score in zip(best,value)]
    return result, value.tolist()


def identification_rates(predicted, truth, enrolled_ids):
    """Top1 thresholded identification: FPIR on unknown probes, misses on known probes."""
    if len(predicted) != len(truth):
        raise ValueError('one result per probe required')
    enrolled = set(enrolled_ids)
    if any(y is not None and y not in enrolled for y in predicted):
        raise ValueError('accepted identities must be enrolled')
    unknown = [i for i,y in enumerate(truth) if y not in enrolled]
    known = [i for i,y in enumerate(truth) if y in enrolled]
    false = sum(predicted[i] is not None for i in unknown)
    misses = sum(predicted[i] != truth[i] for i in known)
    return {'unknownProbes':len(unknown),'knownProbes':len(known),'falseIdentifications':false,
            'knownMisses':misses,'FPIR':false/len(unknown) if unknown else None,
            'top1FNIR':misses/len(known) if known else None}


def zero_error_upper(n, alpha=.05):
    """One-sided exact binomial upper bound ONLY for zero errors in n iid trials."""
    if type(n) is not int or n < 1 or not 0 < alpha < 1:
        raise ValueError('positive independent trial count and alpha in (0,1) required')
    return float(-np.expm1(np.log(alpha)/n))


def gallery_false_alarm(pair_fmr, size):
    """Illustration under independent equal-rate nonmate comparisons, not measured FPIR."""
    if not np.isfinite(pair_fmr) or not 0 <= pair_fmr <= 1 or type(size) is not int or size < 0:
        raise ValueError('probability and nonnegative integer gallery size required')
    if size == 0 or pair_fmr == 0: return 0.
    if pair_fmr == 1: return 1.
    return float(-np.expm1(size*np.log1p(-pair_fmr)))


def conv(x,k,b):
    n,h,w,_=x.shape;size=k.shape[0];pad=size//2
    padded=np.pad(x,((0,0),(pad,pad),(pad,pad),(0,0)))
    out=np.broadcast_to(b,(n,h,w,len(b))).copy()
    for y in range(size):
        for z in range(size):out += padded[:,y:y+h,z:z+w] @ k[y,z]
    return out


def conv_backward(x,k,gradient):
    n,h,w,_=x.shape;size=k.shape[0];pad=size//2
    padded=np.pad(x,((0,0),(pad,pad),(pad,pad),(0,0)))
    dx,dk=np.zeros_like(padded),np.zeros_like(k)
    for y in range(size):
        for z in range(size):
            dk[y,z]=np.einsum('nhwc,nhwf->cf',padded[:,y:y+h,z:z+w],gradient)
            dx[:,y:y+h,z:z+w] += gradient @ k[y,z].T
    return dx[:,pad:pad+h,pad:pad+w],dk,gradient.sum(axis=(0,1,2))


def parameters(seed=12):
    rng=np.random.default_rng(seed)
    return [rng.normal(0,.2,(3,3,1,4)),np.full(4,.1),rng.normal(0,.3,(4,3)),
            np.array([.2,-.1,.3]),rng.normal(0,1,(3,3))]


def forward(images,p):
    x=finite(images,4)
    if min(x.shape)<1 or x.shape[3]!=1:raise ValueError('nonempty N,H,W,1 images required')
    hidden=np.tanh(conv(x,p[0],p[1]));pooled=hidden.mean(axis=(1,2))
    features=pooled @ p[2]+p[3]
    unit,_=normalize(features)
    return features,unit,(x,hidden,pooled)


def backward(p,cache,feature_gradient,weight_gradient):
    x,h,pool=cache;df=finite(feature_gradient,2)
    if df.shape!=(len(x),3) or np.shape(weight_gradient)!=p[4].shape:raise ValueError('matching head gradients required')
    dk2=pool.T @ df;db2=df.sum(axis=0);dp=df @ p[2].T
    dh=np.broadcast_to(dp[:,None,None,:]/(x.shape[1]*x.shape[2]),h.shape)*(1-h*h)
    dx,dk,db=conv_backward(x,p[0],dh)
    return [dk,db,dk2,db2,weight_gradient],dx


def demo():
    rng=np.random.default_rng(31);y,x=np.indices((8,8))
    bases=np.stack([(x<3).astype(float),(y<3).astype(float),(x==y).astype(float)])
    images=np.stack([base+rng.normal(0,.05,base.shape) for base in bases for _ in range(2)])[...,None]
    labels=np.repeat(np.arange(3),2);p=parameters()
    features,embedding,cache=forward(images,p)
    before,df,dw,_=angular_loss(features,p[4],labels)
    gradients,dx=backward(p,cache,df,dw)
    for value,grad in zip(p,gradients):value -= .01*grad
    after=angular_loss(forward(images,p)[0],p[4],labels)[0]
    assert after < before
    threshold=choose_threshold([.1,.2,.4,.4,.6],max_fmr=0.)
    validation=verification([.7,.8,.9],[.1,.2,.4,.4,.6],threshold)
    test=verification([.55,.75,.85],[.2,.5,.65,.7],threshold)
    chosen,scores=identify([[1,0],[0,1],[-1,0]],[[1,0],[0,1]],[10,20],threshold=.8)
    rates=identification_rates(chosen,[10,20,99],[10,20])
    return {'parameters':sum(v.size for v in p),'lossBefore':before,'lossAfterOneStep':after,
            'inputGradientNorm':float(np.linalg.norm(dx)),'validationThreshold':threshold,
            'validation':validation,'test':test,'openSetPredictions':chosen,'openSetScores':scores,
            'openSetRates':rates,'zeroErrors100Upper95':zero_error_upper(100),
            'independentGallery1000AtPairFMR1e4':gallery_false_alarm(.0001,1000),
            'scope':'synthetic pattern CNN and separate score fixtures; no face-recognition accuracy claim'}


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
