"""Exact-size top-k and minimal-prefix nucleus sampling, stable index tie policy."""
import json
import numpy as np


def distribution(p):
    a=np.asarray(p,dtype=float)
    if a.ndim!=1 or not len(a) or not np.isfinite(a).all() or (a<0).any() or not np.isclose(a.sum(),1,rtol=0,atol=1e-12):
        raise ValueError('Normalized finite probabilities required')
    return a/a.sum()


def order(p):return np.argsort(-p,kind='stable')


def restricted(p,ids):
    out=np.zeros_like(p);out[ids]=p[ids]
    if out.sum()<=0:raise ValueError('Selected set has no probability mass')
    return out/out.sum()


def top_k(p,k):
    p=distribution(p)
    if type(k) is not int or not 1<=k<=len(p):raise ValueError('k must be an integer within the vocabulary')
    ids=order(p)[:k]
    return restricted(p,ids),ids.tolist()


def top_p(p,threshold):
    p=distribution(p)
    if not np.isfinite(threshold) or not 0<threshold<=1:raise ValueError('Threshold must lie in (0,1]')
    ids=order(p);mass=np.cumsum(p[ids])
    n=min(len(p),int(np.searchsorted(mass,threshold,side='left'))+1)
    # At threshold one preserve every positive-probability token despite sum rounding.
    if threshold==1:n=int(np.count_nonzero(p))
    kept=ids[:n]
    return restricted(p,kept),kept.tolist()


def temper(p,t):
    p=distribution(p)
    if not np.isfinite(t) or t<=0:raise ValueError('Positive finite temperature required')
    out=np.zeros_like(p);keep=p>0;z=np.log(p[keep]);e=np.exp((z-z.max())/t);out[keep]=e/e.sum()
    return out


def demo():
    rows=[]
    for name,p in [('flat',[.25]*4),('peaked',[.85,.05,.05,.05])]:
        k,ki=top_k(p,2);n,ni=top_p(p,.8)
        rows.append(dict(name=name,base=p,top_k=k.tolist(),top_k_ids=ki,top_p=n.tolist(),top_p_ids=ni))
    p=np.array([.5,.3,.2]);a,ai=top_p(temper(p,.5),.75);truncated,ids=top_p(p,.75);b=temper(truncated,.5)
    return dict(contexts=rows,crossing_example=top_p([.6,.25,.15],.7)[0].tolist(),
                temperature_then_nucleus=dict(probabilities=a.tolist(),ids=ai),
                nucleus_then_temperature=dict(probabilities=b.tolist(),ids=ids),
                tied_k_ids=top_k([.4,.3,.3],2)[1],
                scope='Token index breaks ties; exact-size k differs from inclusive logit-threshold implementations')


if __name__=='__main__':print(json.dumps(demo()))
