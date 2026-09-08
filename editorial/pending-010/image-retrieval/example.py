"""Original NumPy teaching examples; no pretrained model or real-image benchmark."""
import json
import numpy as np


def matrix(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or not all(x.shape) or not np.isfinite(x).all():
        raise ValueError('Expected a nonempty finite matrix')
    return x


def unit(x):
    x = np.asarray(x, dtype=float)
    n = np.linalg.norm(x)
    if not np.isfinite(x).all() or n <= 1e-12 or not np.isfinite(n):
        raise ValueError('A zero or nonfinite vector has no unit direction')
    return x / n


def unit_backward(x, gradient):
    y = unit(x)
    return (gradient - y * np.sum(y * gradient)) / np.linalg.norm(x)


def assignments(x, centers):
    x, centers = matrix(x), matrix(centers)
    if x.shape[1] != centers.shape[1]:
        raise ValueError('Descriptor dimensions differ')
    return ((x[:, None] - centers[None]) ** 2).sum(axis=2).argmin(axis=1)


def bow(x, centers):
    # Raw counts: no implicit corpus IDF or vocabulary training.
    return np.bincount(assignments(x, centers), minlength=len(centers))


def vlad(x, centers):
    x, centers = matrix(x), matrix(centers)
    a = assignments(x, centers)
    residuals = np.zeros_like(centers)
    np.add.at(residuals, a, x - centers[a])
    return unit(residuals.reshape(-1))


def gem(x, p=3.0):
    """Positive activations, scalar p. Return output and analytic derivatives."""
    x = matrix(x)
    if (x <= 0).any() or not np.isfinite(p) or p <= 0:
        raise ValueError('GeM requires positive activations and p > 0 here')
    logs = np.log(x)
    largest = logs.max(axis=0)
    delta = logs - largest
    a = p * delta
    weights = np.exp(a)
    weights /= weights.sum(axis=0)
    log_mean = np.log(np.exp(a).mean(axis=0))
    y = np.exp(largest + log_mean / p)
    dx = y * weights / x
    dp = (y / p) * ((weights * delta).sum(axis=0) - log_mean / p)
    return y, dx, dp


def netvlad(x, w, b, centers):
    """Complete small aggregation layer. No CNN feature extractor is hidden."""
    x, w, centers = matrix(x), matrix(w), matrix(centers)
    b = np.asarray(b, dtype=float)
    if w.shape != centers.shape or x.shape[1] != w.shape[1] or b.shape != (len(w),) or not np.isfinite(b).all():
        raise ValueError('Incompatible NetVLAD shapes')
    logits = x @ w.T + b
    logits -= logits.max(axis=1, keepdims=True)
    a = np.exp(logits)
    a /= a.sum(axis=1, keepdims=True)
    residuals = x[:, None, :] - centers[None, :, :]
    v = (a[:, :, None] * residuals).sum(axis=0)
    # A zero cluster residual is explicitly rejected, not divided by zero.
    rows = np.stack([unit(row) for row in v])
    y = unit(rows.reshape(-1))
    return y, (x, w, centers, a, residuals, v, rows)


def netvlad_backward(cache, gradient):
    x, w, centers, a, residuals, v, rows = cache
    dr = unit_backward(rows.reshape(-1), gradient).reshape(v.shape)
    dv = np.stack([unit_backward(row, grad) for row, grad in zip(v, dr)])
    da = np.einsum('nkd,kd->nk', residuals, dv)
    dz = a * (da - (a * da).sum(axis=1, keepdims=True))
    dx = a @ dv + dz @ w
    dw = dz.T @ x
    db = dz.sum(axis=0)
    dc = -a.sum(axis=0)[:, None] * dv
    return dx, dw, db, dc


def ranking_metrics(order, relevant, ignored=(), k=1):
    """Binary full-list AP plus explicitly different Oxford trapezoidal AP."""
    order = list(order)
    relevant, ignored = set(relevant), set(ignored)
    if len(order) != len(set(order)) or relevant & ignored:
        raise ValueError('Duplicate result IDs or conflicting relevance labels')
    if not isinstance(k, (int, np.integer)) or isinstance(k, bool) or k < 1:
        raise ValueError('k must be a positive integer')
    if not relevant <= set(order):
        raise ValueError('Full-ranking example requires every positive in the list')
    kept = [v for v in order if v not in ignored]
    if not relevant:
        return {'ap': None, 'oxford_ap': None, 'precision': None, 'recall': None, 'hit': None}
    ranks = [i for i, v in enumerate(kept, 1) if v in relevant]
    ap = sum(j / rank for j, rank in enumerate(ranks, 1)) / len(relevant)
    area = sum(((1 if rank == 1 else (j - 1) / (rank - 1)) + j / rank) / 2
               for j, rank in enumerate(ranks, 1)) / len(relevant)
    retrieved = set(kept[:k]) & relevant
    return {'ap': ap, 'oxford_ap': area, 'precision': len(retrieved) / k,
            'recall': len(retrieved) / len(relevant), 'hit': int(bool(retrieved))}


def protocol(easy, hard, unclear, mode):
    e, h, u = set(easy), set(hard), set(unclear)
    if e & h or e & u or h & u:
        raise ValueError('Ground-truth labels must be disjoint')
    if mode == 'easy':
        return e, h | u
    if mode == 'medium':
        return e | h, u
    if mode == 'hard':
        return h, e | u
    raise ValueError('Unknown evaluation protocol')


def search_inputs(query, database, k):
    q = np.asarray(query, dtype=float)
    x = matrix(database)
    if q.shape != (x.shape[1],) or not np.isfinite(q).all() or not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= len(x):
        raise ValueError('Invalid query or k')
    return q, x


def exact_search(query, database, k):
    q, x = search_inputs(query, database, k)
    d = ((x - q) ** 2).sum(axis=1)
    return np.argsort(d, kind='stable')[:k].tolist()


def build_coarse_index(database, centers):
    """Offline assignment to a supplied codebook; no PQ compression."""
    x, c = matrix(database).copy(), matrix(centers).copy()
    a = assignments(x, c)
    return x, c, [np.flatnonzero(a == j) for j in range(len(c))]


def coarse_search(query, index, probes=1, k=1):
    """Query a previously built index, without scanning unselected vectors."""
    x, c, lists = index
    if not isinstance(probes, int) or isinstance(probes, bool) or not 1 <= probes <= len(c):
        raise ValueError('Invalid number of probes')
    query = np.asarray(query, dtype=float)
    if query.shape != (x.shape[1],) or not np.isfinite(query).all() or not isinstance(k,int) or isinstance(k,bool) or not 1 <= k <= len(x):
        raise ValueError('Invalid query or k')
    selected = exact_search(query, c, probes)
    ids = np.sort(np.concatenate([lists[j] for j in selected]))
    if not len(ids):
        return [], []
    d = ((x[ids] - query) ** 2).sum(axis=1)
    order = ids[np.argsort(d, kind='stable')[:k]].tolist()
    return order, ids.tolist()


def patches(image):
    """Raw nonzero 2x2 tiles with their pixel coordinates; not SIFT."""
    image = matrix(image)
    if any(s % 2 for s in image.shape):
        raise ValueError('Even image dimensions required')
    descriptors, positions = [], []
    for y in range(0, image.shape[0], 2):
        for x in range(0, image.shape[1], 2):
            p = image[y:y+2, x:x+2].reshape(-1)
            if np.any(p):
                descriptors.append(p)
                positions.append([x, y])
    if not descriptors:
        raise ValueError('No nonzero patches')
    return np.array(descriptors), np.array(positions)


def translation_consensus(query_image, image, tolerance=0.01, descriptor_tolerance=1e-8):
    """Exhaustive translation hypotheses from mutual nearest raw tiles."""
    if not np.isfinite(tolerance) or tolerance < 0 or not np.isfinite(descriptor_tolerance) or descriptor_tolerance < 0:
        raise ValueError('Invalid geometric tolerance')
    q, qp = patches(query_image)
    d, dp = patches(image)
    distances = ((q[:, None] - d[None]) ** 2).sum(axis=2)
    forward, backward = distances.argmin(axis=1), distances.argmin(axis=0)
    pairs = [(i, j) for i, j in enumerate(forward)
             if backward[j] == i and distances[i,j] <= descriptor_tolerance**2]
    if not pairs:
        return {'inliers': 0, 'matches': 0, 'translation': None}
    shifts = np.array([dp[j] - qp[i] for i, j in pairs])
    counts = (np.linalg.norm(shifts[:, None] - shifts[None], axis=2) <= tolerance).sum(axis=1)
    best = int(counts.argmax())
    return {'inliers': int(counts[best]), 'matches': len(pairs), 'translation': shifts[best].tolist()}


def demo():
    # Six unique tile patterns; shuffling preserves every orderless descriptor.
    tiles = np.array([[1,0,0,0], [0,1,0,0], [0,0,1,0], [0,0,0,1], [1,1,0,0], [1,0,1,0]], dtype=float)
    def mosaic(order):
        return np.block([[tiles[order[3*r+c]].reshape(2,2) for c in range(3)] for r in range(2)])
    query = mosaic(list(range(6)))
    shuffled = mosaic([5, 0, 4, 2, 1, 3])
    shifted = np.pad(query, ((2,2),(2,2)))
    centers = np.array([[0.0]*4, [1.0]*4])
    qdesc, _ = patches(query)
    gallery = [shuffled, shifted]  # Stable similarity tie returns distractor first.
    scores = [float(vlad(qdesc, centers) @ vlad(patches(im)[0], centers)) for im in gallery]
    first = np.argsort(-np.array(scores), kind='stable').tolist()
    geometry = [translation_consensus(query, im) for im in gallery]
    reranked = sorted(first, key=lambda i: -geometry[i]['inliers'])
    before = ranking_metrics(first, {1})
    after = ranking_metrics(reranked, {1})
    # Independent supplied-descriptor training example: full NetVLAD gradients.
    rng = np.random.default_rng(29)
    x = rng.normal(size=(5, 3))
    w, b, c = rng.normal(size=(2, 3)), rng.normal(size=2), rng.normal(size=(2, 3))
    target = unit(rng.normal(size=6))
    y, cache = netvlad(x, w, b, c)
    loss = float(np.sum((y-target)**2) / 2)
    dx, dw, db, dc = netvlad_backward(cache, y-target)
    trained, _ = netvlad(x, w-0.05*dw, b-0.05*db, c-0.05*dc)
    newloss = float(np.sum((trained-target)**2) / 2)
    index = build_coarse_index([[0.], [1.01]], [[0.], [2.]])
    probe1 = coarse_search(np.array([0.99]), index, 1)
    probe2 = coarse_search(np.array([0.99]), index, 2)
    return {'query_pixels': query.tolist(), 'shuffled_pixels': shuffled.tolist(),
            'shifted_pixels': shifted.tolist(), 'global_scores': scores,
            'initial_order': first, 'geometry': geometry, 'reranked_order': reranked,
            'before': before, 'after': after,
            'gem': {str(p): gem(np.array([[1.], [4.]]), p)[0].tolist() for p in [1,3,30]},
            'aggregation_training': {'parameters': w.size+b.size+c.size, 'loss_before': loss,
                                     'loss_after': newloss, 'input_gradient_norm': float(np.linalg.norm(dx))},
            'coarse_probe1': probe1, 'coarse_probe2': probe2,
            'ap_conventions': ranking_metrics(['bad','good'], {'good'})}


if __name__ == '__main__':
    print(json.dumps({k:v for k,v in demo().items() if not k.endswith('_pixels')}, indent=2))
