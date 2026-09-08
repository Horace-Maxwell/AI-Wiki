"""Original reduced SAM-style prompt encoder and complete mask-decoder forward.

Single supplied HWC image embedding, one prompt set, no image encoder/training.
Float64 random parameters show computation, not useful pretrained segmentation.
Follows the explicitly studied SAM1 inference graph, not SAM2/SAM3 interfaces.
"""
import json
import math
import numpy as np


def shape2(value):
    if len(value) != 2 or any(type(n) is not int or n < 1 for n in value):
        raise ValueError('two positive integer dimensions required')
    return tuple(value)


def array(value, dimensions):
    x = np.asarray(value, float)
    if x.ndim != dimensions or not np.isfinite(x).all():
        raise ValueError('finite array with the specified rank required')
    return x


def linear(x, parameters):
    w, b = parameters
    return x @ w + b


def norm(x, parameters, eps=1e-5):
    weight, bias = parameters
    centered = x-x.mean(axis=-1, keepdims=True)
    return centered/np.sqrt(np.mean(centered**2, axis=-1, keepdims=True)+eps)*weight+bias


def gelu(x):
    return .5*x*(1+np.vectorize(math.erf, otypes=[float])(x/np.sqrt(2)))


def mlp(x, layers):
    for i, p in enumerate(layers):
        x = linear(x, p)
        if i+1 < len(layers):
            x = np.maximum(x, 0)
    return x


def attention(q, k, v, parameters, heads):
    q, k, v = [linear(x, parameters[name]) for x, name in zip([q, k, v], ['q', 'k', 'v'])]
    width = q.shape[-1]
    if width % heads or len(k) != len(v) or len(k) == 0:
        raise ValueError('compatible heads and nonempty key/value sequences required')
    d = width//heads
    q, k, v = [x.reshape(len(x), heads, d).transpose(1, 0, 2) for x in [q, k, v]]
    score = q @ k.transpose(0, 2, 1)/np.sqrt(d)
    score -= score.max(axis=-1, keepdims=True)
    weights = np.exp(score)
    weights /= weights.sum(axis=-1, keepdims=True)
    mixed = (weights@v).transpose(1, 0, 2).reshape(q.shape[1], width)
    return linear(mixed, parameters['out'])


def conv_stride2(x, parameters):
    kernel, bias = parameters
    if x.shape[0] % 2 or x.shape[1] % 2:
        raise ValueError('even spatial dimensions required')
    out = np.broadcast_to(bias, (x.shape[0]//2, x.shape[1]//2, len(bias))).copy()
    for y in range(2):
        for z in range(2):
            out += x[y::2, z::2] @ kernel[y, z]
    return out


def transpose2(x, parameters):
    kernel, bias = parameters
    out = np.broadcast_to(bias, (2*x.shape[0], 2*x.shape[1], len(bias))).copy()
    for y in range(2):
        for z in range(2):
            out[y::2, z::2] += x @ kernel[y, z]
    return out


def make_parameters(width=32, heads=4, depth=2, seed=19):
    if any(type(n) is not int or n < 1 for n in [width, heads, depth]) or width % 8 or (width//2) % heads:
        raise ValueError('width divisible by eight; heads must divide half-width')
    rng = np.random.default_rng(seed)
    def fc(a, b):
        return [rng.normal(0, 1/np.sqrt(a), (a, b)), rng.normal(0, .01, b)]
    def ln(c):
        return [np.ones(c), np.zeros(c)]
    def conv(a, b):
        return [rng.normal(0, 1/np.sqrt(4*a), (2, 2, a, b)), np.zeros(b)]
    def att(rate):
        inner = width//rate
        return {**{key: fc(width, inner) for key in ['q', 'k', 'v']}, 'out': fc(inner, width)}
    def layers(out):
        return [fc(width, width), fc(width, width), fc(width, out)]
    blocks = [{'self': att(1), 'to_image': att(2), 'to_tokens': att(2),
               'mlp': [fc(width, 2*width), fc(2*width, width)],
               'norms': [ln(width) for _ in range(4)]} for _ in range(depth)]
    return {'width': width, 'heads': heads,
            'frequencies': rng.normal(size=(2, width//2)),  # Frozen random Fourier buffer.
            'point_types': rng.normal(0, .1, (4, width)),
            'not_point': rng.normal(0, .1, width), 'no_mask': rng.normal(0, .1, width),
            'mask_down': [conv(1, 4), ln(4), conv(4, 16), ln(16), fc(16, width)],
            'output_tokens': rng.normal(0, .1, (5, width)),  # IoU then four mask tokens.
            'blocks': blocks, 'final_attention': att(2), 'final_norm': ln(width),
            'up': [conv(width, width//4), ln(width//4), conv(width//4, width//8)],
            'hyper': [layers(width//8) for _ in range(4)], 'quality': layers(4)}


def position(coords, frequencies):
    coords = array(coords, 2)
    if coords.shape[1] != 2:
        raise ValueError('XY coordinate pairs required')
    phase = 2*np.pi*((2*coords-1)@frequencies)
    return np.concatenate([np.sin(phase), np.cos(phase)], axis=-1)


def grid_position(grid_shape, frequencies):
    h, w = shape2(grid_shape)
    y, x = np.indices((h, w))
    coords = np.stack([(x+.5)/w, (y+.5)/h], axis=-1)
    return position(coords.reshape(-1, 2), frequencies).reshape(h, w, -1)


def encode_prompts(p, grid_shape, image_shape, points=None, labels=None, box=None, mask=None):
    h, w = shape2(grid_shape)
    ih, iw = shape2(image_shape)
    sparse = []
    if points is None and labels is not None:
        raise ValueError('labels require points')
    if points is not None:
        points = array(points, 2)
        labels = np.asarray(labels)
        if points.shape[1] != 2 or labels.shape != (len(points),) or labels.dtype.kind not in 'iu' or not np.isin(labels, [-1, 0, 1]).all():
            raise ValueError('XY points with integer labels -1,0,1 required')
        emb = position((points+.5)/[iw, ih], p['frequencies'])
        for i, label in enumerate(labels):
            emb[i] = p['not_point'] if label == -1 else emb[i]+p['point_types'][int(label)]
        sparse.extend(emb)
        if box is None:
            sparse.append(p['not_point'].copy())
    if box is not None:
        box = array(box, 1)
        if box.shape != (4,) or np.any(box[2:] <= box[:2]):
            raise ValueError('one strictly positive XYXY box required')
        corners = position((box.reshape(2, 2)+.5)/[iw, ih], p['frequencies'])
        sparse.extend(corners+p['point_types'][2:4])
    sparse = np.asarray(sparse, float).reshape(-1, p['width'])
    if mask is None:
        dense = np.broadcast_to(p['no_mask'], (h, w, p['width'])).copy()
    else:
        mask = array(mask, 2)
        if mask.shape != (4*h, 4*w):
            raise ValueError('mask logits must have four times the embedding height/width')
        a, n1, b, n2, c = p['mask_down']
        dense = gelu(norm(conv_stride2(mask[..., None], a), n1, 1e-6))
        dense = gelu(norm(conv_stride2(dense, b), n2, 1e-6))
        dense = linear(dense, c)
    return sparse, dense


def two_way(p, image, pe, tokens):
    initial = tokens.copy()
    q = tokens.copy()
    k = image.reshape(-1, p['width']).copy()
    pe = pe.reshape(k.shape)
    trace = []
    for i, block in enumerate(p['blocks']):
        # Fixed public inference graph: first self-attention has neither
        # re-added prompt encoding nor residual addition; later blocks do.
        if i == 0:
            q = attention(q, q, q, block['self'], p['heads'])
        else:
            q = q+attention(q+initial, q+initial, q, block['self'], p['heads'])
        q = norm(q, block['norms'][0])
        q = norm(q+attention(q+initial, k+pe, k, block['to_image'], p['heads']), block['norms'][1])
        q = norm(q+mlp(q, block['mlp']), block['norms'][2])
        k = norm(k+attention(k+pe, q+initial, q, block['to_tokens'], p['heads']), block['norms'][3])
        trace.append({'tokens': list(q.shape), 'imageSequence': list(k.shape)})
    q = norm(q+attention(q+initial, k+pe, k, p['final_attention'], p['heads']), p['final_norm'])
    return q, k.reshape(image.shape), trace


def decode(p, image_embedding, sparse, dense, multimask=True):
    image = array(image_embedding, 3)
    sparse, dense = array(sparse, 2), array(dense, 3)
    if min(image.shape) < 1 or image.shape[-1] != p['width'] or sparse.shape[1] != p['width'] or dense.shape != image.shape or type(multimask) is not bool:
        raise ValueError('compatible image/prompt dimensions and boolean mode required')
    pe = grid_position(image.shape[:2], p['frequencies'])
    tokens = np.concatenate([p['output_tokens'], sparse])
    updated, spatial, trace = two_way(p, image+dense, pe, tokens)
    first, normalization, second = p['up']
    enlarged = gelu(norm(transpose2(spatial, first), normalization, 1e-6))
    enlarged = gelu(transpose2(enlarged, second))
    dynamic = np.stack([mlp(updated[1+i], p['hyper'][i]) for i in range(4)])
    all_masks = np.einsum('kc,hwc->khw', dynamic, enlarged)
    all_scores = mlp(updated[0], p['quality'])  # No sigmoid: estimates are not bounded.
    selection = slice(1, 4) if multimask else slice(0, 1)
    return {'logits': all_masks[selection], 'quality': all_scores[selection],
            'allLogits': all_masks, 'allQuality': all_scores,
            'trace': trace, 'upscaledShape': list(enlarged.shape)}


def resize_shape(original, target):
    h, w = shape2(original)
    if type(target) is not int or target < 1:
        raise ValueError('positive target side required')
    ratio = target/max(h, w)
    size = (int(h*ratio+.5), int(w*ratio+.5))
    if min(size) == 0:
        raise ValueError('aspect ratio rounds a dimension to zero')
    return size


def transform_coords(coords, original, target):
    coords = array(coords, 2)
    if coords.shape[1] != 2:
        raise ValueError('XY coordinates required')
    h, w = shape2(original)
    nh, nw = resize_shape(original, target)
    return coords*[nw/w, nh/h]


def resize_logits(masks, size):
    """Bilinear align_corners=False coordinates with border clamping; no antialias.

    Used only for logit upsampling, not as a substitute for SAM's PIL image resize.
    """
    masks = array(masks, 3)
    if min(masks.shape) < 1:
        raise ValueError('nonempty K,H,W logits required')
    oh, ow = shape2(size)
    _, h, w = masks.shape
    out = np.empty((len(masks), oh, ow))
    for row in range(oh):
        y = np.clip((row+.5)*h/oh-.5, 0, h-1)
        y0, y1 = int(y), min(int(y)+1, h-1)
        dy = y-y0
        for col in range(ow):
            x = np.clip((col+.5)*w/ow-.5, 0, w-1)
            x0, x1 = int(x), min(int(x)+1, w-1)
            dx = x-x0
            out[:, row, col] = ((1-dy)*((1-dx)*masks[:, y0, x0]+dx*masks[:, y0, x1])
                                  +dy*((1-dx)*masks[:, y1, x0]+dx*masks[:, y1, x1]))
    return out


def postprocess(logits, resized_shape, original_shape, padded_side):
    rh, rw = shape2(resized_shape)
    shape2(original_shape)
    if type(padded_side) is not int or padded_side < max(rh, rw):
        raise ValueError('padded side must contain the resized image')
    square = resize_logits(logits, (padded_side, padded_side))
    return resize_logits(square[:, :rh, :rw], original_shape)


def stability(logits, threshold=0., offset=1.):
    logits = array(logits, 3)
    if min(logits.shape[1:]) < 1 or not np.isfinite([threshold, offset]).all() or offset < 0:
        raise ValueError('finite threshold/nonnegative offset and spatial dimensions required')
    small = (logits > threshold+offset).sum(axis=(1, 2))
    large = (logits > threshold-offset).sum(axis=(1, 2))
    # Zero union remains undefined (NaN), rather than inventing a stable mask.
    return np.divide(small, large, out=np.full(len(logits), np.nan), where=large != 0)


def demo():
    p = make_parameters()
    image = np.random.default_rng(5).normal(size=(2, 3, p['width']))
    sparse, dense = encode_prompts(p, (2, 3), (16, 24), [[4., 5.]], [1])
    result = decode(p, image, sparse, dense)
    single = decode(p, image, sparse, dense, False)
    neg, nd = encode_prompts(p, (2, 3), (16, 24), [[4., 5.]], [0])
    changed = decode(p, image, neg, nd)
    mask = result['logits'][int(np.argmax(result['quality']))]
    rs, rd = encode_prompts(p, (2, 3), (16, 24), [[4., 5.]], [1], mask=mask)
    refined = decode(p, image, rs, rd, False)
    return {'embeddingShape': list(image.shape), 'sparseShape': list(sparse.shape),
            'allMaskShape': list(result['allLogits'].shape), 'multimaskShape': list(result['logits'].shape),
            'singleMaskShape': list(single['logits'].shape), 'upscaledShape': result['upscaledShape'],
            'trace': result['trace'], 'quality': result['quality'].tolist(),
            'negativePointLogitDifference': float(np.max(np.abs(result['logits']-changed['logits']))),
            'denseFeedbackLogitDifference': float(np.max(np.abs(single['logits']-refined['logits']))),
            'inputEmbeddingUnchanged': bool(np.array_equal(image, np.random.default_rng(5).normal(size=image.shape))),
            'scope': 'random-parameter SAM1-style decoder forward on supplied features, not trained segmentation'}


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
