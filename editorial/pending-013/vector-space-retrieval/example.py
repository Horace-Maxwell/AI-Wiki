import json,math,re
from collections import Counter,defaultdict

DOCUMENTS=(
 'repair bicycle brake cable',
 'bicycle brake adjustment guide',
 'bicycle paint blue frame',
 'car brake cable repair',
 'cycle stopping wire replacement',
 'repair bicycle brake cable cable cable',
 '',
 'brake cable bicycle repair',
 'cell cycle stopping research',
)

def tokens(text):
    if not isinstance(text,str) or len(text)>2000:raise ValueError('text of at most2000 characters required')
    return re.findall(r'[a-z]+',text.lower())

def corpus(documents):
    if not isinstance(documents,(list,tuple)) or not 1<=len(documents)<=100:raise ValueError('one to100 documents required')
    return [tokens(d) for d in documents]


import numpy as np

def fit(documents=DOCUMENTS):
    rows=corpus(documents);vocab=sorted(set(t for ts in rows for t in ts));counts=[Counter(ts) for ts in rows];df=np.array([sum(t in c for c in counts) for t in vocab]);idf=np.log((1+len(rows))/(1+df))+1
    return dict(vocab=vocab,idf=idf,counts=counts)

def weights(counts,vocab,idf,use_idf=True):
    v=np.array([1+math.log(counts[t]) if counts[t]>0 else 0. for t in vocab]);return v*idf if use_idf else v

def unit(v):
    v=np.asarray(v,dtype=float)
    if v.ndim!=1 or not np.isfinite(v).all():raise ValueError('finite vector required')
    # Rescale before squaring so finite extreme inputs retain their direction.
    scale=float(np.max(np.abs(v))) if v.size else 0.
    if scale==0:return np.zeros_like(v)
    w=v/scale;return w/np.linalg.norm(w)

def rank(query,documents=DOCUMENTS,document_idf=True):
    model=fit(documents);vocab=model['vocab'];idf=model['idf'];q=unit(weights(Counter(tokens(query)),vocab,idf));matrix=np.array([unit(weights(c,vocab,idf,document_idf)) for c in model['counts']]);scores=matrix@q
    return [dict(doc=i,score=float(scores[i])) for i in sorted(range(len(scores)),key=lambda i:(-scores[i],i)) if scores[i]>0]

def demo():
    model=fit();vocab=model['vocab'];idf=model['idf'];q=weights(Counter(tokens('bicycle brake cable')),vocab,idf);matrix=np.array([weights(c,vocab,idf) for c in model['counts']]);normed=np.array([unit(v) for v in matrix]);scores=normed@unit(q)
    geometry=[]
    for scale in [.5,1,2,4]:
        v=np.array([1.,1.])*scale;query=np.array([1.,0.]);geometry.append(dict(scale=scale,dot=float(v@query),cosine=float(unit(v)@unit(query)),squared_distance=float(np.sum((unit(v)-unit(query))**2))))
    return dict(documents=list(DOCUMENTS),vocabulary=vocab,idf=idf.tolist(),vectors=matrix.tolist(),normalized_vectors=normed.tolist(),query_vector=q.tolist(),scores=scores.tolist(),ranking=rank('bicycle brake cable'),document_without_idf=rank('bicycle brake cable',document_idf=False),order_collision=bool(np.array_equal(matrix[0],matrix[7])),geometry=geometry,unknown_query=rank('quasar'),empty_query=rank(''),scope='Sparse lexical coordinates stored densely for nine authored documents; no learned embeddings. Smoothed IDF, log TF and cosine are explicit conventions.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
