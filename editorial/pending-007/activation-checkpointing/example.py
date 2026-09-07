import numpy as np


def evaluate(weights, biases, h0=0.3, target=0.5, block=None):
    weights, biases = np.asarray(weights, dtype=float), np.asarray(biases, dtype=float)
    n = len(weights)
    if weights.ndim != 1 or biases.shape != weights.shape or not 1 <= n <= 64 or not np.isfinite(np.r_[weights, biases, h0, target]).all():
        raise ValueError('Use 1 to 64 finite scalar layers.')
    if block is not None and (type(block) is not int or not 1 <= block <= n):
        raise ValueError('Block size must be an integer from 1 to depth.')
    stored, h, calls = {0: float(h0)}, float(h0), 0
    for i in range(n):
        h = float(np.tanh(weights[i] * h + biases[i])); calls += 1
        if block is None or (i + 1) % block == 0 or i + 1 == n:
            stored[i + 1] = h
    value, adjoint = (h - target) ** 2 / 2, h - target
    gw, gb = np.zeros(n), np.zeros(n)
    peak = len(stored)
    boundaries = list(stored) if block is not None else [0, n]
    for start, end in reversed(list(zip(boundaries[:-1], boundaries[1:]))):
        if block is None:
            local = stored
        else:
            local = {start: stored[start]}
            for i in range(start, end):
                local[i + 1] = float(np.tanh(weights[i] * local[i] + biases[i])); calls += 1
            peak = max(peak, len(stored) + len(local))
        for i in range(end - 1, start - 1, -1):
            pre = adjoint * (1 - local[i + 1] ** 2)
            gw[i], gb[i] = pre * local[i], pre
            adjoint = pre * weights[i]
    return value, gw, gb, adjoint, calls, peak


if __name__ == '__main__':
    for block in (None, 4):
        result = evaluate(np.full(16, 0.9), np.full(16, 0.02), block=block)
        print('block', block, 'loss', round(result[0], 12), 'input gradient', round(result[3], 12),
              'forward calls', result[4], 'logical activation slots', result[5])
