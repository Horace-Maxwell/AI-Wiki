import numpy as np


def _matrix(value, name, features=None, allow_empty=False):
    if type(value) is not np.ndarray or value.ndim != 2 or value.shape[1] == 0:
        raise ValueError(name + ' must be a plain matrix with at least one feature')
    if value.dtype.kind not in 'iuf':
        raise ValueError(name + ' must have a real integer or floating dtype')
    if not allow_empty and value.shape[0] == 0:
        raise ValueError(name + ' must contain at least one row')
    if features is not None and value.shape[1] != features:
        raise ValueError('feature dimensions must match')
    with np.errstate(over='raise', invalid='raise'):
        try:
            result = np.array(value, dtype=np.float64, order='C', copy=True)
        except FloatingPointError as exc:
            raise ValueError('float64 conversion overflow') from exc
    if not np.isfinite(result).all() or np.any(np.abs(result) > 1e6):
        raise ValueError('finite coordinates of magnitude at most 1e6 required')
    return result


def nearest_blocks(points, centres, block_rows=64):
    if type(block_rows) is not int or block_rows < 1:
        raise ValueError('block_rows must be a positive integer, not bool')
    c = _matrix(centres, 'centres')
    x = _matrix(points, 'points', features=c.shape[1], allow_empty=True)
    n, d = x.shape
    k = len(c)
    b = min(block_rows, n)
    labels = np.empty(n, dtype=np.intp)
    distances = np.empty(n, dtype=np.float64)
    difference = np.empty((b, k, d), dtype=np.float64)
    squared = np.empty((b, k), dtype=np.float64)
    blocks = 0
    for start in range(0, n, block_rows):
        stop = min(start + block_rows, n)
        size = stop - start
        diff = difference[:size]
        sq = squared[:size]
        with np.errstate(over='raise', invalid='raise'):
            np.subtract(x[start:stop, None, :], c[None, :, :], out=diff)
            np.einsum('bkd,bkd->bk', diff, diff, out=sq, optimize=False)
        if not np.isfinite(sq).all():
            raise ValueError('distance computation was nonfinite')
        chosen = np.argmin(sq, axis=1)
        labels[start:stop] = chosen
        distances[start:stop] = sq[np.arange(size), chosen]
        blocks += 1
    return {'labels': labels, 'squared_distances': distances,
            'blocks': blocks,
            'distance_buffer_bytes': difference.nbytes + squared.nbytes,
            'full_distance_buffer_bytes': 8 * n * k * (d + 1)}


if __name__ == '__main__':
    points = np.array([[0, 0], [2, 0], [5, 2], [9, 3], [4, 4]])
    centres = np.array([[0, 0], [4, 0], [8, 4]])
    result = nearest_blocks(points, centres, block_rows=2)
    print('labels', result['labels'].tolist())
    print('squared distances', result['squared_distances'].tolist())
    print('blocks', result['blocks'])
    print('distance buffers', result['distance_buffer_bytes'], result['full_distance_buffer_bytes'])
    full = nearest_blocks(points, centres, block_rows=len(points))
    print('full agreement', np.array_equal(result['labels'], full['labels']))
    close_x = np.array([[1e6]])
    close_c = np.array([[1e6 - 2e-6], [1e6 - 1e-6]])
    direct = nearest_blocks(close_x, close_c)
    expanded = (close_x * close_x).sum(axis=1)[:, None] + (close_c * close_c).sum(axis=1)[None, :] - 2 * (close_x @ close_c.T)
    print('nearby direct / expanded labels', direct['labels'].tolist(), expanded.argmin(axis=1).tolist())
    print('expanded squared distances', expanded.tolist())
    empty = nearest_blocks(np.empty((0, 2)), centres)
    print('empty', empty['labels'].tolist(), empty['blocks'], empty['distance_buffer_bytes'])
