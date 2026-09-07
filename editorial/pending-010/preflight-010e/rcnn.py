"""Original R-CNN-family teaching operators on supplied features, not a trained detector."""
import numpy as np


def box(value):
    value = np.asarray(value, dtype=float)
    if value.shape != (4,) or not np.isfinite(value).all():
        raise ValueError('expected four finite xyxy coordinates')
    with np.errstate(over='ignore'):
        size = value[2:] - value[:2]
    if not np.isfinite(size).all() or (size <= 0).any():
        raise ValueError('box dimensions must be finite and positive')
    return value


def center_size(value):
    b = box(value)
    size = b[2:] - b[:2]
    return b[:2] + size/2, size


def encode(anchor, target):
    a, size = center_size(anchor)
    t, target_size = center_size(target)
    with np.errstate(over='ignore', invalid='ignore'):
        result = np.r_[(t-a)/size, np.log(target_size)-np.log(size)]
    if not np.isfinite(result).all():
        raise ValueError('box deltas exceed the supported numerical range')
    return result


def decode(anchor, delta):
    a, size = center_size(anchor)
    delta = np.asarray(delta, dtype=float)
    if delta.shape != (4,) or not np.isfinite(delta).all():
        raise ValueError('expected four finite deltas')
    with np.errstate(over='ignore', invalid='ignore', under='ignore'):
        center = a + delta[:2]*size
        new_size = np.exp(np.log(size)+delta[2:])
        result = np.r_[center-new_size/2, center+new_size/2]
    return box(result)


def roi_pool(features, region, output=(2, 2)):
    """Explicit floor/ceil half-open bins; not bit-identical to original Caffe quantization."""
    f = np.asarray(features, dtype=float)
    if f.ndim != 3 or min(f.shape) < 1 or not np.isfinite(f).all():
        raise ValueError('features must be a finite HWC array')
    if len(output) != 2 or any(type(n) is not int or n < 1 for n in output):
        raise ValueError('output dimensions must be positive integers')
    x0, y0, x1, y1 = box(region)
    if x0 < 0 or y0 < 0 or x1 > f.shape[1] or y1 > f.shape[0]:
        raise ValueError('RoI must lie within feature coordinates')
    x0, y0, x1, y1 = int(np.floor(x0)), int(np.floor(y0)), int(np.ceil(x1)), int(np.ceil(y1))
    rows, cols = output
    pooled = np.empty((rows, cols, f.shape[2]))
    for y in range(rows):
        lo_y = y0 + int(np.floor(y*(y1-y0)/rows))
        hi_y = y0 + int(np.ceil((y+1)*(y1-y0)/rows))
        for x in range(cols):
            lo_x = x0 + int(np.floor(x*(x1-x0)/cols))
            hi_x = x0 + int(np.ceil((x+1)*(x1-x0)/cols))
            pooled[y, x] = f[lo_y:hi_y, lo_x:hi_x].max(axis=(0, 1))
    return pooled


def fast_loss(logits, deltas, label, target=None, weight=1.0):
    """Fast R-CNN loss and output gradients; raw targets, background class zero."""
    logits, deltas = np.asarray(logits, float), np.asarray(deltas, float)
    if logits.ndim != 1 or len(logits) < 2 or deltas.shape != (len(logits)-1, 4):
        raise ValueError('K+1 logits and K-by-4 regression values required')
    if not np.isfinite(logits).all() or not np.isfinite(deltas).all():
        raise ValueError('outputs must be finite')
    if type(label) is not int or not 0 <= label < len(logits):
        raise ValueError('invalid target class')
    if not np.isfinite(weight) or weight < 0:
        raise ValueError('loss weight must be finite and nonnegative')
    with np.errstate(over='ignore'):
        shifted = logits - logits.max()
    if not np.isfinite(shifted).all():
        raise ValueError('logit differences exceed the supported range')
    p = np.exp(shifted); p /= p.sum()
    loss = np.log(np.exp(shifted).sum()) - shifted[label]
    dlogit = p.copy(); dlogit[label] -= 1
    dbox = np.zeros_like(deltas)
    if label:
        target = np.asarray(target, float)
        if target.shape != (4,) or not np.isfinite(target).all():
            raise ValueError('foreground needs four finite regression targets')
        with np.errstate(over='ignore'):
            error = deltas[label-1] - target
        if not np.isfinite(error).all():
            raise ValueError('regression errors exceed the supported range')
        magnitude = np.abs(error)
        clipped = np.minimum(magnitude, 1)
        loss += weight*(.5*clipped**2 + (magnitude-clipped)).sum()
        dbox[label-1] = weight*np.clip(error, -1, 1)
    return float(loss), dlogit, dbox


def anchors(height, width, sizes=((2., 2.), (4., 2.)), stride=2.):
    if type(height) is not int or type(width) is not int or min(height, width) < 1:
        raise ValueError('positive integer grid dimensions required')
    sizes = np.asarray(sizes, float)
    if sizes.ndim != 2 or sizes.shape[1] != 2 or len(sizes) == 0:
        raise ValueError('anchor sizes must be K-by-2 width/height pairs')
    if not np.isfinite(sizes).all() or (sizes <= 0).any() or not np.isfinite(stride) or stride <= 0:
        raise ValueError('sizes and stride must be finite and positive')
    result = []
    for y in range(height):
        for x in range(width):
            center = np.array([(x+.5)*stride, (y+.5)*stride])
            for size in sizes:
                result.append(box(np.r_[center-size/2, center+size/2]))
    return np.stack(result)


def iou(a, b):
    a, b = box(a), box(b)
    sizes = np.r_[a[2:]-a[:2], b[2:]-b[:2]]
    scale = sizes.max(); sizes /= scale
    inter = np.maximum(0, np.minimum(a[2:], b[2:])-np.maximum(a[:2], b[:2]))/scale
    intersection = inter.prod()
    union = sizes[:2].prod()+sizes[2:].prod()-intersection
    if not np.isfinite(union) or union <= 0:
        raise ValueError('unsupported box-area range')
    return float(intersection/union)


def anchor_labels(candidate_boxes, truth):
    """1 positive, 0 negative, -1 ignored; all exact best ties are positive by local policy."""
    candidate_boxes, truth = [box(a) for a in candidate_boxes], [box(b) for b in truth]
    if not candidate_boxes:
        return np.empty(0, dtype=int)
    if not truth:
        return np.zeros(len(candidate_boxes), dtype=int)
    overlaps = np.array([[iou(a, b) for b in truth] for a in candidate_boxes])
    best = overlaps.max(axis=1)
    result = np.full(len(candidate_boxes), -1)
    result[best < .3] = 0
    result[(best > .7) | (overlaps == overlaps.max(axis=0)).any(axis=1)] = 1
    return result


def rpn(features, spatial, object_head, box_head, sizes=((2.,2.),(4.,2.)), stride=2.):
    """3x3 same convolution + ReLU + two 1x1 heads; no biases, clipping or NMS."""
    f = np.asarray(features, float)
    spatial, object_head, box_head = (np.asarray(w,float) for w in (spatial, object_head, box_head))
    if f.ndim != 3 or min(f.shape) < 1 or not np.isfinite(f).all():
        raise ValueError('features must be finite HWC')
    if spatial.ndim != 4 or spatial.shape[:3] != (3,3,f.shape[2]) or spatial.shape[3] < 1:
        raise ValueError('spatial weights must have shape 3,3,C,D')
    base = anchors(f.shape[0], f.shape[1], sizes, stride)
    k, hidden = len(sizes), spatial.shape[3]
    if object_head.shape != (hidden,2*k) or box_head.shape != (hidden,4*k):
        raise ValueError('head shapes must be D-by-2K and D-by-4K')
    if not all(np.isfinite(w).all() for w in [spatial,object_head,box_head]):
        raise ValueError('weights must be finite')
    padded = np.pad(f,((1,1),(1,1),(0,0)))
    z = np.empty((f.shape[0],f.shape[1],hidden))
    for y in range(f.shape[0]):
        for x in range(f.shape[1]):
            z[y,x] = np.einsum('ijc,ijcd->d',padded[y:y+3,x:x+3],spatial)
    z = np.maximum(z,0)
    logits = (z @ object_head).reshape(-1,2)
    shifted = logits-logits.max(axis=1,keepdims=True)
    probabilities = np.exp(shifted); probabilities /= probabilities.sum(axis=1,keepdims=True)
    delta = (z @ box_head).reshape(-1,4)
    proposals = np.stack([decode(a,d) for a,d in zip(base,delta)])
    return base, probabilities[:,1], proposals


if __name__ == '__main__':
    anchor, target = (0,0,4,2), (1,1,7,5)
    delta = encode(anchor,target)
    print('delta:', np.round(delta,6).tolist())
    print('decoded:', np.round(decode(anchor,delta),6).tolist())
    f = np.arange(32,dtype=float).reshape(4,4,2)/32
    print('pooled channel 0:', roi_pool(f,(0,0,4,4))[:,:,0].tolist())
    loss, _, gradient = fast_loss([0,1,-1],np.zeros((2,4)),1,[.5,0,0,0])
    print('Fast loss:', round(loss,6), 'box gradient:', gradient[0].tolist())
    rng = np.random.default_rng(17)
    base, scores, proposals = rpn(f,rng.normal(0,.2,(3,3,2,3)),rng.normal(0,.2,(3,4)),np.zeros((3,8)))
    print('RPN shapes:', base.shape, scores.shape, proposals.shape)
    print('labels:',anchor_labels([(0,0,1,1),(0,0,.7,1),(0,0,.2,1)],[(0,0,1,1)]).tolist())
