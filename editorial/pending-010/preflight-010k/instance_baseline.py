"""Original threshold/component baseline and one-image, one-class mask AP.

Ordinary, nonignored instances only. No crowd/area filters, multiple-image
aggregation or full COCO evaluator. AP uses 101-point interpolated precision
at one specified IoU threshold. Binary mask stacks can preserve overlap.
"""
import json
from collections import deque
import numpy as np


def binary(value, dimensions):
    a = np.asarray(value)
    if a.ndim != dimensions or min(a.shape[-2:]) < 1 or a.dtype.kind not in 'buif' or not np.isin(a, [0, 1]).all():
        raise ValueError('binary arrays with nonempty height and width required')
    return a.astype(bool)


def components(mask, connectivity=4):
    mask = binary(mask, 2)
    if connectivity not in (4, 8):
        raise ValueError('connectivity must be 4 or 8')
    directions = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                  if (dy or dx) and (connectivity == 8 or abs(dy)+abs(dx) == 1)]
    labels = np.zeros(mask.shape, int)
    height, width = mask.shape
    label = 0
    for y, x in np.argwhere(mask):
        if labels[y, x]:
            continue
        label += 1
        labels[y, x] = label
        queue = deque([(y, x)])
        while queue:
            yy, xx = queue.popleft()
            for dy, dx in directions:
                ny, nx = yy+dy, xx+dx
                if 0 <= ny < height and 0 <= nx < width and mask[ny, nx] and not labels[ny, nx]:
                    labels[ny, nx] = label
                    queue.append((ny, nx))
    return labels


def baseline(image, threshold=.5, connectivity=4):
    image = np.asarray(image, float)
    if image.ndim != 2 or min(image.shape) < 1 or not np.isfinite(image).all() or not np.isfinite(threshold):
        raise ValueError('finite nonempty grayscale image and threshold required')
    labels = components(image >= threshold, connectivity)
    masks = np.array([labels == i for i in range(1, int(labels.max())+1)], bool).reshape(-1, *image.shape)
    # Region mean intensity ranks this toy baseline; it is not a calibrated
    # probability that the region is a correctly separated object.
    scores = np.array([image[mask].mean() for mask in masks])
    return masks, scores, labels


def mask_iou(predicted, truth):
    p, g = binary(predicted, 3), binary(truth, 3)
    if p.shape[1:] != g.shape[1:]:
        raise ValueError('matching image dimensions required')
    result = np.zeros((len(p), len(g)))
    for i, pm in enumerate(p):
        for j, gm in enumerate(g):
            union = np.count_nonzero(pm | gm)
            result[i, j] = np.count_nonzero(pm & gm)/union if union else 0.
    return result


def category_array(labels, count):
    a = np.asarray(labels)
    if a.shape != (count,) or a.dtype.kind not in 'iu' or np.any(a < 0):
        raise ValueError('nonnegative integer categories of the correct length required')
    return a


def evaluate(truth, truth_classes, predicted, predicted_classes, scores,
             category=1, threshold=.5, max_detections=100):
    g, p = binary(truth, 3), binary(predicted, 3)
    gc, pc = category_array(truth_classes, len(g)), category_array(predicted_classes, len(p))
    scores = np.asarray(scores, float)
    if g.shape[1:] != p.shape[1:] or scores.shape != (len(p),) or not np.isfinite(scores).all():
        raise ValueError('same image size and finite score per prediction required')
    if np.any(g.sum(axis=(1, 2)) == 0):
        raise ValueError('ground-truth instance masks must be nonempty')
    if type(category) is not int or category < 0 or not np.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError('nonnegative category and IoU threshold in (0,1] required')
    if type(max_detections) is not int or max_detections < 1:
        raise ValueError('positive integer detection limit required')
    gt = np.flatnonzero(gc == category)
    dt = np.flatnonzero(pc == category)
    dt = dt[np.argsort(-scores[dt], kind='stable')[:max_detections]]
    overlaps = mask_iou(p[dt], g[gt])
    used = np.zeros(len(gt), bool)
    matches = np.full(len(dt), -1, int)
    for i in range(len(dt)):
        best, chosen = threshold, -1
        for j in range(len(gt)):
            if not used[j] and overlaps[i, j] >= best:
                best, chosen = overlaps[i, j], j
        if chosen >= 0:
            used[chosen] = True
            matches[i] = int(gt[chosen])
    tp = np.cumsum(matches >= 0)
    precision = tp/np.arange(1, len(dt)+1)
    # No applicable GT: AP is undefined, not a perfect score or a zero.
    recall = tp/len(gt) if len(gt) else np.full(len(dt), np.nan)
    ap = None
    if len(gt):
        envelope = np.maximum.accumulate(precision[::-1])[::-1]
        positions = np.searchsorted(recall, np.linspace(0, 1, 101), side='left')
        samples = np.zeros(101)
        valid = positions < len(dt)
        samples[valid] = envelope[positions[valid]]
        ap = float(samples.mean())
    return {'ap101': ap, 'detectionIndices': dt.tolist(), 'matchedTruthIndices': matches.tolist(),
            'truePositive': (matches >= 0).tolist(), 'precision': precision.tolist(),
            'recall': recall.tolist() if len(gt) else None, 'groundTruthCount': len(gt)}


def demo():
    truth = np.zeros((2, 10, 12), bool)
    truth[0, 2:6, 2:5] = True
    truth[1, 2:6, 6:9] = True
    image = np.where(truth.any(axis=0), .9, .1)
    separate, scores, _ = baseline(image)
    first = evaluate(truth, [1, 1], separate, np.ones(len(separate), int), scores)
    image[3, 5] = .9  # One extra foreground pixel joins the two objects.
    merged, scores, _ = baseline(image)
    second = evaluate(truth, [1, 1], merged, np.ones(len(merged), int), scores)
    semantic = np.count_nonzero(truth.any(axis=0) & merged.any(axis=0))/np.count_nonzero(truth.any(axis=0) | merged.any(axis=0))
    assert first['ap101'] == 1 and second['ap101'] == 0
    return {'separatePredictions': len(separate), 'separateAP50_101': first['ap101'],
            'bridgedPredictions': len(merged), 'bridgedAP50_101': second['ap101'],
            'bridgedForegroundIoU': float(semantic), 'bridgedPairwiseIoU': mask_iou(merged, truth).tolist(),
            'scope': 'single image/category/IoU threshold; ordinary instances; not COCO AP'}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
