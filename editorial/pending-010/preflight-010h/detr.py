"""Original small DETR-style forward and set loss from supplied image features, using NumPy."""
import numpy as np


def minimum_assignment(cost):
    """Assign every target row to a distinct query column; return assignment and dual prices.

    Finite, moderate-magnitude costs; target count must not exceed query count.
    This is a primal-dual augmenting-path Hungarian variant, not SciPy's JV implementation.
    """
    c = np.asarray(cost,float)
    if c.ndim != 2 or not np.isfinite(c).all():
        raise ValueError('finite two-dimensional assignment costs required')
    targets,queries = c.shape
    if targets > queries:
        raise ValueError('more targets than query slots; cannot cover every target')
    if targets == 0:
        return np.empty(0,dtype=int),np.empty(0),np.zeros(queries)
    # Feasible prices: u_i + v_j <= c_ij, with v_j <= 0.
    u = np.r_[0.,c.min(axis=1)]
    v = np.zeros(queries+1)
    owner = np.zeros(queries+1,dtype=int)
    predecessor = np.zeros(queries+1,dtype=int)
    for target in range(1,targets+1):
        owner[0] = target  # Column zero is the alternating-tree root, not a query.
        used = np.zeros(queries+1,dtype=bool)
        slack = np.full(queries+1,np.inf)
        column = 0
        while True:
            used[column] = True
            row = owner[column]
            delta,next_column = np.inf,-1
            for j in range(1,queries+1):
                if used[j]:
                    continue
                reduced = c[row-1,j-1]-u[row]-v[j]
                if reduced < slack[j]:
                    slack[j] = reduced
                    predecessor[j] = column
                if slack[j] < delta:
                    delta,next_column = slack[j],j
            if next_column < 0 or not np.isfinite(delta):
                raise ValueError('assignment exceeds numerical range')
            for j in range(queries+1):
                if used[j]:
                    u[owner[j]] += delta
                    v[j] -= delta
                else:
                    slack[j] -= delta
            column = next_column
            if owner[column] == 0:
                break
        # Reverse matched/unmatched edges along the path to a free query.
        while column:
            previous = predecessor[column]
            owner[column] = owner[previous]
            column = previous
    assigned = np.full(targets,-1,dtype=int)
    for j in range(1,queries+1):
        if owner[j]:
            assigned[owner[j]-1] = j-1
    return assigned,u[1:],v[1:]


def softmax(values):
    z = np.asarray(values,float)
    shifted = z-z.max(axis=-1,keepdims=True)
    exp = np.exp(shifted)
    return exp/exp.sum(axis=-1,keepdims=True)


def sigmoid(values):
    z = np.asarray(values,float)
    exp = np.exp(-np.abs(z))
    return np.where(z >= 0,1/(1+exp),exp/(1+exp))


def layer_norm(values, epsilon=1e-5):
    """Per-token normalization; unit gain and zero bias in this small forward profile."""
    z = np.asarray(values,float)
    centered = z-z.mean(axis=-1,keepdims=True)
    return centered/np.sqrt(np.mean(centered**2,axis=-1,keepdims=True)+epsilon)


def sine_positions(padding, width=8):
    """Normalized cumulative valid-pixel coordinates, y features before x features."""
    mask = np.asarray(padding)
    if mask.ndim != 2 or mask.dtype.kind != 'b' or min(mask.shape) < 1:
        raise ValueError('a nonempty boolean H-by-W padding mask is required')
    if type(width) is not int or width < 4 or width % 4:
        raise ValueError('position width must be a positive multiple of four')
    valid = ~mask
    y,x = valid.cumsum(axis=0,dtype=float),valid.cumsum(axis=1,dtype=float)
    y = y/(y[-1:,:]+1e-6)*(2*np.pi)
    x = x/(x[:,-1:]+1e-6)*(2*np.pi)
    half = width//2
    frequency = 10000.**(2*(np.arange(half)//2)/half)
    axes=[]
    for coordinate in [y,x]:
        phase=coordinate[...,None]/frequency
        axes.append(np.stack([np.sin(phase[...,0::2]),np.cos(phase[...,1::2])],axis=-1).reshape(*mask.shape,half))
    return np.concatenate(axes,axis=-1).reshape(-1,width)


def attention(query, key, value, matrices, heads=2, padding=None):
    """Multi-head attention with zero projection biases; padding marks ignored keys."""
    q,k,v = (np.asarray(a,float) for a in [query,key,value])
    if q.ndim != 2 or k.ndim != 2 or v.shape != k.shape or q.shape[1] != k.shape[1] or len(k) == 0:
        raise ValueError('compatible nonempty-key attention matrices required')
    width=q.shape[1]
    if type(heads) is not int or heads < 1 or width == 0 or width % heads:
        raise ValueError('head count must divide model width')
    if len(matrices) != 4 or any(np.shape(w) != (width,width) for w in matrices):
        raise ValueError('four square attention projection matrices required')
    if not all(np.isfinite(a).all() for a in [q,k,v,*matrices]):
        raise ValueError('finite attention inputs required')
    mask=np.zeros(len(k),dtype=bool) if padding is None else np.asarray(padding)
    if mask.shape != (len(k),) or mask.dtype.kind != 'b' or mask.all():
        raise ValueError('padding must leave at least one valid key')
    dim=width//heads
    q,k,v=[(a @ w).reshape(len(a),heads,dim).transpose(1,0,2) for a,w in zip([q,k,v],matrices[:3])]
    scores=q @ k.transpose(0,2,1)/np.sqrt(dim)
    scores[...,mask]=-np.inf
    probabilities=softmax(scores)
    result=(probabilities @ v).transpose(1,0,2).reshape(-1,width) @ matrices[3]
    return result,probabilities


def initialize(input_width=3,width=8,classes=2,queries=4,seed=13):
    """Small random weights, not pretrained recognition; each decoder query is a parameter."""
    if any(type(n) is not int or n < 1 for n in [input_width,width,classes,queries]):
        raise ValueError('positive integer dimensions required')
    rng=np.random.default_rng(seed)
    def linear(a,b):return rng.normal(0,1/np.sqrt(a),(a,b)),np.zeros(b)
    def attn():return [linear(width,width)[0] for _ in range(4)]
    return {'input':linear(input_width,width),'queries':rng.normal(size=(queries,width)),
            'encoder':attn(),'encoder_ff':[linear(width,2*width),linear(2*width,width)],
            'self':attn(),'cross':attn(),'decoder_ff':[linear(width,2*width),linear(2*width,width)],
            'classes':linear(width,classes+1),'box':[linear(width,width),linear(width,width),linear(width,4)]}


def affine(x,weights):
    w,b=weights
    return x @ w+b


def feed_forward(x,layers):
    for layer in layers[:-1]:x=np.maximum(affine(x,layer),0)
    return affine(x,layers[-1])


def forward(features,positions,parameters,heads=2,padding=None,query_positions=None):
    """One post-norm encoder and one parallel decoder; no CNN backbone or training dropout."""
    x,pos=np.asarray(features,float),np.asarray(positions,float)
    queries=np.asarray(parameters['queries'] if query_positions is None else query_positions,float)
    if x.ndim != 2 or len(x) == 0 or pos.ndim != 2 or len(pos) != len(x) or queries.ndim != 2 or len(queries) == 0:
        raise ValueError('nonempty image-feature, position and query matrices required')
    if not all(np.isfinite(a).all() for a in [x,pos,queries]):raise ValueError('finite inputs required')
    memory=affine(x,parameters['input'])
    if memory.shape != pos.shape or queries.shape[1] != memory.shape[1]:
        raise ValueError('projected features, positions and queries must share model width')
    encoded,encoder_weights=attention(memory+pos,memory+pos,memory,parameters['encoder'],heads,padding)
    memory=layer_norm(memory+encoded)
    memory=layer_norm(memory+feed_forward(memory,parameters['encoder_ff']))
    content=np.zeros_like(queries)
    decoded,self_weights=attention(content+queries,content+queries,content,parameters['self'],heads)
    content=layer_norm(content+decoded)
    decoded,cross_weights=attention(content+queries,memory+pos,memory,parameters['cross'],heads,padding)
    content=layer_norm(content+decoded)
    content=layer_norm(content+feed_forward(content,parameters['decoder_ff']))
    content=layer_norm(content)  # The outer decoder also applies its final normalization.
    return {'logits':affine(content,parameters['classes']),
            'boxes':sigmoid(feed_forward(content,parameters['box'])),
            'memory':memory,'hidden':content,'encoder_attention':encoder_weights,
            'self_attention':self_weights,'cross_attention':cross_weights}


def corners(center_size):
    b=np.asarray(center_size,float)
    if b.ndim != 2 or b.shape[1] != 4 or not np.isfinite(b).all() or (b[:,2:] <= 0).any():
        raise ValueError('finite cx,cy,w,h with positive sizes required')
    return np.c_[b[:,:2]-b[:,2:]/2,b[:,:2]+b[:,2:]/2]


def generalized_iou(first,second):
    """Pairwise GIoU for positive-area xyxy boxes and their smallest enclosing rectangle."""
    a,b=np.asarray(first,float),np.asarray(second,float)
    for boxes in [a,b]:
        if boxes.ndim != 2 or boxes.shape[1] != 4 or not np.isfinite(boxes).all() or (boxes[:,2:] <= boxes[:,:2]).any():
            raise ValueError('positive-area finite xyxy boxes required')
    lower=np.maximum(a[:,None,:2],b[None,:,:2])
    upper=np.minimum(a[:,None,2:],b[None,:,2:])
    intersection=np.maximum(upper-lower,0).prod(axis=-1)
    union=(a[:,2:]-a[:,:2]).prod(axis=1)[:,None]+(b[:,2:]-b[:,:2]).prod(axis=1)[None,:]-intersection
    enclosure=(np.maximum(a[:,None,2:],b[None,:,2:])-np.minimum(a[:,None,:2],b[None,:,:2])).prod(axis=-1)
    return intersection/union-(enclosure-union)/enclosure


def validate_set(logits,predictions,truth,labels,weights):
    z,b,g,y,w=(np.asarray(a) for a in [logits,predictions,truth,labels,weights])
    if z.ndim != 2 or len(z) < 1 or z.shape[1] < 2 or not np.isfinite(z).all():
        raise ValueError('finite query-by-class logits including no-object required')
    corners(b);corners(g)
    if b.shape != (len(z),4) or len(g) > len(b) or y.shape != (len(g),):
        raise ValueError('box/label counts must fit the query capacity')
    if any(((a < 0) | (a > 1)).any() for a in [b,g]):
        raise ValueError('set-loss cxcywh coordinates must be image-normalized')
    if len(y) and (y.dtype.kind not in 'iu' or (y < 0).any() or (y >= z.shape[1]-1).any()):
        raise ValueError('target labels must be foreground integer class indices')
    if w.shape != (3,) or not np.isfinite(w).all() or (w < 0).any() or not w.any():
        raise ValueError('nonnegative class/L1/GIoU weights, at least one positive, required')
    return z.astype(float),b.astype(float),g.astype(float),y.astype(int),w.astype(float)


def matching_cost(logits,predictions,truth,labels,weights=(1.,5.,2.)):
    z,b,g,y,w=validate_set(logits,predictions,truth,labels,weights)
    probability=softmax(z)
    l1=np.abs(g[:,None,:]-b[None,:,:]).sum(axis=-1)
    giou=generalized_iou(corners(g),corners(b))
    return -w[0]*probability[:,y].T+w[1]*l1-w[2]*giou


def set_loss(logits,predictions,truth,labels,eos=.1,weights=(1.,5.,2.),assignment=None):
    """Actual normalized losses and class-logit gradient; no Transformer/box backprop here."""
    z,b,g,y,w=validate_set(logits,predictions,truth,labels,weights)
    if not np.isfinite(eos) or eos <= 0:raise ValueError('positive no-object class weight required')
    selected=minimum_assignment(matching_cost(z,b,g,y,w))[0] if assignment is None else np.asarray(assignment)
    if selected.shape != (len(g),) or selected.dtype.kind not in 'iu' or len(set(selected)) != len(g) or ((selected < 0) | (selected >= len(b))).any():
        raise ValueError('one distinct valid query per target required')
    target=np.full(len(z),z.shape[1]-1,dtype=int)
    target[selected]=y
    sample_weight=np.where(target == z.shape[1]-1,eos,1.)
    shifted=z-z.max(axis=1,keepdims=True)
    logp=shifted-np.log(np.exp(shifted).sum(axis=1,keepdims=True))
    classification=-w[0]*np.sum(sample_weight*logp[np.arange(len(z)),target])/sample_weight.sum()
    gradient=np.exp(logp)
    gradient[np.arange(len(z)),target]-=1
    gradient*=w[0]*sample_weight[:,None]/sample_weight.sum()
    normalizer=max(len(g),1)
    l1=w[1]*np.abs(b[selected]-g).sum()/normalizer
    giou=w[2]*np.sum(1-np.diag(generalized_iou(corners(b[selected]),corners(g))))/normalizer
    parts={'classification':float(classification),'L1':float(l1),'GIoU':float(giou)}
    return float(sum(parts.values())),parts,selected,gradient


if __name__ == '__main__':
    features=np.array([[1.,0,.2],[.3,.8,.1],[.1,.1,1.],[0,0,0]])
    padding=np.array([[False,False],[False,True]])
    positions=sine_positions(padding)
    parameters=initialize()
    result=forward(features,positions,parameters,padding=padding.ravel())
    truth=np.array([[.25,.3,.2,.2],[.7,.65,.3,.25]])
    labels=np.array([0,1])
    value,parts,assignment,gradient=set_loss(result['logits'],result['boxes'],truth,labels)
    updated=set_loss(result['logits']-.2*gradient,result['boxes'],truth,labels,assignment=assignment)[0]
    print('query boxes cxcywh:',np.round(result['boxes'],6).tolist())
    print('queries per target:',assignment.tolist())
    print('loss parts:',{k:round(v,6) for k,v in parts.items()})
    print('fixed-assignment logit step:',round(value,6),'->',round(updated,6))
    print('first cross-attention row:',np.round(result['cross_attention'][0,0],6).tolist())
    empty=set_loss(np.zeros((3,2)),np.tile([.5,.5,.2,.2],(3,1)),np.empty((0,4)),[])[0]
    print('empty-target loss:',round(empty,6))
