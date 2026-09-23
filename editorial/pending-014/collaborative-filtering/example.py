"""Original positive-neighbor item CF using co-rated adjusted cosine."""
import json
import numpy as np


def validate(ratings):
    r=np.asarray(ratings,float)
    if r.ndim!=2 or min(r.shape)==0 or np.isinf(r).any() or not np.isfinite(r).any():raise ValueError('finite observations or NaN required')
    return r


def means(ratings):
    r=validate(ratings);observed=np.isfinite(r);count=observed.sum(axis=1)
    return np.divide(np.nansum(r,axis=1),count,out=np.full(len(r),np.nanmean(r)),where=count>0)


def similarity(ratings, min_common=2, shrinkage=2.):
    r=validate(ratings)
    if not isinstance(min_common,int) or min_common<1 or not np.isfinite(shrinkage) or shrinkage<0:raise ValueError('invalid support controls')
    avg=means(r);n=r.shape[1];s=np.zeros((n,n));support=np.zeros((n,n),int)
    for i in range(n):
        for j in range(i):
            common=np.isfinite(r[:,i]) & np.isfinite(r[:,j]);count=int(common.sum());support[i,j]=support[j,i]=count
            if count<min_common:continue
            a=r[common,i]-avg[common];b=r[common,j]-avg[common]
            denom=np.linalg.norm(a)*np.linalg.norm(b)
            if denom:s[i,j]=s[j,i]=float(a@b/denom)*count/(count+shrinkage)
    return s,support


def predict(ratings,user,item,k=2,shrinkage=2.):
    r=validate(ratings)
    if not isinstance(k,int) or k<0 or not 0<=user<len(r) or not 0<=item<r.shape[1]:raise ValueError('invalid indices or k')
    s,support=similarity(r,shrinkage=shrinkage)
    candidates=[j for j in range(r.shape[1]) if j!=item and np.isfinite(r[user,j]) and s[item,j]>0]
    chosen=sorted(candidates,key=lambda j:(-s[item,j],j))[:k]
    value=float(sum(s[item,j]*r[user,j] for j in chosen)/sum(s[item,j] for j in chosen)) if chosen else float(means(r)[user])
    return dict(value=value,neighbors=chosen,weights=[float(s[item,j]) for j in chosen],support=[int(support[item,j]) for j in chosen])


def demo():
    r=np.array([[5,4,np.nan,1,np.nan],[4,5,4,1,2],[1,2,1,5,4],[2,1,2,4,5],[5,4,5,np.nan,1]],float)
    raw,count=similarity(r,shrinkage=0);shrunk,_=similarity(r,shrinkage=2)
    return dict(prediction=predict(r,0,2),user_mean=float(means(r)[0]),
                raw_similarities=raw[2].tolist(),shrunk_similarities=shrunk[2].tolist(),support=count[2].tolist(),
                no_neighbors=predict(r,0,2,k=0),ratings=[[None if np.isnan(v) else float(v) for v in row] for row in r])


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
