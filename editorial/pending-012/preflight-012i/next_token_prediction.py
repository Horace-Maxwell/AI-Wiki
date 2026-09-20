"""Document-aware teacher forcing, smoothing baseline and loss aggregation."""
import itertools
import json
import numpy as np

BOS=2
EOS=3


def pack(documents):
    inputs=[];labels=[];segments=[]
    if not documents:raise ValueError('At least one document required')
    for j,doc in enumerate(documents):
        doc=list(doc)
        if not doc or any(t not in (0,1) for t in doc):raise ValueError('Nonempty binary documents required')
        inputs.extend([BOS]+doc);labels.extend(doc+[EOS]);segments.extend([j]*(len(doc)+1))
    segments=np.array(segments);n=len(inputs)
    allowed=(segments[:,None]==segments[None,:]) & (np.arange(n)[None,:]<=np.arange(n)[:,None])
    return np.array(inputs),np.array(labels),segments,allowed


def fit_bigram(documents,alpha=1.):
    if not np.isfinite(alpha) or alpha<=0:raise ValueError('Positive finite smoothing required')
    counts=np.full((3,3),alpha) # input0/1/BOS, output0/1/EOS
    x,y,_,_=pack(documents)
    for a,b in zip(x,y):counts[a,2 if b==EOS else b]+=1
    return counts/counts.sum(axis=1,keepdims=True)


def evaluate(probabilities,documents):
    p=np.asarray(probabilities,float)
    if p.shape!=(3,3) or not np.isfinite(p).all() or (p<=0).any() or not np.allclose(p.sum(axis=1),1):
        raise ValueError('Strictly positive normalized bigram rows required')
    x,y,segments,_=pack(documents)
    losses=-np.log(p[x,np.where(y==EOS,2,y)])
    means=[float(losses[segments==j].mean()) for j in range(len(documents))]
    token_mean=float(losses.mean())
    return dict(token_mean=token_mean,document_mean=float(np.mean(means)),per_document=means,
                tokens=len(y),perplexity=float(np.exp(token_mean)))


def completed_mass(p,max_tokens):
    # Include immediate EOS (empty generated document), despite nonempty training docs.
    if max_tokens<0:raise ValueError('Nonnegative truncation required')
    total=0.
    for n in range(max_tokens+1):
        for sequence in itertools.product([0,1],repeat=n):
            prob=1.;previous=BOS
            for token in sequence:prob*=p[previous,token];previous=token
            total+=prob*p[previous,2]
    return float(total)


def demo():
    train=[[0,1],[0,1],[1,0,1],[1]];test=[[0],[1,1,0]]
    p=fit_bigram(train)
    x,y,segments,allowed=pack(test)
    naive=np.tril(np.ones_like(allowed,dtype=bool))
    return dict(probabilities=p.tolist(),inputs=x.tolist(),targets=y.tolist(),segments=segments.tolist(),
                document_mask=allowed.astype(int).tolist(),cross_document_edges=int((naive & ~allowed).sum()),
                evaluation=evaluate(p,test),completed_mass=[completed_mass(p,n) for n in range(7)],
                scope='Add-one bigram baseline; counts include EOS; independent packed documents use separate BOS, segments and masks')


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
