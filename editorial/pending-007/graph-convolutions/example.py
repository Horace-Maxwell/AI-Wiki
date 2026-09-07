import numpy as np


def normalized_adjacency(adjacency):
    a = np.asarray(adjacency,dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1] or not 1 <= len(a) <= 16 or not np.isfinite(a).all() or np.any(a<0) or not np.allclose(a,a.T) or not np.allclose(np.diag(a),0):
        raise ValueError('Use a small nonnegative symmetric adjacency with zero diagonal.')
    augmented = a+np.eye(len(a)); degree = augmented.sum(axis=1)
    normalized = augmented/np.sqrt(degree[:,None]*degree[None,:])
    return normalized,degree


def gcn(adjacency,features,weights):
    s,_ = normalized_adjacency(adjacency)
    h,w = np.asarray(features,dtype=float),np.asarray(weights,dtype=float)
    if h.ndim != 2 or len(h) != len(s) or w.ndim != 2 or h.shape[1] != w.shape[0] or not 1 <= h.shape[1] <= 8 or not 1 <= w.shape[1] <= 8 or not np.isfinite(h).all() or not np.isfinite(w).all():
        raise ValueError('Use matching finite feature and projection matrices.')
    return np.maximum(s@h@w,0)


def example_adjacency():
    return np.array([[0,1,0,0],[1,0,1,0],[0,1,0,0],[0,0,0,0]],dtype=float)


def smooth(steps=40):
    s,degree = normalized_adjacency(example_adjacency()); state = np.array([1.,0,0,2.])
    for _ in range(steps):state = s@state
    return state,degree


if __name__ == '__main__':
    a = example_adjacency(); s,degree = normalized_adjacency(a)
    h = np.array([[1,0],[0,1],[1,1],[2,-1]],dtype=float); w = np.array([[1,-.5],[-.5,1]])
    print('degrees with self loops',degree.tolist(),'normalized row sums',s.sum(axis=1).round(9).tolist())
    print('GCN output',gcn(a,h,w).round(9).tolist())
    state,_ = smooth(); print('40 propagation steps',state.round(9).tolist(),'degree-rescaled values',(state/np.sqrt(degree)).round(9).tolist())
    print('connected-component limit',[2/7,float(np.sqrt(6)/7),2/7,2.])
