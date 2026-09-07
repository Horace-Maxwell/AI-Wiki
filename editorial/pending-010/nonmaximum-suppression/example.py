"""Original NMS teaching program; continuous xyxy, one image, class-aware filtering."""
import math


def box(value):
    b = tuple(float(x) for x in value)
    if len(b) != 4 or not all(math.isfinite(x) for x in b):
        raise ValueError('box needs four finite coordinates')
    if not (0 < b[2] - b[0] < math.inf and 0 < b[3] - b[1] < math.inf):
        raise ValueError('box must have finite positive width and height')
    return b


def iou(first, second):
    a, b = box(first), box(second)
    lengths = (a[2]-a[0], a[3]-a[1], b[2]-b[0], b[3]-b[1])
    scale = max(lengths)
    aw, ah, bw, bh = (v / scale for v in lengths)
    iw = max(0.0, min(a[2], b[2]) - max(a[0], b[0])) / scale
    ih = max(0.0, min(a[3], b[3]) - max(a[1], b[1])) / scale
    intersection = iw * ih
    union = aw * ah + bw * bh - intersection
    if union <= 0 or not math.isfinite(union):
        raise ValueError('box areas exceed supported numerical range')
    return intersection / union


def prepare(boxes, scores, classes, threshold):
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError('IoU threshold must be in [0,1]')
    boxes = [box(b) for b in boxes]
    scores = [float(s) for s in scores]
    classes = [0]*len(boxes) if classes is None else list(classes)
    if len(boxes) != len(scores) or len(classes) != len(boxes):
        raise ValueError('boxes, scores and classes must have equal lengths')
    if any(not math.isfinite(s) for s in scores):
        raise ValueError('scores must be finite')
    if any(type(c) is not int for c in classes):
        raise ValueError('class labels must be integers')
    return boxes, scores, classes


def hard_nms(boxes, scores, threshold=0.5, classes=None):
    """One image; same-class suppression iff IoU > threshold; input-index ties."""
    boxes, scores, classes = prepare(boxes, scores, classes, threshold)
    remaining = sorted(range(len(boxes)), key=lambda i: (-scores[i], i))
    kept = []
    while remaining:
        best = remaining[0]
        kept.append(best)
        remaining = [i for i in remaining[1:]
                     if classes[i] != classes[best] or iou(boxes[best], boxes[i]) <= threshold]
    return kept


def soft_nms(boxes, scores, threshold=0.5, classes=None,
             method='linear', sigma=0.5, min_score=0.0):
    """Re-select after each decay; linear uses >= threshold, Gaussian decays all overlaps."""
    boxes, scores, classes = prepare(boxes, scores, classes, threshold)
    if method not in ('linear', 'gaussian'):
        raise ValueError('unknown score decay method')
    if any(s < 0 for s in scores):
        raise ValueError('soft decay requires nonnegative scores')
    if not math.isfinite(sigma) or sigma <= 0:
        raise ValueError('sigma must be finite and positive')
    if not math.isfinite(min_score) or min_score < 0:
        raise ValueError('minimum score must be finite and nonnegative')
    remaining, selected = list(range(len(boxes))), []
    while remaining:
        best = max(remaining, key=lambda i: (scores[i], -i))
        if scores[best] <= min_score:
            break
        remaining.remove(best)
        selected.append((best, scores[best]))
        for i in remaining:
            if classes[i] != classes[best]:
                continue
            overlap = iou(boxes[best], boxes[i])
            if method == 'gaussian':
                scores[i] *= math.exp(-(overlap*overlap)/sigma)
            elif overlap >= threshold:
                scores[i] *= 1-overlap
    return selected


if __name__ == '__main__':
    boxes = [(0,0,2,2), (.1,0,2.1,2), (4,0,6,2)]
    scores = [.9,.85,.8]
    print('hard:', hard_nms(boxes,scores))
    for method in ['linear','gaussian']:
        print(method+':', [(i,round(s,6)) for i,s in soft_nms(boxes,scores,method=method)])
    crowd = [(1,0,3,2), (0,0,2,2), (2,0,4,2)]
    selected = hard_nms(crowd,[.9,.8,.8],.3)
    print('greedy counterexample:',selected,'weight',sum([.9,.8,.8][i] for i in selected))
