import numpy as np


def leaky(x):return np.where(np.asarray(x)>=0,x,.2*np.asarray(x))


def gat(adjacency,features,projection,left,right):
    a,h,w,left,right = [np.asarray(v,dtype=float) for v in (adjacency,features,projection,left,right)]
    if a.ndim != 2 or a.shape[0] != a.shape[1] or not 1 <= len(a) <= 16 or h.ndim != 2 or len(h) != len(a) or w.ndim != 2 or w.shape[0] != h.shape[1] or left.shape != (w.shape[1],) or right.shape != left.shape or not all(np.isfinite(v).all() for v in (a,h,w,left,right)) or not np.all((a==0)|(a==1)):
        raise ValueError('Use a small binary adjacency and compatible finite features and attention parameters.')
    mask = (a>0)|np.eye(len(a),dtype=bool)  # row=receiver, column=sender
    z = h@w; scores = leaky((z@left)[:,None]+(z@right)[None,:])
    scores = np.where(mask,scores,-np.inf); shifted = scores-scores.max(axis=1,keepdims=True)
    weights = np.exp(shifted); weights /= weights.sum(axis=1,keepdims=True)
    return weights@z,weights


def example():
    a = np.array([[0,1,0,0],[1,0,1,0],[0,1,0,0],[0,0,0,0]],dtype=float)
    h = np.array([[1,0],[0,1],[1,1],[2,-1]],dtype=float); w = np.array([[1,.5],[-.5,1]])
    return a,h,w,np.array([.5,-.25]),np.array([1.,.5])


def score_comparison(query,keys):
    keys = np.asarray(keys,dtype=float)
    classic = leaky(query+keys)
    dynamic = leaky(query+keys)-leaky(-query+keys)
    return classic,dynamic


if __name__ == '__main__':
    output,weights = gat(*example())
    print('attention rows',weights.round(9).tolist(),'outputs',output.round(9).tolist())
    for query in (-1.,1.):
        classic,dynamic = score_comparison(query,[-1.,1.])
        print('query',query,'classic scores',classic.tolist(),'GATv2-style scores',dynamic.tolist())
    print('isolated-node attention',weights[3].tolist())
