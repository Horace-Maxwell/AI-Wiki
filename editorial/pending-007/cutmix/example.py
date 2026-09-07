import numpy as np


def cutmix(a, b, qa, qb, box):
    a, b, qa, qb = [np.asarray(v, dtype=float) for v in (a, b, qa, qb)]
    if a.ndim != 3 or b.shape != a.shape or not all(1 <= d <= 16 for d in a.shape) or qa.ndim != 1 or qb.shape != qa.shape or not 2 <= qa.size <= 8:
        raise ValueError('Use matching small HWC images and target vectors.')
    if not all(np.isfinite(v).all() for v in (a, b, qa, qb)) or any(np.any(q < 0) or not np.isclose(q.sum(), 1) for q in (qa, qb)):
        raise ValueError('Use finite images and probability targets.')
    if len(box) != 4 or any(type(v) is not int or abs(v) > 64 for v in box):
        raise ValueError('Box coordinates must be four bounded integers.')
    x1, y1, x2, y2 = box
    if x2 < x1 or y2 < y1:
        raise ValueError('Use ordered half-open box coordinates.')
    h, w, _ = a.shape
    x1, x2 = np.clip([x1, x2], 0, w)
    y1, y2 = np.clip([y1, y2], 0, h)
    area = int((x2 - x1) * (y2 - y1))
    lam = 1 - area / (h * w)
    out = a.copy()
    out[y1:y2, x1:x2, :] = b[y1:y2, x1:x2, :]
    return out, lam * qa + (1 - lam) * qb, lam, (int(x1), int(y1), int(x2), int(y2))


def cross_entropy(logits, q):
    z = np.asarray(logits, dtype=float)
    shifted = z - z.max()
    logp = shifted - np.log(np.exp(shifted).sum())
    return float(-np.asarray(q) @ logp)


if __name__ == '__main__':
    a, b = np.ones((4, 4, 1)), np.zeros((4, 4, 1))
    out, q, lam, clipped = cutmix(a, b, [1, 0], [0, 1], (-1, -1, 2, 2))
    print('clipped box', clipped, 'actual source weight', lam, 'target', q.tolist())
    print('mixed pixels', out[:, :, 0].tolist())
    nominal = 1 - 9 / 16
    print('unclipped-area weight', nominal)
    print('correct / wrong target loss', round(cross_entropy([2, -1], q), 9),
          round(cross_entropy([2, -1], [nominal, 1 - nominal]), 9))
    same, same_q, _, _ = cutmix(a, a, [1, 0], [0, 1], (-1, -1, 2, 2))
    print('same-image changed pixels', int(np.count_nonzero(same != a)), 'policy target', same_q.tolist())
