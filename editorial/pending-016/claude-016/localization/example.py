import numpy as np

# Synthetic 1-D localization on a ring corridor (length 20 m) with known door
# positions. The sensor reports the distance to the next door ahead. All numbers
# are invented toy settings; the kidnapping is a scripted teleport.
L = 20.0
DOORS = np.array([1.0, 3.0, 4.0, 9.0, 15.0])
U, MOTION_SD, SENSOR_SD, P_OUT = 0.5, 0.1, 0.3, 0.1
T, KIDNAP_AT, JUMP = 80, 50, 7.0


def wrap(x):
    return np.mod(x, L)


def ring_err(a, b):
    d = np.abs(wrap(a) - wrap(b))
    return np.minimum(d, L - d)


def dist_ahead(x):
    d = wrap(DOORS[None, :] - np.atleast_1d(x)[:, None])
    return d.min(axis=1)


def likelihood(z, x):
    d = dist_ahead(x)
    hit = np.exp(-0.5 * ((z - d) / SENSOR_SD) ** 2) / (SENSOR_SD * np.sqrt(2 * np.pi))
    return (1 - P_OUT) * hit + P_OUT / L


def world(seed):
    rng = np.random.default_rng(seed)
    x, xs, zs = 6.2, [], []
    for k in range(1, T + 1):
        x = wrap(x + U + rng.normal(0.0, 0.05))
        if k == KIDNAP_AT:
            x = wrap(x + JUMP)
        xs.append(x)
        d = dist_ahead(x)[0]
        z = rng.uniform(0, L) if rng.uniform() < P_OUT else d + rng.normal(0.0, SENSOR_SD)
        zs.append(z)
    return np.array(xs), np.array(zs)


def systematic(w, rng):
    n = len(w)
    idx = np.searchsorted(np.cumsum(w), rng.uniform(0, 1.0 / n) + np.arange(n) / n)
    return np.minimum(idx, n - 1)


def estimate(x, w):
    ang = 2 * np.pi * x / L
    return wrap(L * np.arctan2(np.sum(w * np.sin(ang)), np.sum(w * np.cos(ang))) / (2 * np.pi))


def mcl(zs, xs, n, inject, seed):
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, L, n)
    rows = []
    for k in range(1, T + 1):
        x = wrap(x + U + rng.normal(0.0, MOTION_SD, n))
        w = likelihood(zs[k - 1], x)
        w = w / w.sum()
        near = float(np.sum(w[ring_err(x, xs[k - 1]) < 0.5]))
        rows.append((ring_err(estimate(x, w), xs[k - 1]), near))
        x = x[systematic(w, rng)]
        m = rng.uniform(size=n) < inject
        x[m] = rng.uniform(0, L, int(m.sum()))
    return np.array(rows)


def grid(zs, xs, cells=400):
    c = (np.arange(cells) + 0.5) * L / cells
    b = np.full(cells, 1.0 / cells)
    off = np.arange(-40, 41) * L / cells
    kern = np.exp(-0.5 * ((off - U) / MOTION_SD) ** 2)
    kern /= kern.sum()
    rows = []
    for k in range(1, T + 1):
        b = sum(p * np.roll(b, s) for p, s in zip(kern, range(-40, 41)))
        b = b * likelihood(zs[k - 1], c)
        b /= b.sum()
        rows.append(float(np.sum(b[ring_err(c, xs[k - 1]) < 0.5])))
    return np.array(rows)


def recovered(rows, start):
    for k in range(start, T + 1):
        if rows[k - 1, 0] < 0.5 and rows[k - 1, 1] > 0.5:
            return k
    return None


xs, zs = world(3)
print("1) Distance-to-next-door sensor is ambiguous on its own")
z0 = dist_ahead(np.array([xs[0]]))[0]
cand = wrap(DOORS - z0)
cand = np.sort(cand[np.abs(dist_ahead(cand) - z0) < 1e-9])
print("   true x=%.2f m, noise-free reading %.2f m; every position giving that reading:" % (xs[0], z0),
      np.round(cand, 2))

print("\n2) Dead reckoning from the true start (odometry only), 20 noise seeds")
errs = []
for s in range(20):
    r = np.random.default_rng(1000 + s)
    errs.append(np.abs(np.cumsum(r.normal(0.0, 0.05, 49))))
errs = np.array(errs)
for k in [1, 10, 25, 49]:
    print("   step %2d: RMS error %.3f m" % (k, np.sqrt(np.mean(errs[:, k - 1] ** 2))))

print("\n3) Global localization then kidnapping at step %d (+%.0f m), N=1000" % (KIDNAP_AT, JUMP))
plain = mcl(zs, xs, 1000, 0.0, 7)
mixed = mcl(zs, xs, 1000, 0.05, 7)
g = grid(zs, xs)
print("   step | plain MCL err, mass<0.5m | MCL+5% random err, mass | grid mass<0.5m")
for k in [1, 2, 3, 5, 10, 20, 49, 50, 51, 55, 60, 70, 80]:
    print("   %3d  |   %5.2f   %.3f           |   %5.2f   %.3f          |  %.3f"
          % (k, plain[k - 1, 0], plain[k - 1, 1], mixed[k - 1, 0], mixed[k - 1, 1], g[k - 1]))
print("   first step with err<0.5 m and mass>0.5: plain %s, +random %s (before kidnap)"
      % (recovered(plain, 1), recovered(mixed, 1)))
print("   recovery after kidnap: plain %s, +random %s" % (recovered(plain, KIDNAP_AT), recovered(mixed, KIDNAP_AT)))
g_rec = next((k for k in range(KIDNAP_AT, T + 1) if g[k - 1] > 0.5), None)
print("   grid filter (400 cells, never drops a cell): mass>0.5 again at step %s" % g_rec)

print("\n4) Repeat the kidnap scenario on 20 synthetic worlds (N=1000)")
for inject in [0.0, 0.01, 0.05, 0.2]:
    rec, track = [], []
    for s in range(20):
        xs_s, zs_s = world(200 + s)
        rows = mcl(zs_s, xs_s, 1000, inject, 300 + s)
        r = recovered(rows, KIDNAP_AT)
        rec.append(r)
        track.append(np.mean(rows[29:KIDNAP_AT - 1, 0]))
    ok = [r - KIDNAP_AT for r in rec if r is not None]
    print("   inject %4.0f%%: recovered %2d/20, median steps %s, mean tracking err steps 30-49 %.3f m"
          % (100 * inject, len(ok), int(np.median(ok)) if ok else "-", np.mean(track)))
