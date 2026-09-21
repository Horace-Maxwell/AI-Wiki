"""Answer-correctness calibration on authored confidence groups; no model inference."""
import json,math
import numpy as np


def checked(scores,labels,strict=True):
    p=np.asarray(scores,dtype=float);y=np.asarray(labels,dtype=float)
    if p.ndim!=1 or not len(p) or p.shape!=y.shape or not np.isfinite(p).all() or (np.any((p<=0)|(p>=1)) if strict else np.any((p<0)|(p>1))) or not np.isin(y,[0,1]).all():raise ValueError('aligned probabilities, binary labels, and the declared endpoint domain required')
    return p,y


def scale(scores,beta):
    p,_=checked(scores,np.zeros(len(scores)))
    if isinstance(beta,bool) or not math.isfinite(beta) or not .05<=beta<=10:raise ValueError('inverse temperature in[.05,10] required')
    z=beta*(np.log(p)-np.log1p(-p))
    # Clip only the exponent argument; all declared confidence profiles are far from this bound.
    return 1/(1+np.exp(-np.clip(z,-700,700)))


def fit(scores,labels):
    p,y=checked(scores,labels);z=np.log(p)-np.log1p(-p);lo,hi=.05,10.
    def grad(beta):return float(np.mean((scale(p,beta)-y)*z))
    if grad(lo)>=0:return lo
    if grad(hi)<=0:return hi
    for _ in range(80):
        mid=(lo+hi)/2
        if grad(mid)>0:hi=mid
        else:lo=mid
    return (lo+hi)/2


def metrics(scores,labels,bins=5):
    p,y=checked(scores,labels,strict=False)
    if type(bins) is not int or not 1<=bins<=100:raise ValueError('bin count1..100 required')
    indices=np.minimum((p*bins).astype(int),bins-1);rows=[];ece=0.
    for i in range(bins):
        keep=indices==i;n=int(keep.sum())
        if n:
            conf=float(p[keep].mean());acc=float(y[keep].mean());ece+=n/len(p)*abs(conf-acc);rows.append(dict(bin=i,count=n,confidence=conf,accuracy=acc))
    with np.errstate(divide='ignore'):
        losses=np.where(y==1,-np.log(p),-np.log1p(-p))
    return dict(nll=float(np.mean(losses)),brier=float(np.mean((p-y)**2)),ece_l1=float(ece),bins=rows)


def selective(scores,labels,fraction):
    p,y=checked(scores,labels,strict=False)
    if not math.isfinite(fraction) or not 0<fraction<=1:raise ValueError('coverage fraction in(0,1] required')
    n=max(1,math.ceil(len(p)*fraction));idx=np.argsort(-p,kind='stable')[:n]
    return dict(coverage=n/len(p),accuracy=float(y[idx].mean()),indices=idx.tolist())


def profile(correct_counts):
    if len(correct_counts)!=4 or any(type(n) is not int or not 0<=n<=100 for n in correct_counts):raise ValueError('four counts0..100 required')
    p=np.repeat([.6,.75,.9,.99],100);y=np.concatenate([np.r_[np.ones(n),np.zeros(100-n)] for n in correct_counts])
    return p,y


def demo():
    p,train=profile([54,61,71,86]);_,test=profile([52,63,70,84]);_,shift=profile([30,40,50,60]);beta=fit(p,train);q=scale(p,beta)
    rows={}
    for name,y in [('calibration',train),('test',test),('shift',shift)]:rows[name]=dict(raw=metrics(p,y),scaled=metrics(q,y))
    fractions=[.25,.5,.75,1.0];curves=[]
    for f in fractions:
        a=selective(p,test,f);b=selective(q,test,f);assert a['indices']==b['indices'];curves.append(dict(coverage=a['coverage'],raw_accuracy=a['accuracy'],scaled_accuracy=b['accuracy']))
    return dict(beta=beta,temperature=1/beta,raw_confidences=[.6,.75,.9,.99],scaled_confidences=scale([.6,.75,.9,.99],beta).tolist(),metrics=rows,risk_coverage=curves,bin_sensitivity={str(n):metrics(q,test,n)['ece_l1'] for n in [1,5,10,20]},cases_per_split=400)

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
