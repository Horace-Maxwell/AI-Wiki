"""Original clipped Shaw-style key/value experiment, plus a scalar-bias comparison."""
import json
import numpy as np


def offsets(qpos,kpos,radius):
    q,k=np.asarray(qpos),np.asarray(kpos)
    if not isinstance(radius,int) or not 0<=radius<=32 or any(a.ndim!=1 or not a.size or a.size>128 or a.dtype.kind not in 'iu' for a in (q,k)):
        raise ValueError('bounded integer positions and radius0..32 required')
    return np.clip(k[None,:]-q[:,None],-radius,radius).astype(int)+radius


def relative_attention(q,k,v,qpos,kpos,rk,rv):
    q,k,v,rk,rv=[np.asarray(a,dtype=float) for a in (q,k,v,rk,rv)]
    if any(a.ndim!=2 or not a.size or max(a.shape)>128 or not np.isfinite(a).all() for a in (q,k,v,rk,rv)):
        raise ValueError('finite bounded matrices required')
    if q.shape[1]!=k.shape[1] or len(k)!=len(v) or rk.shape[1]!=q.shape[1] or rv.shape[1]!=v.shape[1] or len(rk)!=len(rv) or len(rk)%2!=1:
        raise ValueError('incompatible projections or relative tables')
    idx=offsets(qpos,kpos,(len(rk)-1)//2)
    if idx.shape!=(len(q),len(k)):raise ValueError('position counts differ')
    scores=(q @ k.T+np.einsum('id,ijd->ij',q,rk[idx]))/np.sqrt(q.shape[1])
    a=np.exp(scores-scores.max(axis=1,keepdims=True));a/=a.sum(axis=1,keepdims=True)
    out=a @ v+np.einsum('ij,ijv->iv',a,rv[idx])
    return out,a,scores


def demo():
    rng=np.random.default_rng(42);q=rng.normal(size=(5,2));k=rng.normal(size=(5,2));v=rng.normal(size=(5,2))
    rk=rng.normal(size=(5,2));rv=rng.normal(size=(5,2));p=np.arange(5)
    y,a,s=relative_attention(q,k,v,p,p,rk,rv);translated=relative_attention(q,k,v,p+11,p+11,rk,rv)[0]
    y0,a0,s0=relative_attention(q,k,v,p,p,rk,np.zeros_like(rv))
    # Equal content: far offsets have identical clipped position contributions.
    sameq=np.ones((1,2));samek=np.zeros((4,2));samev=np.zeros((4,2))
    _,_,clipped=relative_attention(sameq,samek,samev,[0],[1,2,8,50],rk,rv)
    qs=np.array([[1.,0.],[-1.,0.]]);rs=np.array([2.,0.]);query_dependent=qs @ rs/np.sqrt(2)
    return dict(relative_index_grid=offsets(p,p,2).tolist(),translation_error=float(np.max(np.abs(y-translated))),
                value_terms_output_gap=float(np.max(np.abs(y-y0))),value_terms_weight_error=float(np.max(np.abs(a-a0))),
                clipped_offsets=[1,2,8,50],clipped_logits=clipped[0].tolist(),
                opposite_query_relative_logits=query_dependent.tolist(),attention_weights=a.tolist(),
                scope='Fixed random tables, no training or T5 bucket reproduction. Relative offsets are key minus query.')


if __name__ == '__main__':print(json.dumps(demo(),indent=2))
