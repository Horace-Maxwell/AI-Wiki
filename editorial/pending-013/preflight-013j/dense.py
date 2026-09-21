"""Original authored-vector search experiment; no neural encoder is trained."""
import json
import numpy as np

VECTORS = np.array([[1,.8],[.1,1],[-1,0],[1,.9],[.8,1],[.9,1],[0,0],[1,.7],[-.7,.7]])
RELEVANT = {0,4,5,7}

def unit(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or not x.size or not np.isfinite(x).all():
        raise ValueError('finite nonempty matrix required')
    scale = np.max(np.abs(x), axis=1, keepdims=True)
    y = np.divide(x, scale, out=np.zeros_like(x), where=scale>0)
    norm = np.sqrt((y*y).sum(axis=1, keepdims=True))
    return np.divide(y, norm, out=np.zeros_like(y), where=norm>0)

def search(query, docs, k=4, probes=None, versions=('v1','v1')):
    if versions[0] != versions[1]:
        raise ValueError('query and index encoder versions differ')
    d = unit(docs); q = unit(np.asarray(query, dtype=float).reshape(1,-1))[0]
    if d.shape[1] != 2 or q.shape != (2,) or not 1 <= k <= 100:
        raise ValueError('two dimensions and k in 1..100 required')
    active = np.flatnonzero(np.any(d != 0, axis=1)).tolist()
    if not np.any(q):
        return dict(ids=[], comparisons=0, centroid_comparisons=0)
    centroids = np.array([[1.,0.],[0.,1.],[-1.,0.]])
    if probes is not None:
        if type(probes) is not int or not 1 <= probes <= 3:
            raise ValueError('probes must be 1..3')
        selected = sorted(range(3), key=lambda j:(-float(centroids[j]@q),j))[:probes]
        cells = np.argmax(d@centroids.T, axis=1)
        active = [i for i in active if int(cells[i]) in selected]
    scores = d@q
    # Quantized tie key makes this deliberately symmetric fixture reproducible.
    ids = sorted(active, key=lambda i:(-round(float(scores[i]),14),i))[:k]
    return dict(ids=ids, comparisons=len(active), centroid_comparisons=3 if probes else 0)

def demo():
    exact = search([1,1],VECTORS)
    rows=[]
    for probes in [1,2,3]:
        row=search([1,1],VECTORS,probes=probes)
        row.update(probes=probes,relevance_recall=len(set(row['ids'])&RELEVANT)/4,
                   exact_overlap=len(set(row['ids'])&set(exact['ids']))/4)
        rows.append(row)
    rotation=np.array([[0.,-1.],[1.,0.]])
    fresh=search(rotation@np.array([1.,1.]),VECTORS@rotation.T)
    stale=search(rotation@np.array([1.,1.]),VECTORS)
    return dict(exact=exact,exact_relevance_recall=len(set(exact['ids'])&RELEVANT)/4,
                probes=rows,fresh_ids=fresh['ids'],unsafe_stale_ids=stale['ids'],
                scope='Authored 2-D vectors; rotation mismatch deliberately bypasses version safety.')

if __name__ == '__main__':
    print(json.dumps(demo(),sort_keys=True,allow_nan=False))
