"""Original MMR reranking with explicit relevance, pair averages and candidate limits."""
import json
import numpy as np


def similarities(features):
    x=np.asarray(features,float)
    if x.ndim!=2 or min(x.shape)==0 or not np.isfinite(x).all():raise ValueError('finite nonempty item-feature matrix required')
    lengths=np.linalg.norm(x,axis=1,keepdims=True)
    if (lengths==0).any():raise ValueError('nonzero item vectors required for cosine')
    x=x/lengths;return np.clip(x@x.T,-1,1)


def rerank(relevance,similarity,k=3,weight=.7,eligible=None):
    r=np.asarray(relevance,float);s=np.asarray(similarity,float)
    if r.ndim!=1 or s.shape!=(len(r),len(r)) or not np.isfinite(r).all() or not np.isfinite(s).all() or not np.allclose(s,s.T) or ((s<-1)|(s>1)).any() or not isinstance(k,int) or k<0 or not np.isfinite(weight) or not 0<=weight<=1:raise ValueError('finite scores, symmetric similarities and valid controls required')
    allowed=list(range(len(r))) if eligible is None else list(eligible)
    if len(set(allowed))!=len(allowed) or any(not isinstance(i,(int,np.integer)) or not 0<=i<len(r) for i in allowed):raise ValueError('unique valid candidate IDs required')
    selected=[];trace=[]
    while allowed and len(selected)<k:
        # The first item is the most relevant, including at weight zero.
        redundancy={i:max(s[i,j] for j in selected) if selected else 0. for i in allowed}
        objective={i:weight*r[i]-(1-weight)*redundancy[i] for i in allowed}
        chosen=min(allowed,key=lambda i:(-objective[i],-r[i],i));selected.append(int(chosen));allowed.remove(chosen)
        trace.append(dict(item=int(chosen),relevance=float(r[chosen]),max_similarity=float(redundancy[chosen]),objective=float(objective[chosen])))
    return selected,trace


def measures(selected,relevance,similarity,categories):
    r=np.asarray(relevance,float);s=np.asarray(similarity,float);n=len(selected)
    if len(set(selected))!=n:raise ValueError('list items must be unique')
    pair_sum=sum(float(s[i,j]) for ix,i in enumerate(selected) for j in selected[ix+1:]);pairs=n*(n-1)//2
    return dict(mean_relevance=float(np.mean(r[selected])) if n else None,pair_sum=pair_sum,
                mean_similarity=pair_sum/pairs if pairs else None,
                mean_dissimilarity=1-pair_sum/pairs if pairs else None,
                category_coverage=len({categories[i] for i in selected})/len(set(categories)),pairs=pairs)


def demo():
    r=np.array([.95,.94,.92,.85,.8,.35]);x=np.array([[1,0,0,0],[.98,.05,0,0],[.96,.1,0,0],[0,1,0,0],[.3,0,1,0],[0,0,0,1]],float)
    s=similarities(x);categories=['space','space','space','music','garden','cooking'];rows=[]
    for w in [1.,.7,.2]:
        chosen,trace=rerank(r,s,weight=w);rows.append(dict(weight=w,selected=chosen,trace=trace,**measures(chosen,r,s,categories)))
    restricted,_=rerank(r,s,weight=.2,eligible=[0,1,2]);filtered,_=rerank(r,s,weight=.2,eligible=np.flatnonzero(r>=.75))
    return dict(rows=rows,similarity=s.tolist(),relevance=r.tolist(),categories=categories,
                restricted=restricted,filtered=filtered,filtered_metrics=measures(filtered,r,s,categories),
                reversed_metrics=measures(list(reversed(rows[1]['selected'])),r,s,categories))


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
