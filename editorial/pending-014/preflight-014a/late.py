"""Original late-interaction operator with authored token vectors; no ColBERT training."""
import json
import numpy as np

def normalize(rows):
    x=np.asarray(rows,dtype=float)
    if x.ndim!=2 or not 1<=x.shape[1]<=64 or len(x)>128 or not np.isfinite(x).all():
        raise ValueError('finite token matrix: at most128 rows, dimension1..64')
    scale=np.max(np.abs(x),axis=1,keepdims=True)
    y=np.divide(x,scale,out=np.zeros_like(x),where=scale>0)
    norm=np.sqrt((y*y).sum(axis=1,keepdims=True))
    if np.any(norm==0):raise ValueError('real token vectors must be nonzero')
    return y/norm

def maxsim(query,document,mask=None):
    q=normalize(query);d=normalize(document)
    if not len(q) or not len(d) or q.shape[1]!=d.shape[1]:raise ValueError('nonempty matching token matrices required')
    keep=np.ones(len(d),dtype=bool) if mask is None else np.asarray(mask,dtype=bool)
    if keep.shape!=(len(d),) or not keep.any():raise ValueError('at least one unmasked document token required')
    similarity=q@d.T
    similarity[:,~keep]=-np.inf
    winners=np.argmax(similarity,axis=1)
    values=similarity[np.arange(len(q)),winners]
    return dict(score=float(values.sum()),per_token=values.tolist(),winners=winners.tolist())

def pooled(query,document):
    q=normalize(query).mean(axis=0);d=normalize(document).mean(axis=0)
    # A mean can cancel to zero even when all token vectors are nonzero.
    if np.linalg.norm(q)==0 or np.linalg.norm(d)==0:return 0.
    return float((q/np.linalg.norm(q))@(d/np.linalg.norm(d)))

def demo():
    q=np.eye(2);docs=[np.eye(2),np.array([[1.,1.]]),np.array([[1.,0.]])]
    scores=[maxsim(q,d)['score'] for d in docs]
    mask_case=maxsim([[1.,0.]],[[-1.,0.],[1.,0.]],[True,False])
    return dict(maxsim=scores,pooled_cosine=[pooled(q,d) for d in docs],
        query_duplicate=maxsim([[1,0],[0,1],[1,0]],docs[0])['score'],
        document_duplicate=maxsim(q,[[1,0],[0,1],[1,0]])['score'],
        negative_masked=mask_case['score'],unsafe_zero_padding=max(-1.,0.),
        forward=maxsim(q,docs[1])['score'],reverse=maxsim(docs[1],q)['score'],
        negative_extension_before=maxsim([[1,0]],[[-1,0]])['score'],
        negative_extension_after=maxsim([[1,0]],[[-1,0],[0,1]])['score'],
        scope='Authored normalized token vectors; real padding masked out before max, no contextual encoder trained.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
