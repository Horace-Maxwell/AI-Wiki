"""Original YOLO-v1-style grid-head surrogate; structured slots, not a Darknet binary layout."""
import numpy as np


def inspect(prediction, boxes_per_cell):
    p = np.asarray(prediction, dtype=float)
    if type(boxes_per_cell) is not int or boxes_per_cell < 1:
        raise ValueError('boxes_per_cell must be a positive integer')
    if p.ndim != 3 or p.shape[0] < 1 or p.shape[0] != p.shape[1]:
        raise ValueError('prediction must be an S-by-S-by-P grid')
    classes = p.shape[2] - 5*boxes_per_cell
    if classes < 1 or not np.isfinite(p).all():
        raise ValueError('finite box/confidence slots and at least one class required')
    return p, p.shape[0], classes


def decode(prediction, boxes_per_cell=2):
    """Slots per box: cell x/y offsets, signed root width/height, confidence."""
    p, side, classes = inspect(prediction, boxes_per_cell)
    raw = p[..., :5*boxes_per_cell].reshape(side, side, boxes_per_cell, 5)
    row, col = np.indices((side, side))
    xy = (raw[..., :2] + np.stack([col, row], axis=-1)[..., None, :])/side
    with np.errstate(over='ignore', invalid='ignore'):
        size = raw[..., 2:4]**2
        corners = np.concatenate([xy-size/2, xy+size/2], axis=-1)
        scores = raw[..., 4, None] * p[..., None, 5*boxes_per_cell:]
    if not np.isfinite(corners).all() or not np.isfinite(scores).all():
        raise ValueError('decoded outputs exceed numerical range')
    return corners, scores


def overlap(a, b):
    """Half-open xyxy; predicted zero area is allowed, truth has positive area."""
    lengths = np.r_[a[2:]-a[:2], b[2:]-b[:2]]
    scale = lengths.max()
    if scale <= 0 or not np.isfinite(lengths).all() or (lengths < 0).any():
        raise ValueError('invalid box lengths')
    lengths /= scale
    intersection = (np.maximum(0, np.minimum(a[2:],b[2:])-np.maximum(a[:2],b[:2]))/scale).prod()
    union = lengths[:2].prod()+lengths[2:].prod()-intersection
    if union <= 0 or not np.isfinite(union):
        raise ValueError('invalid union area')
    return float(intersection/union)


def assign(prediction, truth, boxes_per_cell=2):
    """Freeze assignment and IoU targets. Truth rows: (class, cx, cy, width, height)."""
    p, side, classes = inspect(prediction, boxes_per_cell)
    corners, _ = decode(p, boxes_per_cell)
    records, occupied = [], set()
    for class_id, cx, cy, width, height in truth:
        if type(class_id) is not int or not 0 <= class_id < classes:
            raise ValueError('invalid class id')
        target = np.array([cx, cy, width, height], dtype=float)
        if not np.isfinite(target).all() or not (0 <= cx < 1 and 0 <= cy < 1 and 0 < width <= 1 and 0 < height <= 1):
            raise ValueError('truth needs normalized centers and positive sizes at most one')
        row, col = int(cy*side), int(cx*side)
        if (row,col) in occupied:
            raise ValueError('two truth objects in one cell cannot fit this target representation')
        occupied.add((row,col))
        gt = np.r_[target[:2]-target[2:]/2, target[:2]+target[2:]/2]
        ious = np.array([overlap(b,gt) for b in corners[row,col]])
        if ious.max() > 0:
            winner = int(np.argmax(ious))
        else:
            b = corners[row,col]
            center_size = np.c_[(b[:,:2]+b[:,2:])/2, b[:,2:]-b[:,:2]]
            winner = int(np.argmin(np.linalg.norm(center_size-target,axis=1)))
        encoded = np.array([cx*side-col, cy*side-row, np.sqrt(width), np.sqrt(height)])
        records.append((row,col,winner,class_id,encoded,float(ious[winner])))
    return records


def objective(prediction, plan, boxes_per_cell=2, coord_weight=5., noobject_weight=.5):
    """Explicit SSE surrogate and its true gradient, with the supplied plan held fixed."""
    p, side, classes = inspect(prediction, boxes_per_cell)
    if not np.isfinite([coord_weight,noobject_weight]).all() or min(coord_weight,noobject_weight) < 0:
        raise ValueError('weights must be finite and nonnegative')
    raw = p[...,:5*boxes_per_cell].reshape(side,side,boxes_per_cell,5)
    gradient = np.zeros_like(p)
    gbox = gradient[...,:5*boxes_per_cell].reshape(side,side,boxes_per_cell,5)
    conf = raw[...,4]
    gbox[...,4] = 2*noobject_weight*conf
    parts = {'coordinate':0., 'object':0., 'noobject':float(noobject_weight*np.sum(conf**2)), 'class':0.}
    used = set()
    for row,col,winner,class_id,target,iou_target in plan:
        if not (0 <= row < side and 0 <= col < side and 0 <= winner < boxes_per_cell and 0 <= class_id < classes):
            raise ValueError('plan indices outside grid')
        if (row,col) in used:
            raise ValueError('duplicate cell in plan')
        used.add((row,col))
        target = np.asarray(target,float)
        if target.shape != (4,) or not np.isfinite(target).all() or not np.isfinite(iou_target) or not 0 <= iou_target <= 1:
            raise ValueError('invalid frozen target')
        error = raw[row,col,winner,:4]-target
        parts['coordinate'] += float(coord_weight*np.sum(error**2))
        gbox[row,col,winner,:4] = 2*coord_weight*error
        value = conf[row,col,winner]
        parts['noobject'] -= float(noobject_weight*value**2)
        parts['object'] += float((value-iou_target)**2)
        gbox[row,col,winner,4] = 2*(value-iou_target)
        expected = np.zeros(classes)
        expected[class_id] = 1.
        error = p[row,col,5*boxes_per_cell:] - expected
        parts['class'] += float(np.sum(error**2))
        gradient[row,col,5*boxes_per_cell:] = 2*error
    return float(sum(parts.values())), parts, gradient


def linear_head(features, weights, side, boxes_per_cell, classes):
    """All grid slots see the same full-image feature vector; no CNN backbone here."""
    x, w = np.asarray(features,float), np.asarray(weights,float)
    if any(type(n) is not int or n < 1 for n in [side,boxes_per_cell,classes]):
        raise ValueError('head dimensions must be positive integers')
    count = side*side*(5*boxes_per_cell+classes)
    if x.ndim != 1 or w.shape != (len(x),count) or not np.isfinite(x).all() or not np.isfinite(w).all():
        raise ValueError('invalid feature/weight shapes or values')
    return (x @ w).reshape(side,side,5*boxes_per_cell+classes)


def decode_v3(prediction, anchors):
    """H x W x A x (5+C) logits; anchor widths/heights are image-normalized."""
    p, a = np.asarray(prediction,float), np.asarray(anchors,float)
    if (p.ndim != 4 or min(p.shape[:3]) < 1 or p.shape[-1] < 6
            or a.shape != (p.shape[2],2) or not np.isfinite(p).all()
            or not np.isfinite(a).all() or (a <= 0).any()):
        raise ValueError('finite grid logits and positive A-by-2 anchors required')
    height, width = p.shape[:2]
    row, col = np.indices((height,width))

    def sigmoid(x):
        e = np.exp(-np.abs(x))
        return np.where(x >= 0, 1/(1+e), e/(1+e))

    xy = (sigmoid(p[...,:2])+np.stack([col,row],axis=-1)[...,None,:2])/[width,height]
    with np.errstate(over='ignore',invalid='ignore'):
        size = a*np.exp(p[...,2:4])
        corners = np.concatenate([xy-size/2,xy+size/2],axis=-1)
    if not np.isfinite(corners).all():
        raise ValueError('decoded outputs exceed numerical range')
    scores = sigmoid(p[...,4,None])*sigmoid(p[...,5:])
    return corners, scores


if __name__ == '__main__':
    # Initial weights are chosen for hand-computable outputs, not learned recognition.
    desired = np.array([.5,.5,np.sqrt(.4),np.sqrt(.2),.7, .1,.1,.2,.2,.2, .8,.2])
    image_features = np.r_[np.arange(1,5.)/4, 1.]
    image_features /= np.linalg.norm(image_features)
    weights = np.outer(image_features,desired)
    p = linear_head(image_features,weights,1,2,2)
    truth = [(0,.5,.5,.4,.2)]
    plan = assign(p,truth)
    value, parts, gradient = objective(p,plan)
    updated = weights-.1*np.outer(image_features,gradient.ravel())
    next_p = linear_head(image_features,updated,1,2,2)
    print('responsible box:',plan[0][2])
    print('loss parts:',{k:round(v,6) for k,v in parts.items()})
    print('fixed-plan loss:',round(value,6),'->',round(objective(next_p,plan)[0],6))
    print('class-0 scores:',np.round(decode(p)[1][0,0,:,0],6).tolist())
    v3_boxes, v3_scores = decode_v3(np.zeros((1,1,1,7)), [[.4,.2]])
    print('v3 zero-logit box:',np.round(v3_boxes[0,0,0],6).tolist())
    print('v3 independent-class scores:',v3_scores[0,0,0].tolist())
