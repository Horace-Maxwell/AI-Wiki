"""Original product quantizer with Lloyd training, ADC and SDC; no Faiss dependency."""
import json
import math
import numpy as np

def matrix(x):
    x=np.asarray(x,dtype=float)
    if x.ndim!=2 or not 1<=len(x)<=2000 or not 1<=x.shape[1]<=32 or not np.isfinite(x).all() or np.max(np.abs(x))>1e6:
        raise ValueError('bounded nonempty matrix required')
    return x

def squared(x,y):return ((x[:,None,:]-y[None,:,:])**2).sum(axis=2)

def fit(x,parts=2,centroids=8,steps=30):
    x=matrix(x);n,d=x.shape
    if type(parts) is not int or parts<1 or d%parts or type(centroids) is not int or not 2<=centroids<=min(256,n):
        raise ValueError('parts must divide dimension;2..min(256,N) centroids')
    if type(steps) is not int or not 1<=steps<=100:raise ValueError('steps1..100 required')
    books=[];histories=[]
    for block in np.split(x,parts,axis=1):
        c=[block[0].copy()]
        while len(c)<centroids:c.append(block[int(np.argmax(squared(block,np.array(c)).min(axis=1)))].copy())
        c=np.array(c);history=[]
        for _ in range(steps):
            dist=squared(block,c);labels=dist.argmin(axis=1);history.append(float(dist.min(axis=1).mean()))
            updated=np.array([block[labels==j].mean(axis=0) if np.any(labels==j) else c[j] for j in range(centroids)])
            if np.array_equal(updated,c):break
            c=updated
        history.append(float(squared(block,c).min(axis=1).mean()));books.append(c);histories.append(history)
    return np.array(books),histories

def encode(x,books):
    x=matrix(x)
    if books.ndim!=3 or x.shape[1]!=books.shape[0]*books.shape[2] or not np.isfinite(books).all():raise ValueError('compatible finite codebooks required')
    return np.column_stack([squared(block,c).argmin(axis=1) for block,c in zip(np.split(x,len(books),axis=1),books)]).astype(np.uint8)

def validate_codes(codes,books):
    codes=np.asarray(codes)
    if books.ndim!=3 or not np.isfinite(books).all() or np.max(np.abs(books))>1e6:raise ValueError('bounded finite codebooks required')
    if codes.ndim!=2 or codes.shape[1]!=len(books) or not np.issubdtype(codes.dtype,np.integer) or np.any(codes<0) or np.any(codes>=books.shape[1]):raise ValueError('valid integer codes required')
    return codes

def decode(codes,books):
    codes=validate_codes(codes,books)
    return np.concatenate([books[j,codes[:,j]] for j in range(len(books))],axis=1)

def adc(query,codes,books,symmetric=False):
    q=matrix(np.asarray(query,dtype=float).reshape(1,-1));codes=validate_codes(codes,books)
    if q.shape[1]!=books.shape[0]*books.shape[2]:raise ValueError('query dimension mismatch')
    if symmetric:q=decode(encode(q,books),books)
    table=np.array([squared(block,c)[0] for block,c in zip(np.split(q,len(books),axis=1),books)])
    return table[np.arange(len(books))[None,:],codes].sum(axis=1)

def rank(values,k=5):return sorted(range(len(values)),key=lambda i:(float(values[i]),i))[:k]

def fixture():
    rng=np.random.default_rng(37);mix=rng.normal(size=(8,8))
    train=rng.normal(size=(256,8))@mix
    database=rng.normal(size=(128,8))@mix
    queries=rng.normal(size=(20,8))@mix
    return train,database,queries

def demo():
    train,database,queries=fixture();exact=[rank(squared(q[None,:],database)[0]) for q in queries];rows=[]
    for parts in [1,2,4,8]:
        books,_=fit(train,parts);codes=encode(database,books);reconstructed=decode(codes,books)
        adc_scores=[adc(q,codes,books) for q in queries];sdc_scores=[adc(q,codes,books,True) for q in queries]
        rows.append(dict(parts=parts,ideal_bits=parts*3,code_bytes=int(codes.nbytes),codebook_bytes=int(books.nbytes),
            reconstruction_mse=float(np.mean(np.sum((database-reconstructed)**2,axis=1))),
            adc_recall_at5=float(np.mean([len(set(rank(v))&set(e))/5 for v,e in zip(adc_scores,exact)])),
            sdc_recall_at5=float(np.mean([len(set(rank(v))&set(e))/5 for v,e in zip(sdc_scores,exact)])),
            table_max_error=float(max(np.max(np.abs(v-squared(q[None,:],reconstructed)[0])) for q,v in zip(queries,adc_scores)))))
    # Euclidean (not squared-distance) error is bounded by reconstruction error.
    bounds=np.linalg.norm(database-reconstructed,axis=1)
    worst=max(float(np.max(np.abs(np.sqrt(squared(q[None,:],database)[0])-np.sqrt(adc(q,codes,books)))-bounds)) for q in queries)
    return dict(rows=rows,original_database_bytes=int(database.nbytes),euclidean_bound_max_excess=worst,
        scope='Separate seeded synthetic training256/database128/query20 vectors;8 centroids per subspace; uint8 codes are not bit-packed; NumPy float64 codebooks.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
