"""Original NumPy mask branch; supplied features/positive boxes, not a detector.

HWC features; XYXY boxes in image coordinates. ROIAlign uses average sampling,
the v0.17 native CPU interpolation boundary profile and fixed box coordinates.
The four-convolution mask head, transpose convolution and selected-class BCE
have full parameter/feature gradients. No RPN, box head, FPN or COCO evaluation.
"""
import json
import numpy as np


def positive_int(value):
    if type(value) is not int or value < 1:
        raise ValueError('positive integer required')
    return value


def hwc(value):
    x = np.asarray(value, float)
    if x.ndim != 3 or min(x.shape) < 1 or not np.isfinite(x).all():
        raise ValueError('finite nonempty HWC feature map required')
    return x


def interpolation(h, w, y, x):
    """Native-source boundary profile; coordinates are pixel-center indices."""
    if y < -1 or y > h or x < -1 or x > w:
        return ()
    y, x = np.clip(y, 0, h - 1), np.clip(x, 0, w - 1)
    lo_y, lo_x = int(y), int(x)
    hi_y, hi_x = min(lo_y + 1, h - 1), min(lo_x + 1, w - 1)
    dy, dx = y - lo_y, x - lo_x
    return ((lo_y, lo_x, (1-dy)*(1-dx)), (lo_y, hi_x, (1-dy)*dx),
            (hi_y, lo_x, dy*(1-dx)), (hi_y, hi_x, dy*dx))


def roi_align(feature, boxes, size=(3, 3), samples=2, aligned=False, scale=1.):
    x = hwc(feature)
    boxes = np.asarray(boxes, float)
    if boxes.ndim != 2 or boxes.shape[1] != 4 or not np.isfinite(boxes).all():
        raise ValueError('finite N by 4 XYXY boxes required, including shape (0,4)')
    if np.any(boxes[:, 2:] <= boxes[:, :2]):
        raise ValueError('strictly positive box width and height required')
    if len(size) != 2:
        raise ValueError('two output dimensions required')
    oh, ow = [positive_int(n) for n in size]
    if type(samples) is not int or samples == 0 or samples < -1:
        raise ValueError('samples must be -1 (adaptive) or a positive integer')
    if type(aligned) is not bool or not np.isfinite(scale) or scale <= 0:
        raise ValueError('boolean aligned and positive finite scale required')
    result = np.zeros((len(boxes), oh, ow, x.shape[2]))
    cache = []
    for n, box in enumerate(boxes):
        x0, y0, x1, y1 = box*scale - (.5 if aligned else 0.)
        width, height = x1-x0, y1-y0
        if not aligned:
            width, height = max(width, 1.), max(height, 1.)
        ny = samples if samples > 0 else int(np.ceil(height/oh))
        nx = samples if samples > 0 else int(np.ceil(width/ow))
        for row in range(oh):
            for col in range(ow):
                for iy in range(ny):
                    for ix in range(nx):
                        sy = y0+(row+(iy+.5)/ny)*height/oh
                        sx = x0+(col+(ix+.5)/nx)*width/ow
                        for yy, xx, weight in interpolation(*x.shape[:2], sy, sx):
                            weight /= ny*nx
                            if weight:
                                result[n, row, col] += weight*x[yy, xx]
                                cache.append((n, row, col, yy, xx, weight))
    return result, (x.shape, result.shape, cache)


def roi_backward(gradient, cache):
    shape, output_shape, entries = cache
    g = np.asarray(gradient, float)
    if g.shape != output_shape or not np.isfinite(g).all():
        raise ValueError('finite ROI output gradient of the original shape required')
    dx = np.zeros(shape)
    for n, row, col, yy, xx, weight in entries:
        dx[yy, xx] += weight*g[n, row, col]
    return dx


def conv_same(x, kernel, bias):
    # Internal model operator: square odd kernels, stride one, zero padding.
    k = kernel.shape[0]
    pad = k//2
    xp = np.pad(x, ((pad, pad), (pad, pad), (0, 0)))
    h, w = x.shape[:2]
    out = np.broadcast_to(bias, (h, w, len(bias))).copy()
    for y in range(k):
        for z in range(k):
            out += xp[y:y+h, z:z+w] @ kernel[y, z]
    return out


def conv_backward(x, kernel, gradient):
    k = kernel.shape[0]
    pad = k//2
    xp = np.pad(x, ((pad, pad), (pad, pad), (0, 0)))
    dxp = np.zeros_like(xp)
    dk = np.zeros_like(kernel)
    h, w = x.shape[:2]
    for y in range(k):
        for z in range(k):
            dk[y, z] = np.einsum('hwc,hwf->cf', xp[y:y+h, z:z+w], gradient)
            dxp[y:y+h, z:z+w] += gradient @ kernel[y, z].T
    return dxp[pad:pad+h, pad:pad+w], (dk, gradient.sum(axis=(0, 1)))


def upconv(x, kernel, bias):
    h, w = x.shape[:2]
    out = np.broadcast_to(bias, (2*h, 2*w, len(bias))).copy()
    for y in range(2):
        for z in range(2):
            out[y::2, z::2] += x @ kernel[y, z]
    return out


def up_backward(x, kernel, gradient):
    dx, dk = np.zeros_like(x), np.zeros_like(kernel)
    for y in range(2):
        for z in range(2):
            part = gradient[y::2, z::2]
            dx += part @ kernel[y, z].T
            dk[y, z] = np.einsum('hwc,hwf->cf', x, part)
    return dx, (dk, gradient.sum(axis=(0, 1)))


def parameters(channels=2, hidden=2, classes=2, seed=7):
    for n in (channels, hidden, classes):
        positive_int(n)
    rng = np.random.default_rng(seed)
    def layer(k, a, b):
        return [rng.normal(0, np.sqrt(2/(k*k*a)), (k, k, a, b)), np.zeros(b)]
    return {'conv': [layer(3, channels if i == 0 else hidden, hidden) for i in range(4)],
            'up': layer(2, hidden, hidden), 'head': layer(1, hidden, classes)}


def arrays(tree, prefix=''):
    if isinstance(tree, np.ndarray):
        return {prefix: tree}
    result = {}
    for key, value in (tree.items() if isinstance(tree, dict) else enumerate(tree)):
        result.update(arrays(value, prefix+'/'+str(key)))
    return result


def mask_forward(features, boxes, p, size=(3, 3), samples=2, aligned=False, scale=1.):
    rois, rc = roi_align(features, boxes, size, samples, aligned, scale)
    classes = len(p['head'][1])
    logits = np.empty((len(rois), 2*size[0], 2*size[1], classes))
    caches = []
    for i, x in enumerate(rois):
        cc = []
        for kernel, bias in p['conv']:
            z = conv_same(x, kernel, bias)
            cc.append((x, z))
            x = np.maximum(z, 0)
        up_input = x
        up_z = upconv(x, *p['up'])
        head_input = np.maximum(up_z, 0)
        logits[i] = conv_same(head_input, *p['head'])
        caches.append((cc, up_input, up_z, head_input))
    return logits, (rc, caches)


def mask_backward(p, cache, gradient):
    rc, caches = cache
    g = np.asarray(gradient, float)
    shape = rc[1]
    if g.shape != (shape[0], 2*shape[1], 2*shape[2], len(p['head'][1])) or not np.isfinite(g).all():
        raise ValueError('finite mask logit gradient of the original shape required')
    grads = {key: np.zeros_like(value) for key, value in arrays(p).items()}
    dr = np.zeros(shape)
    for i, (cc, up_input, up_z, head_input) in enumerate(caches):
        dx, head = conv_backward(head_input, p['head'][0], g[i])
        dx, ug = up_backward(up_input, p['up'][0], dx*(up_z > 0))
        cg = [None]*len(p['conv'])
        for j in reversed(range(len(p['conv']))):
            x, z = cc[j]
            dx, cg[j] = conv_backward(x, p['conv'][j][0], dx*(z > 0))
        dr[i] = dx
        for key, value in arrays({'conv': cg, 'up': ug, 'head': head}).items():
            grads[key] += value
    return grads, roi_backward(dr, rc)


def selected_bce(logits, targets, labels):
    z, y, labels = np.asarray(logits, float), np.asarray(targets, float), np.asarray(labels)
    if z.ndim != 4 or min(z.shape[1:]) < 1 or not np.isfinite(z).all():
        raise ValueError('finite N,H,W,K logits required')
    if y.shape != z.shape[:3] or not np.isfinite(y).all() or np.any((y < 0) | (y > 1)):
        raise ValueError('finite N,H,W targets in [0,1] required')
    if labels.shape != (len(z),) or labels.dtype.kind not in 'iu' or np.any(labels < 0) or np.any(labels >= z.shape[3]):
        raise ValueError('one valid integer foreground channel per positive ROI required')
    dz = np.zeros_like(z)
    if len(z) == 0:
        return 0., dz
    selected = np.stack([z[i, :, :, int(k)] for i, k in enumerate(labels)])
    loss = np.mean(np.maximum(selected, 0)-selected*y+np.log1p(np.exp(-np.abs(selected))))
    # Stable sigmoid without evaluating an overflowing unused np.where branch.
    prob = np.exp(-np.logaddexp(0., -selected))
    ds = (prob-y)/y.size
    for i, k in enumerate(labels):
        dz[i, :, :, int(k)] = ds[i]
    return float(loss), dz


def project_targets(masks, boxes, matched, size=(6, 6)):
    """Soft targets: one matched binary image mask per supplied positive ROI.

    This local profile uses legacy ROIAlign, scale 1, adaptive sampling, without
    thresholding the projected targets. It does not assign boxes to objects.
    """
    masks, matched, boxes = np.asarray(masks), np.asarray(matched), np.asarray(boxes, float)
    if masks.ndim != 3 or min(masks.shape[1:]) < 1 or not np.isin(masks, [0, 1]).all():
        raise ValueError('binary G,H,W masks required')
    if boxes.ndim != 2 or boxes.shape[1] != 4:
        raise ValueError('N,4 boxes required')
    if matched.shape != (len(boxes),) or matched.dtype.kind not in 'iu' or np.any(matched < 0) or np.any(matched >= len(masks)):
        raise ValueError('valid matched ground-truth index for every ROI required')
    oh, ow = [positive_int(n) for n in size]
    out = np.empty((len(boxes), oh, ow))
    for i, j in enumerate(matched):
        out[i] = roi_align(masks[int(j), :, :, None], boxes[i:i+1], size, samples=-1)[0][0, :, :, 0]
    return out


def demo(seed=0):
    yy, xx = np.indices((12, 12))
    features = np.stack([xx/11., yy/11.], axis=-1)
    boxes = np.array([[1.2, 1.1, 8.2, 8.1], [4.4, 3.2, 10.4, 9.2]])
    masks = np.zeros((2, 12, 12), np.uint8)
    masks[0, 2:7, 2:6] = 1
    masks[1, 4:9, 6:10] = 1
    target = project_targets(masks, boxes, np.array([0, 1]))
    labels = np.array([0, 1])  # Local foreground-only channels, not COCO category IDs.
    p = parameters(seed=seed)
    logits, cache = mask_forward(features, boxes, p)
    before, dz = selected_bce(logits, target, labels)
    grads, df = mask_backward(p, cache, dz)
    for key, value in arrays(p).items():
        value -= .05*grads[key]
    after = selected_bce(mask_forward(features, boxes, p)[0], target, labels)[0]
    assert after < before
    return {'seed': seed, 'featureShape': list(features.shape), 'positiveBoxes': len(boxes),
            'roiShape': [2, 3, 3, 2], 'logitShape': list(logits.shape),
            'parameters': sum(v.size for v in arrays(p).values()),
            'lossBefore': before, 'lossAfterOneStep': after,
            'featureGradientNorm': float(np.linalg.norm(df)),
            'nonzeroParameterGradientArrays': sum(bool(np.any(g)) for g in grads.values()),
            'fractionalTargetPixels': int(((target > 0) & (target < 1)).sum()),
            'scope': 'mask branch only; supplied features, positive boxes, identities and classes'}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
