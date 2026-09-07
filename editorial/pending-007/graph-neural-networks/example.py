import numpy as np

M = np.array([[.5,-.25],[.1,.4]])
S = np.array([[.2,.3],[-.3,.2]])


def layer(features,edges,weights):
    h,edges,weights = np.asarray(features,dtype=float),np.asarray(edges),np.asarray(weights,dtype=float)
    if edges.size == 0:edges = np.empty((0,2),dtype=int)
    if h.ndim != 2 or h.shape[1] != 2 or not 1 <= len(h) <= 16 or edges.ndim != 2 or edges.shape[1] != 2 or edges.dtype.kind not in 'iu' or len(edges)>256 or weights.shape != (len(edges),):
        raise ValueError('Use small two-feature nodes and integer (source,destination) edges.')
    if not np.isfinite(h).all() or not np.isfinite(weights).all() or (edges.size and (edges.min()<0 or edges.max()>=len(h))):
        raise ValueError('Use finite data and valid node indices.')
    messages = h@M; aggregate = np.zeros_like(h)
    for (source,destination),weight in zip(edges,weights):aggregate[destination] += weight*messages[source]
    return np.tanh(h@S+aggregate)


def example():
    return np.array([[1,0],[0,1],[1,1],[.5,-.5]],dtype=float),np.array([[0,1],[1,0],[1,2],[2,1]]),np.array([1,1,2,2],dtype=float)


def permute(h,edges,order):
    order = np.asarray(order,dtype=int); inverse = np.empty_like(order); inverse[order] = np.arange(len(order))
    return h[order],inverse[edges]


def cycle_edges(groups):
    result = []
    for group in groups:
        for i,node in enumerate(group):
            nxt = group[(i+1)%len(group)]; result += [(node,nxt),(nxt,node)]
    return np.array(result,dtype=int)


def graph_embedding(edges,steps=4):
    h = np.ones((6,2)); weights = np.ones(len(edges))
    for _ in range(steps):h = layer(h,edges,weights)
    return h.sum(axis=0)


if __name__ == '__main__':
    h,edges,weights = example(); out = layer(h,edges,weights)
    order = [2,0,3,1]; ph,pe = permute(h,edges,order)
    print('node updates',out.round(9).tolist(),'graph sum',out.sum(axis=0).round(9).tolist())
    print('permutation discrepancy',float(np.max(np.abs(layer(ph,pe,weights)-out[order]))))
    cycle = graph_embedding(cycle_edges([list(range(6))]))
    triangles = graph_embedding(cycle_edges([[0,1,2],[3,4,5]]))
    print('six-cycle / two-triangle embeddings',cycle.round(9).tolist(),triangles.round(9).tolist())
    print('raw-feature sum collision',sum([0,2]),sum([1,1]))
