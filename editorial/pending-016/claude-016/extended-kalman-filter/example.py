import numpy as np

# Synthetic range measurements: r = |p - b| + noise, with b a known beacon position.


def ranges(p, beacons):
    d = p[..., None, :2] - beacons
    return np.hypot(d[..., 0], d[..., 1])


def range_jacobian(p, beacons, n):
    d = p[..., None, :2] - beacons
    r = np.hypot(d[..., 0], d[..., 1])
    H = np.zeros(p.shape[:-1] + (len(beacons), n))
    H[..., :, :2] = d / r[..., None]
    return H


print("1) passing a Gaussian through r = |p| (sensor at origin, prior mean (3, 4), covariance s^2 I)")
rng = np.random.default_rng(5)
origin = np.zeros((1, 2))
for s in (0.1, 1.0, 3.0):
    samples = np.array([3.0, 4.0]) + s * rng.standard_normal((400000, 2))
    r = ranges(samples, origin)[:, 0]
    print("   s = %.1f: linearised mean 5.0000 std %.4f | Monte Carlo mean %.4f std %.4f" % (s, s, r.mean(), r.std()))

print("2) one EKF update vs the exact posterior (prior N((3,4), diag(4,1)), one range y = 7, R = 0.01)")
m = np.array([3.0, 4.0])
P = np.diag([4.0, 1.0])
Rr = 0.01
y = 7.0


def update(xop):
    H = range_jacobian(xop, origin, 2)
    S = H @ P @ H.T + Rr
    Kg = P @ H.T / S[0, 0]
    v = y - ranges(xop, origin)[0] - H @ (m - xop)
    return m + Kg @ v, P - Kg @ S @ Kg.T, H, S[0, 0], Kg[:, 0]


m_ekf, P_ekf, H, S, Kg = update(m)
print("   H = %s, S = %.4f, K = %s" % (np.round(H[0], 4).tolist(), S, np.round(Kg, 4).tolist()))
print("   EKF mean %s (range %.4f), covariance %s" % (np.round(m_ekf, 4).tolist(), np.hypot(*m_ekf), np.round(P_ekf, 4).tolist()))
xop = m.copy()
for it in range(50):
    new = update(xop)[0]
    if np.abs(new - xop).max() < 1e-12:
        break
    xop = new
m_iekf = update(xop)[0]
print("   IEKF mean %s (range %.4f) after %d relinearisations" % (np.round(m_iekf, 4).tolist(), np.hypot(*m_iekf), it))
g = np.linspace(-2.0, 9.0, 1101)
GX, GY = np.meshgrid(g, g, indexing="ij")
Pi = np.linalg.inv(P)
ex, ey = GX - m[0], GY - m[1]
logp = -0.5 * (Pi[0, 0] * ex * ex + 2 * Pi[0, 1] * ex * ey + Pi[1, 1] * ey * ey) - 0.5 * (y - np.hypot(GX, GY)) ** 2 / Rr
w = np.exp(logp - logp.max())
w /= w.sum()
mean = np.array([(w * GX).sum(), (w * GY).sum()])
dx, dy = GX - mean[0], GY - mean[1]
cov = np.array([[(w * dx * dx).sum(), (w * dx * dy).sum()], [(w * dx * dy).sum(), (w * dy * dy).sum()]])
i, j = np.unravel_index(np.argmax(logp), logp.shape)
print("   grid posterior: MAP (%.2f, %.2f), mean %s, covariance %s" % (g[i], g[j], np.round(mean, 4).tolist(), np.round(cov, 4).tolist()))

print("3) tracking with two range beacons at (-10, 0) and (10, 0): 500 Monte Carlo runs x 40 steps")
A = np.eye(4)
A[0, 2] = A[1, 3] = 1.0
q = 1e-5
Q1 = q * np.array([[1 / 3, 1 / 2], [1 / 2, 1.0]])
Q = np.zeros((4, 4))
Q[np.ix_([0, 2], [0, 2])] = Q1
Q[np.ix_([1, 3], [1, 3])] = Q1
B = np.array([[-10.0, 0.0], [10.0, 0.0]])
sr = 0.1
R = sr ** 2 * np.eye(2)
m0 = np.array([-8.0, 6.0, 0.4, 0.0])
P0 = np.diag([1.0, 1.0, 1e-4, 1e-4])

rng = np.random.default_rng(16)
x = rng.multivariate_normal(m0, P0, 500)
L = np.linalg.cholesky(Q)
X, Y = [], []
for k in range(40):
    x = x @ A.T + rng.standard_normal((500, 4)) @ L.T
    X.append(x)
    Y.append(ranges(x, B) + sr * rng.standard_normal((500, 2)))
X, Y = np.stack(X, 1), np.stack(Y, 1)


def ekf(mstart, Pstart, iters):
    mm = np.broadcast_to(mstart, (500, 4)).copy()
    PP = np.broadcast_to(Pstart, (500, 4, 4)).copy()
    ms, Ps = [], []
    for k in range(40):
        mm = mm @ A.T
        PP = A @ PP @ A.T + Q
        xo = mm.copy()
        for _ in range(iters):
            H = range_jacobian(xo, B, 4)
            Ht = np.swapaxes(H, -1, -2)
            S = H @ PP @ Ht + R
            Kg = PP @ Ht @ np.linalg.inv(S)
            v = Y[:, k] - ranges(xo, B) - np.einsum("mij,mj->mi", H, mm - xo)
            xo = mm + np.einsum("mij,mj->mi", Kg, v)
        mm = xo
        PP = PP - Kg @ S @ np.swapaxes(Kg, -1, -2)
        ms.append(mm)
        Ps.append(PP)
    return np.stack(ms, 1), np.stack(Ps, 1)


print("   (state dimension 4: a consistent filter has mean NEES 4; P(NEES > 9.488) = 5%)")
runs = [("good start: true prior", m0, P0, 1),
        ("start y = 1, P0 y-var 16, EKF", np.array([-8.0, 1.0, 0.4, 0.0]), np.diag([1.0, 16.0, 1e-4, 1e-4]), 1),
        ("start y = 1, P0 y-var 16, IEKF", np.array([-8.0, 1.0, 0.4, 0.0]), np.diag([1.0, 16.0, 1e-4, 1e-4]), 10),
        ("mirror start y = -6, EKF", np.array([-8.0, -6.0, 0.4, 0.0]), P0, 1),
        ("mirror start y = -6, IEKF", np.array([-8.0, -6.0, 0.4, 0.0]), P0, 10)]
for name, ms0, Ps0, iters in runs:
    ms, Ps = ekf(ms0, Ps0, iters)
    e = X - ms
    nees = np.einsum("rki,rkij,rkj->rk", e, np.linalg.inv(Ps), e)
    final = np.hypot(e[:, -1, 0], e[:, -1, 1])
    claimed = np.sqrt(Ps[:, -1, 0, 0] + Ps[:, -1, 1, 1])
    print("   %s" % name)
    print("      mean NEES %.2f (k = 1: %.2f, k = 40: %.2f), share > 9.488 %.1f%%, final error median %.3f, claimed std %.3f" % (nees.mean(), nees[:, 0].mean(), nees[:, -1].mean(), 100 * np.mean(nees > 9.488), np.median(final), np.median(claimed)))
