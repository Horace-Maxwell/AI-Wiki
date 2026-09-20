"""Original RoPE algebra and counterexamples; adjacent coordinate pairs."""
import json
import numpy as np


def rotate(x, positions, base=10000.):
    x = np.asarray(x, dtype=float);p = np.asarray(positions, dtype=float)
    if x.ndim != 2 or not x.size or max(x.shape)>128 or x.shape[1]%2 or p.shape != (len(x),):
        raise ValueError('bounded matrix with even width and matching positions required')
    if not np.isfinite(x).all() or not np.isfinite(p).all() or not np.isfinite(base) or base<=1:
        raise ValueError('finite inputs and base>1 required')
    f = base ** (-np.arange(0, x.shape[1], 2)/x.shape[1]);angle = p[:, None]*f
    c,s = np.cos(angle),np.sin(angle);y = np.empty_like(x)
    y[:,0::2] = x[:,0::2]*c - x[:,1::2]*s
    y[:,1::2] = x[:,0::2]*s + x[:,1::2]*c
    return y


def scores(q, k, qp, kp):return rotate(q,qp) @ rotate(k,kp).T / np.sqrt(np.shape(q)[1])


def demo():
    rng = np.random.default_rng(12);q=rng.normal(size=(5,8));k=rng.normal(size=(5,8));p=np.arange(5)
    direct=scores(q,k,p,p)
    relative=np.array([[q[i] @ rotate(k[j:j+1],[j-i])[0]/np.sqrt(8) for j in range(5)] for i in range(5)])
    delta=np.arange(17);unit=np.array([[1.,0.]])
    oscillation=(rotate(np.repeat(unit,len(delta),axis=0),delta) @ unit.T)[:,0]
    # A single common offset preserves logits; changing the position scale does not.
    return dict(norm_error=float(np.max(np.abs(np.linalg.norm(rotate(q,p),axis=1)-np.linalg.norm(q,axis=1)))),
                relative_identity_error=float(np.max(np.abs(direct-relative))),
                common_offset_error=float(np.max(np.abs(direct-scores(q,k,p+40,p+40)))),
                doubled_positions_gap=float(np.max(np.abs(direct-scores(q,k,2*p,2*p)))),
                cached_offset_error=float(np.max(np.abs(scores(q[3:],k,p[3:],p)-direct[3:]))),
                wrongly_reset_query_gap=float(np.max(np.abs(scores(q[3:],k,[0,1],p)-direct[3:]))),
                distances=delta.tolist(),single_pair_scores=oscillation.tolist(),
                adjacent_vs_split_half_note='This implementation rotates adjacent pairs; a different layout needs a consistent weight permutation.')


if __name__ == '__main__':print(json.dumps(demo(),indent=2))
