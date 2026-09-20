"""Forward-only blocked exact attention in NumPy; not a fused CUDA implementation."""
import json
import numpy as np


def dense(q,k,v,mask):
    scores=q@k.T/np.sqrt(q.shape[-1]);out=np.zeros((len(q),v.shape[-1]))
    for i in range(len(q)):
        keep=mask[i]
        if keep.any():
            s=scores[i,keep];p=np.exp(s-s.max());out[i]=(p/p.sum())@v[keep]
    return out


def blocked(q,k,v,mask,block=2):
    if type(block) is not int or block<1:
        raise ValueError('Block width must be a positive integer')
    if q.ndim!=2 or k.ndim!=2 or v.ndim!=2 or q.shape[1]!=k.shape[1] or len(k)!=len(v) or mask.shape!=(len(q),len(k)):
        raise ValueError('Incompatible attention shapes')
    if not all(np.isfinite(a).all() for a in [q,k,v]):
        raise ValueError('Finite inputs required')
    outputs=np.zeros((len(q),v.shape[1]));traces=[];peak=0
    for i,row in enumerate(q):
        m=-np.inf;l=0.;u=np.zeros(v.shape[1]);trace=[]
        for start in range(0,len(k),block):
            end=min(start+block,len(k));keep=mask[i,start:end]
            if not keep.any():
                continue
            scores=row@k[start:end].T/np.sqrt(q.shape[1]);peak=max(peak,len(scores))
            scores=scores[keep];values=v[start:end][keep]
            new_m=max(m,float(scores.max()))
            factor=np.exp(m-new_m)
            p=np.exp(scores-new_m)
            l=factor*l+p.sum();u=factor*u+p@values;m=new_m
            trace.append(dict(end=end,max=float(m),normalizer=float(l),output=(u/l).tolist()))
        if l>0:outputs[i]=u/l
        traces.append(trace)
    return outputs,dict(peak_score_elements=peak,traces=traces)


def main():
    rng=np.random.default_rng(41);q=rng.normal(size=(7,3));k=rng.normal(size=(7,3));v=rng.normal(size=(7,2))
    mask=np.tril(np.ones((7,7),dtype=bool));ref=dense(q,k,v,mask);rows=[]
    for b in [1,2,3,7]:
        out,info=blocked(q,k,v,mask,b)
        rows.append(dict(block=b,error=float(np.max(abs(out-ref))),peak_score_elements=info['peak_score_elements']))
    _,info=blocked(q,k,v,mask,2)
    print(json.dumps(dict(results=rows,dense_score_elements=49,last_row_trace=info['traces'][-1],
                         outputs=ref.tolist(),all_masked_policy='zero output, not a normalized probability distribution')))


if __name__=='__main__':
    main()
