import numpy as np

# Synthetic, deterministic illustration of model predictive control (MPC).
# Part 1: a finite-horizon LQ gain used as a fixed feedback can destabilise.
# Part 2: one-dimensional MPC law with an input bound equals -sat(3x/5).
# Part 3: receding-horizon MPC of a constrained double integrator vs LQR.


def riccati_gain(A, B, Q, R, P, steps):
    for _ in range(steps):
        S = B.T @ P @ B + R
        P = Q + A.T @ P @ A - A.T @ P @ B @ np.linalg.solve(S, B.T @ P @ A)
    K = -np.linalg.solve(B.T @ P @ B + R, B.T @ P @ A)
    return K, P


print("Part 1: first gain of an N-step LQ problem used forever")
A1 = np.array([[4 / 3, -2 / 3], [1.0, 0.0]])
B1 = np.array([[1.0], [0.0]])
C1 = np.array([[-2 / 3, 1.0]])
Q1 = C1.T @ C1 + 0.001 * np.eye(2)
R1 = np.array([[0.001]])
for N in (5, 7, 200):
    K, _ = riccati_gain(A1, B1, Q1, R1, Q1.copy(), N - 1)
    eig = np.sort(np.abs(np.linalg.eigvals(A1 + B1 @ K)))[::-1]
    print(f"  N={N:3d}  |eig(A+BK(0))| = {eig[0]:.3f}, {eig[1]:.3f}")

print()
print("Part 2: x+ = x + u, |u| <= 1, N = 2, stage (x^2+u^2)/2, Vf = x^2/2")
H2 = np.array([[3.0, 1.0], [1.0, 2.0]])


def solve_box_qp(H, q, lo, hi, iters=2000):
    # Projected gradient with step 1/L on a box-constrained QP.
    L = np.linalg.eigvalsh(H).max()
    u = np.zeros(len(q))
    for _ in range(iters):
        u = np.clip(u - (H @ u + q) / L, lo, hi)
    return u


for x in (0.5, 1.0, 5 / 3, 2.25, 3.0, 10.0):
    q = np.array([2.0, 1.0]) * x
    u = solve_box_qp(H2, q, -1.0, 1.0)
    V = 1.5 * x * x + q @ u + 0.5 * u @ H2 @ u
    print(f"  x={x:6.3f}  u0={u[0]:+.4f}  -sat(3x/5)={-np.clip(0.6 * x, -1, 1):+.4f}"
          f"  u1={u[1]:+.4f}  V={V:.4f}")

print()
print("Part 3: double integrator, dt = 0.1, |u| <= 1, |velocity| <= 1")
dt = 0.1
A = np.array([[1.0, dt], [0.0, 1.0]])
B = np.array([[0.5 * dt * dt], [dt]])
Q = np.diag([1.0, 0.1])
R = np.array([[0.1]])
K, P = riccati_gain(A, B, Q, R, Q.copy(), 2000)
print(f"  LQR gain K = [{K[0, 0]:.4f}, {K[0, 1]:.4f}]")

N = 30
n, m = 2, 1
Phi = np.zeros((n * N, n))
Gam = np.zeros((n * N, m * N))
Ak = np.eye(n)
for i in range(N):
    Ak = A @ Ak
    Phi[n * i:n * i + n] = Ak
    for j in range(i + 1):
        Gam[n * i:n * i + n, j] = (np.linalg.matrix_power(A, i - j) @ B)[:, 0]
Qbar = np.kron(np.eye(N), Q)
Qbar[-n:, -n:] = P
Rbar = np.kron(np.eye(N), R)
H = Gam.T @ Qbar @ Gam + Rbar
F = Gam.T @ Qbar @ Phi
Vrow = Gam[1::2]
Cmat = np.vstack([np.eye(N), Vrow])
rho, sigma = 1.0, 1e-6
Minv = np.linalg.inv(H + sigma * np.eye(N) + rho * Cmat.T @ Cmat)


def mpc_input(x, warm):
    # ADMM for min 0.5 u'Hu + q'u  s.t.  -1 <= u <= 1,  -1 <= v(k) <= 1.
    q = F @ x
    offset = Vrow.shape[0]
    lo = np.concatenate([-np.ones(N), -np.ones(offset) - Phi[1::2] @ x])
    hi = np.concatenate([np.ones(N), np.ones(offset) - Phi[1::2] @ x])
    u, z, y = warm
    for _ in range(300):
        u = Minv @ (sigma * u - q + Cmat.T @ (rho * z - y))
        Cu = Cmat @ u
        z = np.clip(Cu + y / rho, lo, hi)
        y = y + rho * (Cu - z)
    shift = (np.append(u[1:], u[-1]), z, y)
    return u[0], shift


def simulate(policy, steps=80):
    x = np.array([4.0, 0.0])
    xs, us, cost = [x.copy()], [], 0.0
    warm = (np.zeros(N), np.zeros(2 * N), np.zeros(2 * N))
    for _ in range(steps):
        if policy == "mpc":
            u, warm = mpc_input(x, warm)
        else:
            u = (K @ x)[0]
            if policy == "clipped":
                u = float(np.clip(u, -1.0, 1.0))
        cost += x @ Q @ x + R[0, 0] * u * u
        x = A @ x + B[:, 0] * u
        xs.append(x.copy())
        us.append(u)
    xs = np.array(xs)
    us = np.array(us)
    settle = next(k for k in range(len(xs))
                  if np.all(np.abs(xs[k:, 0]) < 0.05)) * dt
    viol = max(np.abs(us).max() - 1.0, np.abs(xs[:, 1]).max() - 1.0, 0.0)
    return dict(umax=np.abs(us).max(), vmax=np.abs(xs[:, 1]).max(), viol=viol,
                xmin=xs[:, 0].min(), cost=cost, settle=settle,
                final=np.abs(xs[-1]).max())


for name in ("lqr", "clipped", "mpc"):
    r = simulate(name)
    print(f"  {name:8s} max|u|={r['umax']:.3f}  max|v|={r['vmax']:.3f}"
          f"  min x={r['xmin']:+.3f}  cost={r['cost']:.2f}"
          f"  settle={r['settle']:.1f}s  violation={r['viol']:.1e}")
