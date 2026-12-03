import numpy as np


def skew(w):
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])


def rot_axis_angle(axis, theta):
    w = np.asarray(axis, dtype=float)
    w = w / np.linalg.norm(w)
    K = skew(w)
    return np.eye(3) + np.sin(theta) * K + (1.0 - np.cos(theta)) * (K @ K)


def log_rot(R):
    tr = np.trace(R)
    if np.allclose(R, np.eye(3)):
        return None, 0.0
    if abs(tr + 1.0) < 1e-9:
        if R[2, 2] > -1.0 + 1e-9:
            w = np.array([R[0, 2], R[1, 2], 1.0 + R[2, 2]]) / np.sqrt(2.0 * (1.0 + R[2, 2]))
        elif R[1, 1] > -1.0 + 1e-9:
            w = np.array([R[0, 1], 1.0 + R[1, 1], R[2, 1]]) / np.sqrt(2.0 * (1.0 + R[1, 1]))
        else:
            w = np.array([1.0 + R[0, 0], R[1, 0], R[2, 0]]) / np.sqrt(2.0 * (1.0 + R[0, 0]))
        return w, np.pi
    theta = np.arccos(np.clip((tr - 1.0) / 2.0, -1.0, 1.0))
    W = (R - R.T) / (2.0 * np.sin(theta))
    return np.array([W[2, 1], W[0, 2], W[1, 0]]), theta


def make_T(R, p):
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = p
    return T


def inv_T(T):
    R, p = T[:3, :3], T[:3, 3]
    return make_T(R.T, -R.T @ p)


def apply_T(T, x):
    return T[:3, :3] @ x + T[:3, 3]


def rot_to_quat(R):
    q0 = 0.5 * np.sqrt(1.0 + np.trace(R))
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (4.0 * q0)
    return np.concatenate([[q0], v])


def quat_to_rot(q):
    q0, q1, q2, q3 = q
    return np.array([
        [q0*q0 + q1*q1 - q2*q2 - q3*q3, 2*(q1*q2 - q0*q3), 2*(q0*q2 + q1*q3)],
        [2*(q0*q3 + q1*q2), q0*q0 - q1*q1 + q2*q2 - q3*q3, 2*(q2*q3 - q0*q1)],
        [2*(q1*q3 - q0*q2), 2*(q0*q1 + q2*q3), q0*q0 - q1*q1 - q2*q2 + q3*q3],
    ])


def quat_mul(q, p):
    q0, qv = q[0], q[1:]
    p0, pv = p[0], p[1:]
    return np.concatenate([[q0*p0 - qv @ pv], q0*pv + p0*qv + np.cross(qv, pv)])


def rz(a):
    return rot_axis_angle([0, 0, 1], a)


def ry(a):
    return rot_axis_angle([0, 1, 0], a)


def rx(a):
    return rot_axis_angle([1, 0, 0], a)


def zyx(a, b, c):
    return rz(a) @ ry(b) @ rx(c)


def ok(err, tol=1e-12):
    return "ok" if err < tol else f"FAIL ({err:.1e})"


def fmt(v, d=3):
    return "[" + ", ".join(f"{x:+.{d}f}" for x in np.ravel(v)) + "]"


print("1. Rodrigues formula (axis (0, sqrt3/2, 1/2), angle 30 deg)")
R = rot_axis_angle([0.0, np.sqrt(3) / 2, 0.5], np.radians(30))
for row in R:
    print("   ", fmt(row, 4))
print(f"   R^T R = I: {ok(np.abs(R.T @ R - np.eye(3)).max())}, det R = {np.linalg.det(R):.6f}")
w, th = log_rot(R)
print(f"   log: axis {fmt(w)}, angle {np.degrees(th):.3f} deg, exp. coords {fmt(w * th)}")

print("2. Order matters: Rz(90) Rx(90) vs Rx(90) Rz(90) applied to e_x")
ex = np.array([1.0, 0.0, 0.0])
print("   Rz Rx e_x =", fmt(rz(np.pi/2) @ rx(np.pi/2) @ ex, 1))
print("   Rx Rz e_x =", fmt(rx(np.pi/2) @ rz(np.pi/2) @ ex, 1))

print("3. Homogeneous transforms: compose, invert, preserve distances")
T_ab = make_T(rz(np.pi/2), [1.0, 0.0, 0.0])
T_bc = make_T(rx(np.pi/2), [0.0, 2.0, 0.0])
T_ac = T_ab @ T_bc
p_c = np.array([1.0, 1.0, 1.0])
print("   p in {c}:", fmt(p_c, 1), "-> p in {a}:", fmt(apply_T(T_ac, p_c), 1))
print("   step by step  T_ab(T_bc p):", fmt(apply_T(T_ab, apply_T(T_bc, p_c)), 1))
print(f"   T_ac inv(T_ac) = I: {ok(np.abs(T_ac @ inv_T(T_ac) - np.eye(4)).max())}")
print("   T_ab T_bc origin:", fmt(T_ac[:3, 3], 1), " T_bc T_ab origin:", fmt((T_bc @ T_ab)[:3, 3], 1))
x, y = np.array([0.3, -1.2, 2.0]), np.array([1.5, 0.4, -0.7])
d0 = np.linalg.norm(x - y)
d1 = np.linalg.norm(apply_T(T_ac, x) - apply_T(T_ac, y))
print(f"   |x-y| = {d0:.6f}, |Tx-Ty| = {d1:.6f}")

print("4. Fixed-frame vs body-frame rotation of the same R_sb")
R_sb = rx(np.pi/2)
Rop = rz(np.pi/2)
print("   R R_sb  (about fixed z) x-axis of {b}:", fmt((Rop @ R_sb)[:, 0], 1))
print("   R_sb R  (about body z)  x-axis of {b}:", fmt((R_sb @ Rop)[:, 0], 1))

print("5. Unit quaternions: R -> q -> R, q and -q, composition")
q = rot_to_quat(R)
print("   q =", fmt(q, 4), f"|q| = {np.linalg.norm(q):.6f}")
print(f"   R(q) = R: {ok(np.abs(quat_to_rot(q) - R).max())}, R(-q) = R: {ok(np.abs(quat_to_rot(-q) - R).max())}")
R2 = rot_axis_angle([1.0, -2.0, 2.0], 1.1)
q2 = rot_to_quat(R2)
print(f"   R(q * q2) = R R2: {ok(np.abs(quat_to_rot(quat_mul(q, q2)) - R @ R2).max())}")
print(f"   2*acos(q0) = {np.degrees(2*np.arccos(q[0])):.3f} deg")

print("6. Angle pi: the axis sign is ambiguous")
Rpi = rot_axis_angle([1.0, 1.0, 0.0], np.pi)
w, th = log_rot(Rpi)
print("   log axis", fmt(w, 4), f"angle {np.degrees(th):.1f} deg;",
      f"exp(+w pi) = exp(-w pi): {ok(np.abs(rot_axis_angle(w, np.pi) - rot_axis_angle(-w, np.pi)).max())}")

print("7. Gimbal lock in ZYX Euler angles")
A = zyx(np.radians(30), np.radians(90), np.radians(10))
B = zyx(np.radians(50), np.radians(90), np.radians(30))
print(f"   R(30,90,10) = R(50,90,30): {ok(np.abs(A - B).max())}")


def euler_jacobian_rank(a, b, c, h=1e-6):
    base = np.array([a, b, c])
    cols = []
    for k in range(3):
        e = np.zeros(3)
        e[k] = h
        dR = (zyx(*(base + e)) - zyx(*(base - e))) / (2 * h)
        W = dR @ zyx(*base).T
        cols.append([W[2, 1], W[0, 2], W[1, 0]])
    J = np.array(cols).T
    return np.linalg.matrix_rank(J, tol=1e-6), np.linalg.svd(J, compute_uv=False)


for beta in [0.0, 60.0, 89.0, 90.0]:
    r, s = euler_jacobian_rank(np.radians(30), np.radians(beta), np.radians(10))
    print(f"   beta = {beta:4.1f} deg: rank {r}, singular values {fmt(s, 4)}")
