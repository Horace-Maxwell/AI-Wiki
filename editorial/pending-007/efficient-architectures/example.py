import numpy as np


def separable_and_dense(x, depthwise, pointwise):
    x, d, p = [np.asarray(v, dtype=float) for v in (x, depthwise, pointwise)]
    if x.ndim != 3 or d.ndim != 3 or p.ndim != 2 or not all(1 <= v <= 8 for v in x.shape) or d.shape[:2] not in ((1, 1), (3, 3)) or d.shape[2] != x.shape[2] or p.shape[0] != x.shape[2] or not 1 <= p.shape[1] <= 8:
        raise ValueError('Use small HWC inputs, a 1x1 or 3x3 depthwise filter and a matching channel map.')
    if not all(np.isfinite(v).all() for v in (x, d, p)):
        raise ValueError('All arrays must be finite.')
    h, w, cin = x.shape; size = d.shape[0]; cout = p.shape[1]
    padded = np.pad(x, ((size//2, size//2), (size//2, size//2), (0, 0)))
    middle = np.zeros_like(x); sparse_out = np.zeros((h, w, cout)); dense_out = np.zeros_like(sparse_out)
    kernel = d[:, :, :, None] * p[None, None, :, :]
    separable_macs = dense_macs = 0
    for y in range(h):
        for z in range(w):
            patch = padded[y:y+size, z:z+size]
            for c in range(cin):
                middle[y, z, c] = np.sum(patch[:, :, c] * d[:, :, c]); separable_macs += size*size
            for c in range(cout):
                sparse_out[y, z, c] = middle[y, z] @ p[:, c]; separable_macs += cin
                dense_out[y, z, c] = np.sum(patch * kernel[:, :, :, c]); dense_macs += patch.size
    return sparse_out, dense_out, kernel, (separable_macs, dense_macs), (d.size+p.size, kernel.size)


def example():
    x = np.arange(50, dtype=float).reshape(5, 5, 2)
    d = np.zeros((3, 3, 2)); d[1,1,0] = 2; d[0,1,0] = 1; d[1,0,1] = -1; d[1,2,1] = 1
    p = np.array([[1,2,-1],[0,1,3]], dtype=float)
    return x, d, p


if __name__ == '__main__':
    result = separable_and_dense(*example())
    print('center output', result[0][2,2].tolist(), 'maximum discrepancy', float(np.max(np.abs(result[0]-result[1]))))
    print('separable / dense MACs', result[3], 'weight slots', result[4])
    x, d, p = example(); single = separable_and_dense(x,d,p[:,:1])
    print('one output channel: separable / dense MACs', single[3])
    not_separable = np.zeros((9,2)); not_separable[0,0] = 1; not_separable[1,1] = 1
    print('single-input spatial/output matrix rank', int(np.linalg.matrix_rank(not_separable)),
          'singular values', np.linalg.svd(not_separable,compute_uv=False).tolist())
