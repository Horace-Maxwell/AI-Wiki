"""Original teaching detector/evaluator; continuous xyxy, one category, no ignored GT."""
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


def components(image, threshold=0.5, min_area=1):
    """Four-neighbor bright components; score is mean brightness, not probability."""
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError('threshold must be in [0,1]')
    if type(min_area) is not int or min_area < 1:
        raise ValueError('min_area must be a positive integer')
    height = len(image)
    width = len(image[0]) if height else 0
    if any(len(row) != width for row in image):
        raise ValueError('image must be rectangular')
    if any(not math.isfinite(v) or not 0 <= v <= 1 for row in image for v in row):
        raise ValueError('pixels must be finite values in [0,1]')
    seen, detections = set(), []
    for y in range(height):
        for x in range(width):
            if image[y][x] <= threshold or (y, x) in seen:
                continue
            stack, pixels = [(y, x)], []
            seen.add((y, x))
            while stack:
                py, px = stack.pop()
                pixels.append((py, px))
                for ny, nx in ((py-1, px), (py+1, px), (py, px-1), (py, px+1)):
                    if (0 <= ny < height and 0 <= nx < width and
                            image[ny][nx] > threshold and (ny, nx) not in seen):
                        seen.add((ny, nx))
                        stack.append((ny, nx))
            if len(pixels) >= min_area:
                ys, xs = zip(*pixels)
                bounds = (min(xs), min(ys), max(xs)+1, max(ys)+1)
                score = math.fsum(image[py][px] for py, px in pixels) / len(pixels)
                detections.append((bounds, score))
    return detections


def ap_from_flags(flags, positives, samples=None):
    """Flags are TP/FP in descending score order. Return None if no positive GT."""
    flags = list(flags)
    if type(positives) is not int or positives < 0:
        raise ValueError('positives must be a nonnegative integer')
    if any(type(f) is not int or f not in (0, 1) for f in flags) or sum(flags) > positives:
        raise ValueError('invalid TP flags')
    if samples is not None and (type(samples) is not int or samples < 2):
        raise ValueError('samples must be at least two, or None')
    if positives == 0:
        return None
    tp, recalls, precision = 0, [], []
    for rank, flag in enumerate(flags, 1):
        tp += flag
        recalls.append(tp / positives)
        precision.append(tp / rank)
    envelope = precision[:]
    for k in range(len(envelope)-2, -1, -1):
        envelope[k] = max(envelope[k], envelope[k+1])
    if samples is not None:
        return math.fsum(max((p for r, p in zip(recalls, envelope)
                             if r >= j/(samples-1)), default=0.0)
                         for j in range(samples)) / samples
    previous, areas = 0.0, []
    for recall, p in zip(recalls, envelope):
        areas.append((recall-previous)*p)
        previous = recall
    return math.fsum(areas)


def evaluate(truth, predictions, threshold=0.5):
    """Single class across images. Best GT first; duplicates never get reassigned."""
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError('IoU threshold must be in [0,1]')
    truth = {image: [box(b) for b in boxes] for image, boxes in truth.items()}
    validated = []
    for index, (image, bounds, score) in enumerate(predictions):
        if not math.isfinite(score):
            raise ValueError('scores must be finite')
        validated.append((index, image, box(bounds), score))
    used, flags = set(), []
    for _, image, bounds, _ in sorted(validated, key=lambda p: (-p[3], p[0])):
        overlaps = [iou(bounds, gt) for gt in truth.get(image, [])]
        best = max(range(len(overlaps)), key=overlaps.__getitem__) if overlaps else None
        match = (image, best)
        hit = best is not None and overlaps[best] > threshold and match not in used
        flags.append(int(hit))
        if hit:
            used.add(match)
    positives = sum(map(len, truth.values()))
    return {'flags': flags, 'AP': ap_from_flags(flags, positives)}


if __name__ == '__main__':
    image = [[0.0]*12 for _ in range(8)]
    for y in range(1, 3):
        for x in range(1, 3):
            image[y][x] = 0.9
    for y in range(4, 6):
        for x in range(8, 10):
            image[y][x] = 0.7
    found = components(image)
    # Labels come from the scene design, independently of the detector output.
    truth = {'demo': [(1, 1, 3, 3), (8, 4, 10, 6)]}
    predictions = [('demo', b, s) for b, s in found]
    predictions.append(('demo', (1, 1, 3, 3), 0.8))
    result = evaluate(truth, predictions)
    print('boxes:', [b for b, _ in found])
    print('TP flags:', result['flags'])
    print('all-point AP:', round(result['AP'], 6))
    print('11-point AP:', round(ap_from_flags(result['flags'], 2, 11), 6))
    print('101-point AP:', round(ap_from_flags(result['flags'], 2, 101), 6))
