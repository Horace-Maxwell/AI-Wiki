import numpy as np


def coefficients(inputs):
    u = np.asarray(inputs,dtype=float)
    if u.ndim != 1 or not 1 <= len(u) <= 64 or not np.isfinite(u).all() or np.any(np.abs(u)>10):
        raise ValueError('Use 1 to 64 finite inputs with magnitude at most 10.')
    delta = np.logaddexp(0,u)
    a = np.exp(delta[:,None]*np.array([-1.,-2.]))
    b = delta[:,None]*np.column_stack((np.ones(len(u)),.5+.1*u))*u[:,None]
    c = np.column_stack((np.ones(len(u)),-.25*u))
    return a,b,c


def compose(earlier,later):
    a,b = earlier; c,d = later
    return c*a,c*b+d


def prefix_states(a,b,initial):
    length = len(a); size = 1 << (length-1).bit_length()
    identity = (np.ones(2),np.zeros(2)); tree = [identity for _ in range(2*size)]; calls = 0
    for i in range(length):tree[size+i] = (a[i],b[i])
    for i in range(size-1,0,-1):tree[i] = compose(tree[2*i],tree[2*i+1]); calls += 1
    output = np.zeros((length,2))
    def descend(node,prefix):
        nonlocal calls
        if node >= size:
            i = node-size
            if i < length:
                aa,bb = compose(prefix,tree[node]); calls += 1; output[i] = aa*initial+bb
            return
        descend(2*node,prefix)
        right_prefix = compose(prefix,tree[2*node]); calls += 1
        descend(2*node+1,right_prefix)
    descend(1,identity)
    return output,calls


def selective_scan(inputs,initial=None):
    u = np.asarray(inputs,dtype=float); a,b,c = coefficients(u)
    h = np.zeros(2) if initial is None else np.asarray(initial,dtype=float)
    if h.shape != (2,) or not np.isfinite(h).all():raise ValueError('Use a finite two-coordinate initial state.')
    states = []
    for aa,bb in zip(a,b):
        h = aa*h+bb; states.append(h.copy())
    states = np.array(states)
    return np.sum(c*states,axis=1)+.1*u,states,(a,b,c)


if __name__ == '__main__':
    u = np.array([1.,0,2,-1,0,.5,0,1]); y,states,(a,b,c) = selective_scan(u)
    tree,calls = prefix_states(a,b,np.zeros(2))
    print('output',y.round(9).tolist(),'tree / sequential state discrepancy',float(np.max(np.abs(tree-states))))
    print('affine compositions',calls,'for',len(u),'tokens; tree is evaluated serially on CPU')
    first = np.array([1.,0,0,0]); second = np.array([0.,1,0,0])
    discrepancy = selective_scan(first+second)[0]-selective_scan(first)[0]-selective_scan(second)[0]
    print('superposition discrepancy',discrepancy.round(9).tolist())
    print('zero-input state retention',selective_scan([0,0,0],[1,-1])[1].tolist())
