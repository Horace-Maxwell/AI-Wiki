import numpy as np

# Synthetic 2-D pose-graph SLAM solved by Gauss-Newton (original toy, not real data).
# Pose = (x, y, theta). Edge (i, j, z_ij) says: pose j seen from pose i is z_ij.


def wrap(a):
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def rot(t):
    c, s = np.cos(t), np.sin(t)
    return np.array([[c, -s], [s, c]])


def compose(a, b):
    p = a[:2] + rot(a[2]) @ b[:2]
    return np.array([p[0], p[1], wrap(a[2] + b[2])])


def relative(a, b):
    p = rot(a[2]).T @ (b[:2] - a[:2])
    return np.array([p[0], p[1], wrap(b[2] - a[2])])


def edge_error(xi, xj, z):
    return relative(z, relative(xi, xj))


def edge_jacobians(xi, xj, z):
    ri, rz = rot(xi[2]), rot(z[2])
    dri = np.array([[-np.sin(xi[2]), np.cos(xi[2])], [-np.cos(xi[2]), -np.sin(xi[2])]])
    dt = xj[:2] - xi[:2]
    A = np.zeros((3, 3))
    B = np.zeros((3, 3))
    A[:2, :2] = -rz.T @ ri.T
    A[:2, 2] = rz.T @ dri @ dt
    A[2, 2] = -1.0
    B[:2, :2] = rz.T @ ri.T
    B[2, 2] = 1.0
    return A, B


def chol_solve(H, rhs):
    L = np.linalg.cholesky(H)
    m = len(rhs)
    y = np.zeros(m)
    for k in range(m):
        y[k] = (rhs[k] - L[k, :k] @ y[:k]) / L[k, k]
    sol = np.zeros(m)
    for k in range(m - 1, -1, -1):
        sol[k] = (y[k] - L[k + 1:, k] @ sol[k + 1:]) / L[k, k]
    return sol


def cost(x, edges, omega):
    return sum(float(e @ omega @ e) for e in (edge_error(x[i], x[j], z) for i, j, z in edges))


def gauss_newton(x0, edges, omega, iters=10, anchor=True):
    x = x0.copy()
    n = len(x)
    history = [cost(x, edges, omega)]
    for _ in range(iters):
        H = np.zeros((3 * n, 3 * n))
        b = np.zeros(3 * n)
        for i, j, z in edges:
            e = edge_error(x[i], x[j], z)
            A, B = edge_jacobians(x[i], x[j], z)
            si, sj = slice(3 * i, 3 * i + 3), slice(3 * j, 3 * j + 3)
            H[si, si] += A.T @ omega @ A
            H[si, sj] += A.T @ omega @ B
            H[sj, si] += B.T @ omega @ A
            H[sj, sj] += B.T @ omega @ B
            b[si] += A.T @ omega @ e
            b[sj] += B.T @ omega @ e
        rank_free = np.linalg.matrix_rank(H)
        if anchor:
            H[:3, :3] += np.eye(3)
        dx = chol_solve(H, -b)
        x = x + dx.reshape(n, 3)
        x[:, 2] = wrap(x[:, 2])
        history.append(cost(x, edges, omega))
        if np.max(np.abs(dx)) < 1e-10:
            break
    return x, history, rank_free


def pos_rmse(x, truth):
    return float(np.sqrt(np.mean(np.sum((x[:, :2] - truth[:, :2]) ** 2, axis=1))))


# ground truth: a 5 m x 5 m square driven counter-clockwise, 1 m per step, 20 steps
moves = []
for side in range(4):
    for step in range(5):
        turn = np.pi / 2 if step == 4 else 0.0
        moves.append(np.array([1.0, 0.0, turn]))
truth = [np.zeros(3)]
for m in moves:
    truth.append(compose(truth[-1], m))
truth = np.array(truth)
n = len(truth)

rng = np.random.default_rng(16)
sig_t, sig_r = 0.05, 0.02
odom = [m + rng.normal(0.0, [sig_t, sig_t, sig_r]) for m in moves]
omega = np.diag([1 / sig_t**2, 1 / sig_t**2, 1 / sig_r**2])

dead = [truth[0].copy()]
for z in odom:
    dead.append(compose(dead[-1], z))
dead = np.array(dead)

print("== 1. dead reckoning (odometry only) ==")
print(f"poses: {n}, odometry noise sigma: {sig_t} m, {sig_r} rad")
print(f"true end pose: {np.round(truth[-1], 4) + 0.0}  (back at the start)")
print(f"dead-reckoned end pose: {np.round(dead[-1], 4)}")
print(f"end position error: {np.linalg.norm(dead[-1, :2] - truth[-1, :2]):.4f} m")
print(f"position RMSE over all poses: {pos_rmse(dead, truth):.4f} m")
err_dead = np.linalg.norm(dead[:, :2] - truth[:, :2], axis=1)
print(f"largest error: pose {int(np.argmax(err_dead))}, {err_dead.max():.4f} m")

# check analytic Jacobians against central differences
i, j, z = 3, 4, odom[3]
A, B = edge_jacobians(dead[i], dead[j], z)
num = np.zeros((3, 6))
h = 1e-6
for k in range(6):
    d = np.zeros(6)
    d[k] = h
    ep = edge_error(dead[i] + d[:3], dead[j] + d[3:], z)
    em = edge_error(dead[i] - d[:3], dead[j] - d[3:], z)
    num[:, k] = (ep - em) / (2 * h)
print(f"Jacobian check, max |analytic - numeric| < 1e-6: {np.max(np.abs(np.hstack([A, B]) - num)) < 1e-6}")

odom_edges = [(k, k + 1, odom[k]) for k in range(n - 1)]
x_o, hist_o, rank_o = gauss_newton(dead, odom_edges, omega)
print("\n== 2. optimise the odometry-only graph (a chain, no loop) ==")
print(f"initial and final cost below 1e-12: {hist_o[0] < 1e-12 and hist_o[-1] < 1e-12}")
print(f"max change from dead reckoning below 1e-9: {np.max(np.abs(x_o - dead)) < 1e-9}")
print(f"rank of H without anchor: {rank_o} of {3 * n} (3 gauge directions)")

z_loop = rng.normal(0.0, [sig_t, sig_t, sig_r])
loop_edges = odom_edges + [(n - 1, 0, z_loop)]
x_l, hist_l, rank_l = gauss_newton(dead, loop_edges, omega)
print("\n== 3. add one loop closure: pose 20 re-observes pose 0 ==")
print("Gauss-Newton cost per iteration: " + ", ".join(f"{c:.3f}" for c in hist_l))
print(f"rank of H without anchor: {rank_l} of {3 * n}")
print(f"end position error: {np.linalg.norm(x_l[-1, :2] - truth[-1, :2]):.4f} m")
print(f"position RMSE over all poses: {pos_rmse(x_l, truth):.4f} m")
k_worst = int(np.argmax(np.linalg.norm(x_l[:, :2] - truth[:, :2], axis=1)))
print(f"largest remaining error at pose {k_worst}: "
      f"{np.linalg.norm(x_l[k_worst, :2] - truth[k_worst, :2]):.4f} m")

z_false = np.zeros(3)
false_edges = loop_edges + [(10, 0, z_false)]
x_f, hist_f, _ = gauss_newton(dead, false_edges, omega, iters=30)
print("\n== 4. a false loop closure (perceptual aliasing): pose 10 claimed to equal pose 0 ==")
print(f"true distance pose 10 to pose 0: {np.linalg.norm(truth[10, :2] - truth[0, :2]):.4f} m")
print(f"cost: start {hist_f[0]:.1f}, after first step {hist_f[1]:.1f}, final {hist_f[-1]:.1f} "
      f"(vs {hist_l[-1]:.3f} with the correct graph)")
print(f"position RMSE over all poses: {pos_rmse(x_f, truth):.4f} m")
res = [float(edge_error(x_f[a], x_f[b], zz) @ omega @ edge_error(x_f[a], x_f[b], zz)) for a, b, zz in false_edges]
print(f"largest single-edge cost: edge {false_edges[int(np.argmax(res))][:2]} = {max(res):.1f}")
