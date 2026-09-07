import numpy as np


def small_gradient():
    x = np.float16(2.0 ** -13)
    residual = x  # w=1, target=0
    scale = np.float16(256)
    raw = np.float16(residual * x)
    scaled = np.float16(np.float16(scale * residual) * x)
    rescued = np.float32(scaled) / np.float32(scale)
    too_late = np.float32(np.float16(scale * raw)) / np.float32(scale)
    return float(raw), float(rescued), float(too_late)


def master_updates(steps=64):
    if type(steps) is not int or not 0 <= steps <= 128:
        raise ValueError('Use 0 to 128 integer steps.')
    half, master = np.float16(1), np.float32(1)
    delta = np.float32(2.0 ** -13)
    for _ in range(steps):
        half = np.float16(half - np.float16(delta))
        master = np.float32(master - delta)
    return float(half), float(master), float(np.float16(master))


def retry_update():
    master = np.float32(1)
    gradient, rate, scale = np.float32(512), np.float32(1 / 1024), 256
    attempts = []
    for _ in range(4):
        with np.errstate(over='ignore'):
            scaled = np.float16(np.float16(gradient) * np.float16(scale))
        accepted = bool(np.isfinite(scaled))
        if accepted:
            master -= rate * (np.float32(scaled) / np.float32(scale))
        attempts.append((scale, accepted, float(master)))
        if accepted:
            return attempts
        scale //= 2
    raise RuntimeError('No finite gradient within the retry budget.')


if __name__ == '__main__':
    print('raw, rescued, scaled too late:', small_gradient())
    print('half, master, cast master:', master_updates())
    print('scale, accepted, weight:', retry_update())
    with np.errstate(over='ignore'):
        print('forward overflow:', float(np.float16(500) * np.float16(500)))
