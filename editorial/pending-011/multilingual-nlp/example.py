"""Original bilingual alignment and multilingual sampling diagnostics.

Inputs are invented vector spaces and explicit seed pairs, not trained language
embeddings. Target vocabulary is available; held-out translation labels are not.
"""
import json
import numpy as np


def vectors(value):
    x=np.asarray(value,float)
    if x.ndim!=2 or not 1<=x.shape[0]<=64 or not 1<=x.shape[1]<=8 or not np.isfinite(x).all() or (np.abs(x)>1e6).any():raise ValueError('Use bounded 1..64 by 1..8 vectors')
    norm=np.linalg.norm(x,axis=1,keepdims=True)
    if (norm==0).any():raise ValueError('A zero embedding has no cosine direction')
    return x/norm


def pairs(values,source_size,target_size):
    result=[tuple(p) for p in values]
    if not result or len(result)>64 or any(len(p)!=2 or any(type(i) is not int for i in p) or not 0<=p[0]<source_size or not 0<=p[1]<target_size for p in result):raise ValueError('Valid nonempty integer dictionary pairs required')
    if len({p[0] for p in result})!=len(result) or len({p[1] for p in result})!=len(result):raise ValueError('This teaching seed dictionary must be one-to-one')
    return result


def fit(source,target,seed):
    x=vectors(source);y=vectors(target)
    if x.shape[1]!=y.shape[1]:raise ValueError('Both languages need the same embedding dimension')
    seed=pairs(seed,len(x),len(y));a=x[[i for i,j in seed]];b=y[[j for i,j in seed]]
    # Row vectors: SVD(X.T @ Y)=U S V.T, so W=U @ V.T.
    u,s,vt=np.linalg.svd(a.T@b);w=u@vt
    rank=int(np.linalg.matrix_rank(a.T@b))
    return dict(mapping=w,source=x,target=y,seed=seed,singular_values=s,
                seed_squared_error=float(np.sum((a@w-b)**2)),rank=rank,unique_orthogonal_optimum=rank==x.shape[1])


def nearest(source,target,mapping):
    x=vectors(source);y=vectors(target);w=np.asarray(mapping,float)
    if x.shape[1]!=y.shape[1] or w.shape!=(x.shape[1],x.shape[1]) or not np.isfinite(w).all():raise ValueError('Mapping dimensions or values invalid')
    if not np.allclose(w.T@w,np.eye(len(w)),rtol=0,atol=1e-10):raise ValueError('This evaluator expects an orthogonal mapping')
    scores=(x@w)@y.T
    return dict(indices=np.argmax(scores,axis=1).tolist(),scores=scores.tolist())


def evaluate(fitted,test_pairs):
    test=pairs(test_pairs,len(fitted['source']),len(fitted['target']))
    seed_source={i for i,j in fitted['seed']};seed_target={j for i,j in fitted['seed']}
    if any(i in seed_source or j in seed_target for i,j in test):raise ValueError('Hold out both sides of these one-to-one translation labels')
    predicted=nearest(fitted['source'],fitted['target'],fitted['mapping'])['indices']
    return dict(accuracy=sum(predicted[i]==j for i,j in test)/len(test),pairs=len(test),
                predictions=[dict(source=i,target=j,predicted=predicted[i]) for i,j in test])


def language_sampling(counts,alpha):
    n=np.asarray(counts,float)
    if n.ndim!=1 or not 1<=len(n)<=32 or not np.isfinite(n).all() or (n<0).any() or (n>1e15).any() or not (n>0).any():raise ValueError('Nonnegative bounded corpus counts with some data required')
    if isinstance(alpha,bool) or not np.isscalar(alpha) or not np.isfinite(alpha) or not 0<=alpha<=1:raise ValueError('Use a sampling exponent in [0,1]')
    positive=n>0;logits=alpha*np.log(n[positive]);weights=np.exp(logits-logits.max());p=np.zeros_like(n);p[positive]=weights/weights.sum()
    return p


def aggregate(correct,total):
    c=np.asarray(correct);n=np.asarray(total)
    if c.ndim!=1 or c.shape!=n.shape or not len(c) or not np.issubdtype(c.dtype,np.integer) or not np.issubdtype(n.dtype,np.integer) or (n<=0).any() or (c<0).any() or (c>n).any():raise ValueError('Integer counts with nonzero per-language denominators required')
    return dict(micro=float(c.sum()/n.sum()),macro=float(np.mean(c/n)),per_language=(c/n).tolist())


def demo():
    angles=np.arange(6)*np.pi/3;x=np.column_stack([np.cos(angles),np.sin(angles)])
    rotation=np.array([[0.,-1.],[1.,0.]]);y=x@rotation;seed=[(0,0),(2,2),(4,4)];held=[(1,1),(3,3),(5,5)]
    fitted=fit(x,y,seed);raw=nearest(x,y,np.eye(2));aligned=evaluate(fitted,held)
    deficient=fit([[1,0],[0,1]],[[1,0],[0,1],[0,-1]],[(0,0)]);alternative=np.diag([1.,-1.])
    distorted=fit(x,x@np.array([[2.,1.],[0.,.5]]),seed)
    return dict(source=x.tolist(),target=y.tolist(),seed_pairs=seed,heldout_pairs=held,mapping=fitted['mapping'].tolist(),
                seed_squared_error=fitted['seed_squared_error'],raw_heldout_accuracy=sum(raw['indices'][i]==j for i,j in held)/len(held),aligned=aligned,
                nonidentifiable=dict(rank=deficient['rank'],unique=deficient['unique_orthogonal_optimum'],
                    first_mapping=deficient['mapping'].tolist(),alternative_mapping=alternative.tolist(),
                    first_predictions=nearest(deficient['source'],deficient['target'],deficient['mapping'])['indices'],
                    alternative_predictions=nearest(deficient['source'],deficient['target'],alternative)['indices']),
                distorted_seed_squared_error=distorted['seed_squared_error'],
                sampling=[dict(alpha=a,counts=[10000,100],probabilities=language_sampling([10000,100],a).tolist()) for a in [1.,.3,0.]],
                aggregation=aggregate([90,1],[100,10]),
                conditions='Six invented translation pairs, three seed and three held-out labels. Geometry is constructed, not evidence about real languages. Sampling and aggregate-metric examples are separate diagnostics.')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
