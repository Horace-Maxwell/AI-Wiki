"""Original bounded pooling, enrollment and verification math; no speech model."""
import json
import numpy as np


def real(values, ndim):
    x = np.asarray(values)
    if x.ndim != ndim or x.dtype.kind not in 'fiu':
        raise ValueError('Real numeric array of declared rank required')
    x = x.astype(float)
    if not np.isfinite(x).all() or np.max(abs(x), initial=0) > 20:
        raise ValueError('Finite entries within +/-20 required')
    return x


def pooling(frames, attention=None):
    x = real(frames, 2)
    if not (1 <= len(x) <= 32 and 1 <= x.shape[1] <= 16):
        raise ValueError('Use 1..32 frames and 1..16 channels')
    a = np.zeros_like(x) if attention is None else real(attention, 2)
    if a.shape != x.shape:
        raise ValueError('One supplied attention logit per frame/channel')
    exp = np.exp(a-a.max(axis=0, keepdims=True)); weights = exp/exp.sum(axis=0)
    mean = (weights*x).sum(axis=0)
    variance = (weights*(x-mean)**2).sum(axis=0)
    std = np.sqrt(variance+1e-8)
    return dict(mean=mean, variance=variance, std=std, weights=weights,
                pooled=np.concatenate([mean,std]), epsilon=1e-8)


def pooling_vjp(frames, attention, upstream):
    x = real(frames, 2); r = pooling(x, attention); u = real(upstream, 1)
    if u.shape != (2*x.shape[1],):raise ValueError('Mean and std sensitivities required')
    um, us = np.split(u, 2); w, mu, std = r['weights'], r['mean'], r['std']
    dx = w*(um+us*(x-mu)/std)
    score = um*x+us*(x-mu)**2/(2*std)
    da = w*(score-(w*score).sum(axis=0))
    return dict(frames=dx, attention=da)


def unit(vectors):
    x = real(vectors, 2)
    if not (1 <= len(x) <= 32 and 1 <= x.shape[1] <= 16):
        raise ValueError('Use a small matrix of embeddings')
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    if (norm < 1e-10).any():raise ValueError('Zero or cancelled embeddings have no direction')
    return x/norm


def enroll(recordings):
    return unit(unit(recordings).mean(axis=0, keepdims=True))[0]


def identify(queries, profiles, threshold=.7):
    q, p = unit(queries), unit(profiles)
    if q.shape[1] != p.shape[1]:raise ValueError('Matching embedding dimensions required')
    if type(threshold) not in (int,float) or not -1 <= threshold <= 1:
        raise ValueError('Cosine threshold in [-1,1] required')
    scores = np.clip(q@p.T, -1, 1); best = scores.argmax(axis=1)
    labels = [int(k) if scores[t,k] >= threshold else None for t,k in enumerate(best)]
    return dict(scores=scores, closed_set=best, open_set=labels)


def operating_curve(scores, target, prior=.01, miss_cost=10., false_cost=1.):
    s = real(scores, 1); y = np.asarray(target)
    if not 2 <= len(s) <= 64 or y.shape != s.shape or y.dtype.kind != 'b' or not y.any() or y.all():
        raise ValueError('Boolean target/non-target trials, both classes nonempty')
    for value in [prior,miss_cost,false_cost]:
        if type(value) not in (int,float) or not np.isfinite(value):raise ValueError('Finite numeric costs and prior')
    if not 1e-6 <= prior <= 1-1e-6 or not 1e-6 <= miss_cost <= 100 or not 1e-6 <= false_cost <= 100:
        raise ValueError('Prior in [1e-6,1-1e-6], costs in [1e-6,100] required')
    rows=[];normalizer=min(miss_cost*prior,false_cost*(1-prior))
    for threshold in [None]+sorted(set(s.tolist()),reverse=True):
        accept=np.zeros(len(s),dtype=bool) if threshold is None else s>=threshold
        miss=float(np.mean(~accept[y]));false=float(np.mean(accept[~y]))
        cost=miss_cost*prior*miss+false_cost*(1-prior)*false
        rows.append(dict(threshold=threshold,miss=miss,false_alarm=false,cost=cost,normalized=cost/normalizer))
    equal=None
    for i,row in enumerate(rows):
        difference=row['miss']-row['false_alarm']
        if difference==0:
            equal=dict(rate=row['miss'],indices=[i,i],mix=0.,attainable=True);break
        if difference<0:
            before=rows[i-1];previous=before['miss']-before['false_alarm'];mix=previous/(previous-difference)
            rate=(1-mix)*before['miss']+mix*row['miss']
            equal=dict(rate=rate,indices=[i-1,i],mix=mix,attainable=False);break
    best=min(range(len(rows)),key=lambda i:rows[i]['cost'])
    return dict(points=rows,eer=equal,min_dcf_index=best,min_dcf=rows[best]['normalized'],
                normalizer=normalizer,prior=prior,rule='accept score >= threshold; None rejects all')


def gaussian_llr(first, second, between, within):
    x, y = real(first, 1), real(second, 1)
    b, w = real(between, 2), real(within, 2);d=len(x)
    if not 1 <= d <= 6 or y.shape != x.shape or b.shape != (d,d) or w.shape != (d,d):
        raise ValueError('Two centered vectors and matching small covariance matrices')
    for cov in [b,w]:
        if not np.allclose(cov,cov.T,rtol=0,atol=1e-12) or np.linalg.eigvalsh(cov).min()<1e-8:
            raise ValueError('Symmetric covariance with eigenvalues >=1e-8 required')
    total=b+w;zero=np.zeros_like(total)
    same=np.block([[total,b],[b,total]]);different=np.block([[total,zero],[zero,total]])
    z=np.concatenate([x,y])
    def log_density(cov):
        ch=np.linalg.cholesky(cov);v=np.linalg.solve(ch,z)
        return -.5*(len(z)*np.log(2*np.pi)+2*np.log(np.diag(ch)).sum()+v@v)
    return float(log_density(same)-log_density(different))


def clean(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.generic):return x.item()
    return x


def demo():
    frames=np.array([[1.,0],[1.,2],[3.,0],[3.,2]])
    attention=np.array([[0.,1],[0.,1],[2.,-1],[2.,-1]])
    profiles=np.array([enroll([[1,.1],[1,-.1]]),enroll([[.1,1],[-.1,1]])])
    s=[.9,.8,.5,.2,.8,.4,.3,.1];target=[True]*4+[False]*4
    return clean(dict(frames=frames,attention=attention,uniform=pooling(frames),attentive=pooling(frames,attention),
        profiles=profiles,identification=identify([[1,.2],[.1,1],[-1,-1]],profiles),
        curve=operating_curve(s,target),balanced_curve=operating_curve(s,target,prior=.5,miss_cost=1),
        tied=operating_curve([.5,.5],[True,False]),
        gaussian=dict(same=gaussian_llr([1],[1],[[1]],[[1]]),opposite=gaussian_llr([1],[-1],[[1]],[[1]])),
        scope='Synthetic supplied features/scores/covariances; no neural speaker encoder or corpus benchmark.'))


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
