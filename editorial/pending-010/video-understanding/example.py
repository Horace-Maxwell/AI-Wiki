"""Original small video-time experiments. No pretrained network or decoder."""
import json
import numpy as np


def sample_timestamps(presentation_times, requested_times):
    pts, query = np.asarray(presentation_times, float), np.asarray(requested_times, float)
    if pts.ndim != 1 or not len(pts) or query.ndim != 1 or not len(query):
        raise ValueError('Nonempty timestamp vectors required')
    if not np.isfinite(pts).all() or not np.isfinite(query).all() or (np.diff(pts) <= 0).any():
        raise ValueError('Presentation timestamps must be finite and increasing')
    if (query < pts[0]).any() or (query > pts[-1]).any():
        raise ValueError('Requested times outside the available range')
    right = np.searchsorted(pts, query).clip(0, len(pts)-1)
    left = np.maximum(right-1, 0)
    # Ties choose the earlier decoded frame; repeated indices are allowed.
    return np.where(query-pts[left] <= pts[right]-query, left, right)


def attention(x, weights, causal=False):
    """One-head attention with an output projection and residual, no LN/MLP."""
    x = np.asarray(x, float)
    if x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError('A nonempty finite sequence is required')
    n,d = x.shape
    if len(weights) != 4 or any(w.shape != (d,d) or not np.isfinite(w).all() for w in weights):
        raise ValueError('Expected four finite D by D projection matrices')
    wq,wk,wv,wo = weights
    q,k,v = x@wq, x@wk, x@wv
    logits = q@k.T / np.sqrt(d)
    if causal:
        logits = np.where(np.tri(n,dtype=bool),logits,-np.inf)
    a = np.exp(logits-logits.max(axis=1,keepdims=True))
    a /= a.sum(axis=1,keepdims=True)
    context = a@v
    return x+context@wo, (x,weights,q,k,v,a,context)


def attention_backward(cache, gradient):
    x,weights,q,k,v,a,context = cache
    wq,wk,wv,wo = weights
    dc = gradient@wo.T
    da,dv = dc@v.T, a.T@dc
    dl = a*(da-(da*a).sum(axis=1,keepdims=True)) / np.sqrt(x.shape[1])
    dq,dk = dl@k,dl.T@q
    dx = gradient+dq@wq.T+dk@wk.T+dv@wv.T
    return dx, [x.T@dq,x.T@dk,x.T@dv,context.T@gradient]


def divided_attention(x, temporal_weights, spatial_weights, causal=False):
    x = np.asarray(x,float)
    if x.ndim != 3 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError('Expected nonempty T by P by D features')
    temporal = np.empty_like(x);tc=[];sc=[];output=np.empty_like(x)
    for p in range(x.shape[1]):
        temporal[:,p],cache=attention(x[:,p],temporal_weights,causal);tc.append(cache)
    for t in range(x.shape[0]):
        output[t],cache=attention(temporal[t],spatial_weights);sc.append(cache)
    return output,(tc,sc)


def divided_backward(cache, gradient):
    tc,sc=cache;dt=np.empty_like(gradient);dx=np.empty_like(gradient)
    spatial=[np.zeros_like(w) for w in sc[0][1]]
    temporal=[np.zeros_like(w) for w in tc[0][1]]
    for t in range(len(sc)):
        dt[t],dw=attention_backward(sc[t],gradient[t])
        spatial=[a+b for a,b in zip(spatial,dw)]
    for p in range(len(tc)):
        dx[:,p],dw=attention_backward(tc[p],dt[:,p])
        temporal=[a+b for a,b in zip(temporal,dw)]
    return dx,temporal,spatial


def attention_pair_counts(frames, patches):
    if any(not isinstance(v,int) or isinstance(v,bool) or v < 1 for v in [frames,patches]):
        raise ValueError('Positive integer dimensions required')
    # One head, no class token: score entries, not total FLOPs or measured memory.
    return {'joint':(frames*patches)**2,
            'divided':patches*frames**2+frames*patches**2}


def tube_mask(frames, patches, hidden_patches, seed=0):
    if any(not isinstance(v,int) or isinstance(v,bool) for v in [frames,patches,hidden_patches]) or frames < 1 or not 0 < hidden_patches < patches:
        raise ValueError('Require at least one visible and one hidden spatial patch')
    selected=np.random.default_rng(seed).choice(patches,hidden_patches,replace=False)
    mask=np.zeros((frames,patches),dtype=bool);mask[:,selected]=True
    return mask


def masked_mse(prediction, target, mask):
    p,t=np.asarray(prediction,float),np.asarray(target,float);mask=np.asarray(mask)
    if p.shape != t.shape or p.ndim != 3 or not all(p.shape) or mask.shape != p.shape[:2] or mask.dtype != bool or not mask.any():
        raise ValueError('Matching T/P/D arrays and a nonempty boolean T/P mask required')
    if not np.isfinite(p).all() or not np.isfinite(t).all():
        raise ValueError('Nonfinite reconstruction')
    residual=p-t;gradient=np.zeros_like(p)
    gradient[mask]=2*residual[mask]/residual[mask].size
    return float(np.mean(residual[mask]**2)),gradient


def demo():
    rng=np.random.default_rng(41)
    x=rng.normal(size=(3,2,3))
    wt=[rng.normal(0,.2,size=(3,3)) for _ in range(4)]
    ws=[rng.normal(0,.2,size=(3,3)) for _ in range(4)]
    y,cache=divided_attention(x,wt,ws)
    reverse,_=divided_attention(x[::-1],wt,ws)
    position=np.arange(3)[:,None,None]*np.array([.1,.3,-.2])[None,None,:]
    ordered,_=divided_attention(x+position,wt,ws)
    reversed_content,_=divided_attention(x[::-1]+position,wt,ws)
    target=rng.normal(size=y.shape)
    loss=float(np.mean((y-target)**2));g=2*(y-target)/y.size
    dx,dt,ds=divided_backward(cache,g)
    updated,_=divided_attention(x,[a-.1*b for a,b in zip(wt,dt)],[a-.1*b for a,b in zip(ws,ds)])
    pts=np.array([0.,.04,.08,.13,.20,.28,.40])
    requested=np.array([0.,.20,.40]);ids=sample_timestamps(pts,requested)
    event=(pts >= .07)&(pts < .10)
    tube=tube_mask(3,4,3,seed=2)
    # Static content: a visible temporal copy can trivialize reconstruction.
    static=np.broadcast_to(np.arange(4)[None,:,None],(3,4,1)).astype(float)
    frame_mask=np.zeros((3,4),bool);frame_mask[1]=True
    copied=np.broadcast_to(static[0:1],static.shape).copy()
    copy_loss,_=masked_mse(copied,static,frame_mask)
    world=np.arange(4,dtype=float);camera=np.zeros(4)
    static_world=np.zeros(4);moving_camera=-np.arange(4,dtype=float)
    return {'sampling':{'available_times':pts.tolist(),'requested_times':requested.tolist(),'selected_indices':ids.tolist(),'event_frames':np.flatnonzero(event).tolist(),'sampled_event':bool(event[ids].any())},
            'without_position_reversal_mean_difference':float(np.max(np.abs(y.mean(axis=(0,1))-reverse.mean(axis=(0,1))))),
            'with_position_reversal_mean_difference':float(np.max(np.abs(ordered.mean(axis=(0,1))-reversed_content.mean(axis=(0,1))))),
            'training':{'parameters':sum(w.size for w in wt+ws),'loss_before':loss,'loss_after':float(np.mean((updated-target)**2)),'input_gradient_norm':float(np.linalg.norm(dx))},
            'score_entries':attention_pair_counts(8,196),'tube_mask':tube.astype(int).tolist(),'static_frame_copy_mse':copy_loss,
            'camera_ambiguity':{'moving_object':(world-camera).tolist(),'moving_camera':(static_world-moving_camera).tolist()}}


if __name__ == '__main__':
    print(json.dumps(demo(),indent=2))
