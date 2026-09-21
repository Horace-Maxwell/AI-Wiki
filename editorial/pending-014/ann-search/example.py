"""Original inverted-file nearest-neighbor experiment using trained coarse centroids."""
import json
import numpy as np

def matrix(x):
    x=np.asarray(x,dtype=float)
    if x.ndim!=2 or not 1<=len(x)<=1000 or not 1<=x.shape[1]<=32 or not np.isfinite(x).all() or np.max(np.abs(x))>1e6:
        raise ValueError('bounded finite matrix required')
    return x

def distances(x,y):return np.sum((x[:,None,:]-y[None,:,:])**2,axis=2)

def fit_centroids(x,count=8,steps=30):
    x=matrix(x)
    if type(count) is not int or not 1<=count<=len(x) or type(steps) is not int or not 1<=steps<=100:
        raise ValueError('valid cluster count and1..100 steps required')
    # Deterministic farthest-point initialization; ties choose smallest input ID.
    centers=[x[0].copy()]
    while len(centers)<count:
        nearest=distances(x,np.array(centers)).min(axis=1);centers.append(x[int(np.argmax(nearest))].copy())
    centers=np.array(centers)
    for _ in range(steps):
        labels=distances(x,centers).argmin(axis=1)
        updated=np.array([x[labels==i].mean(axis=0) if np.any(labels==i) else centers[i] for i in range(count)])
        if np.array_equal(updated,centers):break
        centers=updated
    return centers,distances(x,centers).argmin(axis=1)

def rank(query,x,ids,k):
    q=matrix(np.asarray(query,dtype=float).reshape(1,-1));x=matrix(x)
    if q.shape[1]!=x.shape[1] or type(k) is not int or not 1<=k<=len(x):raise ValueError('matching dimensions and valid k required')
    candidates=sorted(set(ids))
    if any(type(i) is not int or i<0 or i>=len(x) for i in candidates):raise ValueError('candidate ID out of range')
    if not candidates:return []
    values=distances(q,x[candidates])[0]
    return [candidates[j] for j in sorted(range(len(candidates)),key=lambda j:(float(values[j]),candidates[j]))[:k]]

def search(query,x,centers,labels,probes,k=5,allowed=None):
    x=matrix(x);centers=matrix(centers);q=matrix(np.asarray(query,dtype=float).reshape(1,-1))
    if type(probes) is not int or not 1<=probes<=len(centers):raise ValueError('probe count out of range')
    if centers.shape[1]!=x.shape[1] or q.shape[1]!=x.shape[1] or np.shape(labels)!=(len(x),):raise ValueError('incompatible index')
    ds=distances(q,centers)[0];cells=sorted(range(len(centers)),key=lambda i:(float(ds[i]),i))[:probes]
    permitted=set(range(len(x))) if allowed is None else set(allowed)
    ids=[i for i in range(len(x)) if labels[i] in cells and i in permitted]
    return dict(ids=rank(query,x,ids,k),vector_distances=len(ids),centroid_distances=len(centers))

def fixture():
    rng=np.random.default_rng(23)
    x=rng.normal(size=(160,4));queries=rng.normal(size=(24,4))
    return x,queries

def demo():
    x,queries=fixture();centers,labels=fit_centroids(x);exact=[rank(q,x,range(len(x)),5) for q in queries];rows=[]
    for probes in [1,2,4,8]:
        runs=[search(q,x,centers,labels,probes) for q in queries]
        rows.append(dict(probes=probes,recall_at5=float(np.mean([len(set(r['ids'])&set(e))/5 for r,e in zip(runs,exact)])),
                         mean_vector_distances=float(np.mean([r['vector_distances'] for r in runs])),centroid_distances=8))
    q=queries[0];global_top=exact[0];allowed=set(range(len(x)))-set(global_top)
    post=[i for i in global_top if i in allowed]
    pre=search(q,x,centers,labels,8,5,allowed)['ids']
    v=np.array([[100.,0.],[1.,1.]]);query=np.array([1.,1.]);cos=v@query/(np.linalg.norm(v,axis=1)*np.linalg.norm(query))
    return dict(rows=rows,exact_vector_distances=len(x),filtered_post=post,filtered_pre=pre,
                metric_example=dict(dot_winner=int(np.argmax(v@query)),cosine_winner=int(np.argmax(cos)),l2_winner=int(np.argmin(distances(query[None,:],v)[0]))),
                scope='160 seeded synthetic vectors,24 separate queries; trained coarse IVF, exact distances within selected lists; no compression or timing claim.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
