"""Original pose teaching operators: heatmaps, gradients, PAFs and metrics.

Single-person heatmap CNN plus separate oracle-field association fixtures.
Not HRNet/OpenPose training, a COCO evaluator, or a learned 3D lifting model.
"""
import json
from functools import lru_cache
import numpy as np


def finite(value, rank):
    x = np.asarray(value, float)
    if x.ndim != rank or not np.isfinite(x).all():
        raise ValueError('finite array of the specified rank required')
    return x


def size2(shape):
    if len(shape) != 2 or any(type(n) is not int or n < 1 for n in shape):
        raise ValueError('positive integer height and width required')
    return tuple(shape)


def visibility(value, count):
    v = np.asarray(value)
    if v.shape != (count,) or v.dtype.kind not in 'iu' or not np.isin(v, [0, 1, 2]).all():
        raise ValueError('one integer visibility flag 0,1,2 per joint required')
    return v > 0


def gaussian_targets(points, flags, shape, sigma=1.):
    """Continuous centers, untruncated Gaussian values; not rounded MSRA targets."""
    points = finite(points, 2)
    if points.shape[1] != 2 or len(points) == 0 or not np.isfinite(sigma) or sigma <= 0:
        raise ValueError('nonempty XY points and positive sigma required')
    h, w = size2(shape)
    valid = visibility(flags, len(points))
    yy, xx = np.indices((h, w))
    target = np.exp(-((xx[None]-points[:, 0, None, None])**2
                     +(yy[None]-points[:, 1, None, None])**2)/(2*sigma*sigma))
    target[~valid] = 0
    return target, valid


def heatmap_loss(predicted, target, flags):
    p, y = finite(predicted, 3), finite(target, 3)
    if p.shape != y.shape or min(p.shape) < 1:
        raise ValueError('matching nonempty K,H,W maps required')
    valid = visibility(flags, len(p))
    difference = (p-y)*valid[:, None, None]
    divisor = int(valid.sum())*p.shape[1]*p.shape[2]
    if divisor == 0:
        return 0., np.zeros_like(p)
    return float(np.sum(difference**2)/divisor), 2*difference/divisor


def argmax_xy(heatmaps):
    """Raw row-major argmax; no confidence gate or quarter-pixel refinement."""
    h = finite(heatmaps, 3)
    if min(h.shape) < 1:
        raise ValueError('nonempty K,H,W heatmaps required')
    flat = h.reshape(len(h), -1)
    index = flat.argmax(axis=1)
    return np.stack([index % h.shape[2], index//h.shape[2]], axis=-1), flat.max(axis=1)


def integral_xy(logits, temperature=1.):
    z = finite(logits, 3)
    if min(z.shape) < 1 or not np.isfinite(temperature) or temperature <= 0:
        raise ValueError('nonempty logits and positive temperature required')
    scaled = z/temperature
    scaled -= scaled.max(axis=(1, 2), keepdims=True)
    probability = np.exp(scaled)
    probability /= probability.sum(axis=(1, 2), keepdims=True)
    y, x = np.indices(z.shape[1:])
    xy = np.stack([(probability*x).sum(axis=(1, 2)), (probability*y).sum(axis=(1, 2))], axis=-1)
    return xy, probability


def integral_backward(gradient, probability, temperature=1.):
    p, g = finite(probability, 3), finite(gradient, 2)
    if min(p.shape) < 1 or g.shape != (len(p), 2) or np.any(p < 0) or not np.allclose(p.sum(axis=(1, 2)), 1):
        raise ValueError('normalized probabilities and K,2 coordinate gradients required')
    if not np.isfinite(temperature) or temperature <= 0:
        raise ValueError('positive temperature required')
    y, x = np.indices(p.shape[1:])
    mean_x = (p*x).sum(axis=(1, 2))
    mean_y = (p*y).sum(axis=(1, 2))
    return p*(g[:, 0, None, None]*(x-mean_x[:, None, None])
              +g[:, 1, None, None]*(y-mean_y[:, None, None]))/temperature


def affine_points(points, matrix):
    p, a = finite(points, 2), finite(matrix, 2)
    if p.shape[1] != 2 or a.shape != (2, 3):
        raise ValueError('XY points and a2x3 affine transform required')
    return np.c_[p, np.ones(len(p))] @ a.T


def flip_pose(points, width, permutation):
    p = finite(points, 2)
    order = np.asarray(permutation)
    if p.shape[1] != 2 or type(width) is not int or width < 1 or order.shape != (len(p),) or order.dtype.kind not in 'iu' or sorted(order.tolist()) != list(range(len(p))):
        raise ValueError('XY points, positive width and full joint permutation required')
    p = p.copy()
    p[:, 0] = width-1-p[:, 0]
    return p[order]


def paf_target(starts, ends, shape, radius=.75):
    a, b = finite(starts, 2), finite(ends, 2)
    if a.shape != b.shape or a.shape[1] != 2 or not np.isfinite(radius) or radius <= 0:
        raise ValueError('matching limb endpoint arrays and positive strip radius required')
    h, w = size2(shape)
    field, count = np.zeros((h, w, 2)), np.zeros((h, w))
    yy, xx = np.indices((h, w))
    for start, end in zip(a, b):
        length = np.linalg.norm(end-start)
        if length == 0:
            raise ValueError('zero-length limbs have no direction')
        unit = (end-start)/length
        dx, dy = xx-start[0], yy-start[1]
        along = dx*unit[0]+dy*unit[1]
        across = np.abs(-dx*unit[1]+dy*unit[0])
        inside = (along >= 0) & (along <= length) & (across <= radius)
        field[inside] += unit
        count[inside] += 1
    return field/np.maximum(count, 1)[..., None]


def paf_score(field, start, end, samples=32):
    f, a, b = finite(field, 3), finite(start, 1), finite(end, 1)
    if min(f.shape) < 1 or f.shape[2] != 2 or a.shape != (2,) or b.shape != (2,) or type(samples) is not int or samples < 1:
        raise ValueError('HxWx2 field, endpoints and positive sample count required')
    h, w = f.shape[:2]
    for point in [a, b]:
        if np.any(point < 0) or point[0] > w-1 or point[1] > h-1:
            raise ValueError('endpoints must be inside the pixel-center grid')
    length = np.linalg.norm(b-a)
    if length == 0:
        raise ValueError('zero-length candidate')
    direction = (b-a)/length
    score = 0.
    for t in (np.arange(samples)+.5)/samples:
        x, y = a+t*(b-a)
        x0, y0 = int(x), int(y)
        x1, y1 = min(x0+1, w-1), min(y0+1, h-1)
        dx, dy = x-x0, y-y0
        value = ((1-dy)*((1-dx)*f[y0, x0]+dx*f[y0, x1])
                 +dy*((1-dx)*f[y1, x0]+dx*f[y1, x1]))
        score += value @ direction/samples
    return float(score)


def best_pairs(scores, threshold=0.):
    """Exact tiny maximum-weight partial matching via subset DP, not Hungarian.

    At most12 columns. Unmatched rows are allowed; only scores above threshold
    are eligible. Equal total scores retain the earlier decision (skip first).
    """
    scores = finite(scores, 2)
    n, cols = scores.shape
    if cols > 12 or n > 50 or not np.isfinite(threshold):
        raise ValueError('tiny finite problem required: at most50 rows/12 columns')
    @lru_cache(None)
    def solve(row, used):
        if row == n:
            return 0., ()
        best, pairs = solve(row+1, used)
        for col in range(cols):
            if not used & (1 << col) and scores[row, col] > threshold:
                rest, tail = solve(row+1, used | (1 << col))
                candidate = scores[row, col]+rest
                if candidate > best:
                    best, pairs = float(candidate), ((row, col),)+tail
        return best, pairs
    return solve(0, 0)


def oks(predicted, truth, flags, area, sigmas):
    """One annotated person. sigmas are COCO-style sigma, with kappa=2*sigma.

    Not the full evaluator: all-unlabeled GT returnsNone instead of running the
    expanded-bbox ignore matching branch. Object area is supplied, not inferred.
    """
    p, g = finite(predicted, 2), finite(truth, 2)
    sigma = finite(sigmas, 1)
    if p.shape != g.shape or p.shape[1] != 2 or sigma.shape != (len(p),) or np.any(sigma <= 0) or not np.isfinite(area) or area <= 0:
        raise ValueError('matching XY poses, positive area and one positive sigma per joint required')
    valid = visibility(flags, len(p))
    if not valid.any():
        return None
    error2 = ((p-g)**2).sum(axis=1)
    return float(np.exp(-error2[valid]/(2*area*(2*sigma[valid])**2)).mean())


def project(points, focal=(100., 100.), center=(0., 0.)):
    p = finite(points, 2)
    f, c = finite(focal, 1), finite(center, 1)
    if p.shape[1] != 3 or np.any(p[:, 2] <= 0) or f.shape != (2,) or c.shape != (2,) or np.any(f <= 0):
        raise ValueError('XYZ points in front of camera, positive focal lengths and XY center required')
    return p[:, :2]/p[:, 2, None]*f+c


def mpjpe(predicted, truth, flags, root=None):
    p, g = finite(predicted, 2), finite(truth, 2)
    if p.shape != g.shape or p.shape[1] != 3:
        raise ValueError('matching K,3 joint coordinates in one common unit required')
    valid = visibility(flags, len(p))
    if not valid.any():
        return None
    if root is not None:
        if type(root) is not int or not 0 <= root < len(p) or not valid[root]:
            raise ValueError('a labeled root joint index required')
        p, g = p-p[root], g-g[root]
    return float(np.linalg.norm(p[valid]-g[valid], axis=1).mean())


def conv(x, kernel, bias):
    h, w = x.shape[:2]
    k = kernel.shape[0]
    pad = k//2
    xp = np.pad(x, ((pad, pad), (pad, pad), (0, 0)))
    out = np.broadcast_to(bias, (h, w, len(bias))).copy()
    for y in range(k):
        for z in range(k):
            out += xp[y:y+h, z:z+w] @ kernel[y, z]
    return out


def conv_backward(x, kernel, gradient):
    h, w = x.shape[:2]
    k, pad = kernel.shape[0], kernel.shape[0]//2
    xp = np.pad(x, ((pad, pad), (pad, pad), (0, 0)))
    dxp, dk = np.zeros_like(xp), np.zeros_like(kernel)
    for y in range(k):
        for z in range(k):
            dk[y, z] = np.einsum('hwc,hwf->cf', xp[y:y+h, z:z+w], gradient)
            dxp[y:y+h, z:z+w] += gradient @ kernel[y, z].T
    return dxp[pad:pad+h, pad:pad+w], [dk, gradient.sum(axis=(0, 1))]


def parameters(seed=4):
    rng = np.random.default_rng(seed)
    return [rng.normal(0, .15, (3, 3, 3, 4)), np.full(4, .1),
            rng.normal(0, .15, (1, 1, 4, 3)), np.zeros(3)]


def forward(image, p):
    x = finite(image, 3)
    if min(x.shape) < 1 or x.shape[2] != 3:
        raise ValueError('nonempty H,W,3 input required')
    z = conv(x, p[0], p[1])
    a = np.maximum(z, 0)
    out = conv(a, p[2], p[3]).transpose(2, 0, 1)
    return out, (x, z, a)


def backward(p, cache, gradient):
    x, z, a = cache
    grad = finite(gradient, 3)
    if grad.shape != (3, *x.shape[:2]):
        raise ValueError('3,H,W heatmap gradient required')
    da, head = conv_backward(a, p[2], grad.transpose(1, 2, 0))
    dx, body = conv_backward(x, p[0], da*(z > 0))
    return body+head, dx


def demo():
    shape = (16, 16)
    joints = np.array([[4.25, 4.75], [10.5, 6.25], [7.5, 12.]])
    flags = np.array([2, 1, 2])
    target, _ = gaussian_targets(joints, flags, shape, sigma=1.)
    y, x = np.indices(shape)
    gray = (target*np.array([.8, .5, 1.])[:, None, None]).sum(axis=0)
    image = np.stack([gray, x/15, y/15], axis=-1)
    p = parameters()
    initial, cache = forward(image, p)
    before, grad = heatmap_loss(initial, target, flags)
    dp, dx = backward(p, cache, grad)
    for parameter, derivative in zip(p, dp):
        parameter -= .1*derivative
    after = heatmap_loss(forward(image, p)[0], target, flags)[0]
    assert after < before
    peaks, _ = argmax_xy(target)
    bimodal = np.full((1, 5, 7), -1000.)
    bimodal[0, 2, [1, 5]] = 0
    mean, _ = integral_xy(bimodal)
    start = np.array([[2., 2.], [2., 6.]])
    end = np.array([[8., 6.], [8., 2.]])
    field = paf_target(start, end, (9, 11))
    scores = np.array([[paf_score(field, a, b) for b in end] for a in start])
    total, pairs = best_pairs(scores)
    xyz = np.array([[1., 2., 10.], [2., 3., 12.], [-1., 1., 8.]])
    assert np.allclose(project(xyz), project(2*xyz))
    return {'parameters': sum(a.size for a in p), 'lossBefore': before, 'lossAfterOneStep': after,
            'inputGradientNorm': float(np.linalg.norm(dx)), 'targetArgmaxXY': peaks.tolist(),
            'targetCoordinateError': np.linalg.norm(peaks-joints, axis=1).tolist(),
            'twoPeakExpectationXY': mean.tolist(), 'pafScores': scores.tolist(),
            'pafPairs': [list(pair) for pair in pairs], 'pafTotal': total,
            'onePersonOKS': oks(joints+2, joints, flags, area=100., sigmas=np.full(3, .1)),
            'sameProjectionDifferent3D': True,
            'scope': 'synthetic three-joint CNN step, separate oracle PAF and geometry fixtures; not a pose benchmark'}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
