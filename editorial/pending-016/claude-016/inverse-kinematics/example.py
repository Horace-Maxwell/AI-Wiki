import numpy as np

np.set_printoptions(precision=4, suppress=True)


def fk(theta, lengths):
    a = np.cumsum(theta)
    return np.array([np.sum(lengths * np.cos(a)), np.sum(lengths * np.sin(a))])


def jacobian(theta, lengths):
    a = np.cumsum(theta)
    n = len(theta)
    J = np.zeros((2, n))
    for j in range(n):
        J[0, j] = -np.sum(lengths[j:] * np.sin(a[j:]))
        J[1, j] = np.sum(lengths[j:] * np.cos(a[j:]))
    return J


def analytic_2r(x, y, l1, l2):
    r2 = x * x + y * y
    if r2 > (l1 + l2) ** 2 + 1e-12 or r2 < (l1 - l2) ** 2 - 1e-12:
        return []
    beta = np.arccos(np.clip((l1 * l1 + l2 * l2 - r2) / (2 * l1 * l2), -1, 1))
    alpha = np.arccos(np.clip((r2 + l1 * l1 - l2 * l2) / (2 * l1 * np.sqrt(r2)), -1, 1))
    gamma = np.arctan2(y, x)
    sols = [(gamma - alpha, np.pi - beta), (gamma + alpha, beta - np.pi)]
    unique = []
    for s in sols:
        if not any(np.allclose(s, u, atol=1e-9) for u in unique):
            unique.append(s)
    return unique


def step(J, e, lam):
    if lam == 0.0:
        return np.linalg.pinv(J) @ e
    return J.T @ np.linalg.solve(J @ J.T + lam ** 2 * np.eye(J.shape[0]), e)


def solve(theta0, target, lengths, lam, iters=200, tol=1e-8):
    theta = np.array(theta0, dtype=float)
    steps = []
    for k in range(iters):
        e = target - fk(theta, lengths)
        if np.linalg.norm(e) < tol:
            return theta, k, steps
        d = step(jacobian(theta, lengths), e, lam)
        theta = theta + d
        steps.append(np.linalg.norm(d))
    return theta, iters, steps


L2R = np.array([1.0, 1.0])

print("1) Analytic 2R IK (L1 = L2 = 1)")
for tgt in [(0.366, 1.366), (2.0, 0.0), (2.5, 0.5)]:
    sols = analytic_2r(tgt[0], tgt[1], 1.0, 1.0)
    print(f"  target {tgt}: {len(sols)} solution(s)")
    for s in sols:
        err = np.linalg.norm(fk(np.array(s), L2R) - np.array(tgt))
        print(f"    theta (deg) = {np.degrees(s)}, fk error = {err:.1e}")

print("\n2) Newton-Raphson / DLS on a reachable target, start (0, 30 deg)")
tgt = np.array([0.366, 1.366])
th0 = np.radians([0.0, 30.0])
theta = th0.copy()
for k in range(4):
    e = tgt - fk(theta, L2R)
    print(f"  iter {k}: theta (deg) = {np.degrees(theta)}, |e| = {np.linalg.norm(e):.2e}")
    theta = theta + step(jacobian(theta, L2R), e, 0.0)
for lam in [0.0, 0.1, 0.5]:
    th, k, _ = solve(th0, tgt, L2R, lam)
    print(f"  lambda = {lam}: {k} iterations to |e| < 1e-8, theta (deg) = {np.degrees(th)}")

print("\n3) One step near the straight-arm singularity, theta = (0, 0.05 rad)")
th = np.array([0.0, 0.05])
J = jacobian(th, L2R)
U, S, Vt = np.linalg.svd(J)
print(f"  singular values = {S}, condition number = {S[0] / S[1]:.1f}")
e = 0.01 * U[:, 1]
for lam in [0.0, 0.1]:
    d = step(J, e, lam)
    moved = fk(th + d, L2R) - fk(th, L2R)
    print(f"  lambda = {lam}: |dtheta| = {np.linalg.norm(d):.4f} rad, "
          f"requested |dx| = 0.0100, actual |dx| = {np.linalg.norm(moved):.4f}, "
          f"miss = {np.linalg.norm(moved - e):.4f}")
for lam in [0.0, 0.1]:
    gains = [1 / s if lam == 0 else s / (s * s + lam * lam) for s in S]
    print(f"  lambda = {lam}: per-direction gains = {np.array(gains)}")

print("\n4) Unreachable target (2.5, 0.5), start (0.3, 0.5 rad), 200 iterations")
tgt = np.array([2.5, 0.5])
print(f"  best possible error = {np.linalg.norm(tgt) - 2.0:.4f}")
for lam in [0.0, 0.1, 0.3, 0.5, 1.0]:
    th, k, steps = solve([0.3, 0.5], tgt, L2R, lam)
    err = np.linalg.norm(tgt - fk(th, L2R))
    print(f"  lambda = {lam}: final error = {err:.4f}, "
          f"largest |dtheta| in last 50 steps = {max(steps[-50:]):.3g}")

print("\n5) Redundant 3R arm (L = 1, 1, 1), target (1.5, 1.0)")
L3R = np.array([1.0, 1.0, 1.0])
tgt = np.array([1.5, 1.0])
for th0 in ([0.1, 0.5, 0.5], [1.5, -1.0, -0.5]):
    th, k, _ = solve(th0, tgt, L3R, 0.0)
    print(f"  start {th0}: {k} iterations, theta (rad) = {th}, "
          f"fk error = {np.linalg.norm(fk(th, L3R) - tgt):.1e}")
J = jacobian(th, L3R)
P = np.eye(3) - np.linalg.pinv(J) @ J
phi = np.array([1.0, -2.0, 0.5])
print(f"  null-space projection: |J (I - J+J) phi| = {np.linalg.norm(J @ P @ phi):.1e}, "
      f"rank of (I - J+J) = {np.linalg.matrix_rank(P)}")
