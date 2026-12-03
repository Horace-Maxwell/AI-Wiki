import numpy as np

# Synthetic 1-D constant-velocity target: state (position, velocity), dt = 1, position measured.
A = np.array([[1.0, 1.0], [0.0, 1.0]])
C = np.array([[1.0, 0.0]])
q, r = 0.3, 1.0
Q = q * np.array([[1 / 3, 1 / 2], [1 / 2, 1.0]])
R = np.array([[r]])
m0 = np.array([0.0, 1.0])
P0 = np.eye(2)


def simulate(rng, K):
    x = rng.multivariate_normal(m0, P0)
    xs, ys = [], []
    for _ in range(K):
        x = A @ x + rng.multivariate_normal(np.zeros(2), Q)
        xs.append(x)
        ys.append(C @ x + rng.normal(0.0, np.sqrt(r), 1))
    return np.array(xs), np.array(ys)


def kalman(ys, Qf, Rf):
    # ys has shape (..., K, 1); every leading index is an independent run.
    lead = ys.shape[:-2]
    m = np.broadcast_to(m0, lead + (2,)).copy()
    P = np.broadcast_to(P0, lead + (2, 2)).copy()
    ms, Ps, gains = [], [], []
    for k in range(ys.shape[-2]):
        m = m @ A.T
        P = A @ P @ A.T + Qf
        S = P[..., 0, 0] + Rf[0, 0]
        Kg = P[..., :, 0] / S[..., None]
        m = m + Kg * (ys[..., k, 0] - m[..., 0])[..., None]
        P = P - S[..., None, None] * Kg[..., :, None] * Kg[..., None, :]
        ms.append(m)
        Ps.append(P)
        gains.append(Kg)
    return np.stack(ms, -2), np.stack(Ps, -3), np.stack(gains, -2)


print("1) first step by hand (prior mean (0, 1), P0 = I, q = 0.3, r = 1, measurement y1 = 2.0)")
Pp = A @ P0 @ A.T + Q
S = C @ Pp @ C.T + R
Kg = Pp @ C.T / S[0, 0]
mp = A @ m0
mu = mp + Kg[:, 0] * (2.0 - mp[0])
Pu = Pp - Kg @ S @ Kg.T
print("   predicted P =", np.round(Pp, 4).tolist(), " S =", round(S[0, 0], 4))
print("   gain K =", np.round(Kg[:, 0], 4).tolist())
print("   updated mean =", np.round(mu, 4).tolist(), " updated P =", np.round(Pu, 4).tolist())

print("2) recursive filter vs batch weighted least squares over the whole record")
rng = np.random.default_rng(16)
K = 20
xs, ys = simulate(rng, K)
ms, Ps, gains = kalman(ys, Q, R)
n = 2
N = (K + 1) * n
H = np.zeros((n + K * n + K, N))
z = np.zeros(n + K * n + K)
w = np.zeros(n + K * n + K)
H[0:2, 0:2] = np.eye(2)
z[0:2] = m0
row = 2
Qi = np.linalg.inv(Q)
blocks = [(slice(0, 2), slice(0, 2), np.linalg.inv(P0))]
for k in range(1, K + 1):
    H[row:row + 2, (k - 1) * n:k * n] = -A
    H[row:row + 2, k * n:(k + 1) * n] = np.eye(2)
    blocks.append((slice(row, row + 2), slice(row, row + 2), Qi))
    row += 2
    H[row, k * n:(k + 1) * n] = C[0]
    z[row] = ys[k - 1, 0]
    blocks.append((slice(row, row + 1), slice(row, row + 1), np.array([[1 / r]])))
    row += 1
Winv = np.zeros((row, row))
for a, b, M in blocks:
    Winv[a, b] = M
info = H.T @ Winv @ H
xb = np.linalg.solve(info, H.T @ Winv @ z)
cov_b = np.linalg.inv(info)
print("   final filtered mean  =", np.round(ms[-1], 6).tolist())
print("   batch estimate at K  =", np.round(xb[-2:], 6).tolist())
print("   mean and covariance agree to 1e-9:", bool(np.abs(ms[-1] - xb[-2:]).max() < 1e-9 and np.abs(Ps[-1] - cov_b[-2:, -2:]).max() < 1e-9))
mid = 10
print("   at k = %d: filter position %.4f, batch (smoothed) position %.4f, truth %.4f" % (mid, ms[mid - 1, 0], xb[mid * n], xs[mid - 1, 0]))
print("   position variance at k = %d: filter %.4f, batch %.4f" % (mid, Ps[mid - 1, 0, 0], cov_b[mid * n, mid * n]))
print("   gain at k = 1, 5, 20:", [np.round(gains[i], 4).tolist() for i in (0, 4, 19)])

print("3) consistency: 500 Monte Carlo runs x 50 steps, NEES averaged over runs and steps")
print("   (state dimension 2: a consistent filter has mean NEES 2; P(NEES > 5.991) = 5%)")
cases = [("correct Q, R", 1.0, 1.0), ("Q x 0.01", 0.01, 1.0), ("Q x 100", 100.0, 1.0),
         ("R x 0.01", 1.0, 0.01), ("R x 100", 1.0, 100.0)]
rng = np.random.default_rng(2026)
runs = [simulate(rng, 50) for _ in range(500)]
X = np.array([xs for xs, _ in runs])
Y = np.array([ys for _, ys in runs])
for name, fq, fr in cases:
    ms, Ps, _ = kalman(Y, fq * Q, fr * R)
    e = X - ms
    nees = np.einsum("rki,rkij,rkj->rk", e, np.linalg.inv(Ps), e)
    rmse = np.sqrt(np.mean(e[..., 0] ** 2))
    print("   %-13s mean NEES %8.3f  share > 5.991 %6.1f%%  position RMSE %.3f" % (name, nees.mean(), 100 * np.mean(nees > 5.991), rmse))
