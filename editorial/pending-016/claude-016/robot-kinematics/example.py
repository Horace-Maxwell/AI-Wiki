import numpy as np


def skew(w):
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])


def exp_screw(S, theta):
    w, v = np.asarray(S[:3], float), np.asarray(S[3:], float)
    T = np.eye(4)
    if np.linalg.norm(w) < 1e-12:
        T[:3, 3] = v * theta
        return T
    K = skew(w)
    T[:3, :3] = np.eye(3) + np.sin(theta) * K + (1 - np.cos(theta)) * K @ K
    G = np.eye(3) * theta + (1 - np.cos(theta)) * K + (theta - np.sin(theta)) * K @ K
    T[:3, 3] = G @ v
    return T


def adjoint(T):
    R, p = T[:3, :3], T[:3, 3]
    A = np.zeros((6, 6))
    A[:3, :3] = R
    A[3:, 3:] = R
    A[3:, :3] = skew(p) @ R
    return A


def inv_T(T):
    R, p = T[:3, :3], T[:3, 3]
    Ti = np.eye(4)
    Ti[:3, :3] = R.T
    Ti[:3, 3] = -R.T @ p
    return Ti


def fk_space(M, S_list, thetas):
    T = np.eye(4)
    for S, th in zip(S_list, thetas):
        T = T @ exp_screw(S, th)
    return T @ M


def fk_body(M, B_list, thetas):
    T = M.copy()
    for B, th in zip(B_list, thetas):
        T = T @ exp_screw(B, th)
    return T


def rot_x(a):
    T = np.eye(4)
    c, s = np.cos(a), np.sin(a)
    T[1:3, 1:3] = [[c, -s], [s, c]]
    return T


def rot_z(a):
    T = np.eye(4)
    c, s = np.cos(a), np.sin(a)
    T[:2, :2] = [[c, -s], [s, c]]
    return T


def trans(x, y, z):
    T = np.eye(4)
    T[:3, 3] = [x, y, z]
    return T


def dh_link(alpha_prev, a_prev, d, phi):
    return rot_x(alpha_prev) @ trans(a_prev, 0, 0) @ trans(0, 0, d) @ rot_z(phi)


def screw_revolute(w, q):
    w = np.asarray(w, float)
    return np.concatenate([w, -np.cross(w, q)])


def ok(err, tol=1e-12):
    return "ok" if err < tol else f"FAIL ({err:.1e})"


def fmt(v, d=4):
    return "[" + ", ".join(f"{x + 0.0:+.{d}f}" for x in np.ravel(v)) + "]"


L1, L2, L3 = 1.0, 0.8, 0.5
th = np.radians([30.0, 45.0, -60.0])

print("1. Planar 3R arm, L = (1.0, 0.8, 0.5), theta = (30, 45, -60) deg")
x = L1*np.cos(th[0]) + L2*np.cos(th[0]+th[1]) + L3*np.cos(th.sum())
y = L1*np.sin(th[0]) + L2*np.sin(th[0]+th[1]) + L3*np.sin(th.sum())
print(f"   trigonometry: x = {x:.4f}, y = {y:.4f}, phi = {np.degrees(th.sum()):.1f} deg")

T_chain = rot_z(th[0]) @ trans(L1, 0, 0) @ rot_z(th[1]) @ trans(L2, 0, 0) @ rot_z(th[2]) @ trans(L3, 0, 0)
M = trans(L1 + L2 + L3, 0, 0)
S_list = [screw_revolute([0, 0, 1], [0, 0, 0]),
          screw_revolute([0, 0, 1], [L1, 0, 0]),
          screw_revolute([0, 0, 1], [L1 + L2, 0, 0])]
print("   space screw axes S_i = (w, v):")
for i, S in enumerate(S_list, 1):
    print(f"     S{i} = {fmt(S, 2)}")
T_space = fk_space(M, S_list, th)
B_list = [np.linalg.solve(adjoint(M), S) for S in S_list]
print("   body screw axes B_i = Ad(M^-1) S_i:")
for i, B in enumerate(B_list, 1):
    print(f"     B{i} = {fmt(B, 2)}")
T_body = fk_body(M, B_list, th)
print("   T(theta) from PoE space form:")
for row in T_space[:3]:
    print("     ", fmt(row))
print(f"   link-frame product = PoE space: {ok(np.abs(T_chain - T_space).max())}")
print(f"   PoE body = PoE space:           {ok(np.abs(T_body - T_space).max())}")
print(f"   trig (x, y) = T[0:2, 3]:        {ok(abs(x - T_space[0, 3]) + abs(y - T_space[1, 3]))}")

print("2. The order of the exponentials matters")
T_rev = exp_screw(S_list[2], th[2]) @ exp_screw(S_list[1], th[1]) @ exp_screw(S_list[0], th[0]) @ M
print(f"   reversed product tip: ({T_rev[0, 3]:.4f}, {T_rev[1, 3]:.4f}) vs correct ({T_space[0, 3]:.4f}, {T_space[1, 3]:.4f})")

print("3. Many joint vectors, one end-effector position (2R arm, L = 1.0, 0.8)")
t1, t2 = np.radians([30.0, 45.0])
px = L1*np.cos(t1) + L2*np.cos(t1+t2)
py = L1*np.sin(t1) + L2*np.sin(t1+t2)
gamma = np.arctan2(L2*np.sin(t2), L1 + L2*np.cos(t2))
t1b, t2b = np.arctan2(py, px) + gamma, -t2
qx = L1*np.cos(t1b) + L2*np.cos(t1b+t2b)
qy = L1*np.sin(t1b) + L2*np.sin(t1b+t2b)
print(f"   (30.0, 45.0) deg -> ({px:.4f}, {py:.4f}); ({np.degrees(t1b):.4f}, {np.degrees(t2b):.1f}) deg -> ({qx:.4f}, {qy:.4f})")
print(f"   reachable radius range: [{abs(L1 - L2):.1f}, {L1 + L2:.1f}]")

print("4. Spatial 3R chain (Lynch & Park Example 4.1 / C.1), L1 = 1.0, L2 = 0.8")
M3 = np.array([[0, 0, 1, L1], [0, 1, 0, 0], [-1, 0, 0, -L2], [0, 0, 0, 1]], float)
S3 = [np.array([0, 0, 1, 0, 0, 0], float),
      np.array([0, -1, 0, 0, 0, -L1], float),
      np.array([1, 0, 0, 0, -L2, 0], float)]
T_dh_zero = dh_link(0, 0, 0, 0) @ dh_link(np.pi/2, L1, 0, -np.pi/2) @ dh_link(-np.pi/2, L2, 0, 0)
print(f"   DH chain at theta = 0 equals M: {ok(np.abs(T_dh_zero - M3).max())}")
rng = np.random.default_rng(16)
worst = 0.0
for _ in range(1000):
    q = rng.uniform(-np.pi, np.pi, 3)
    T_poe = fk_space(M3, S3, q)
    T_dh = dh_link(0, 0, 0, q[0]) @ dh_link(np.pi/2, L1, 0, q[1] - np.pi/2) @ dh_link(-np.pi/2, L2, 0, q[2])
    worst = max(worst, np.abs(T_poe - T_dh).max())
print(f"   PoE vs DH over 1000 random joint vectors: max entry difference {ok(worst)}")
S3_wrong = [S3[0], S3[1], np.array([1, 0, 0, 0, +L2, 0], float)]
q = np.radians([20.0, 30.0, 40.0])
T_dh = dh_link(0, 0, 0, q[0]) @ dh_link(np.pi/2, L1, 0, q[1] - np.pi/2) @ dh_link(-np.pi/2, L2, 0, q[2])
err = np.abs(fk_space(M3, S3_wrong, q) - T_dh).max()
print(f"   with v3 = (0, +L2, 0) instead of (0, -L2, 0): max entry difference {err:.4f} at (20, 30, 40) deg")
print("   parameter count, n = 3: DH structure 3n =", 3*3, "| PoE screws 6n =", 6*3, "+ M (6 dof)")

print("5. DH parameters are ill-conditioned near parallel axes; screw axes are not")


def common_normal(p1, u1, p2, u2):
    u1, u2 = u1/np.linalg.norm(u1), u2/np.linalg.norm(u2)
    n = np.cross(u1, u2)
    if np.linalg.norm(n) < 1e-12:
        return np.linalg.norm(np.cross(p2 - p1, u1)), None
    w0 = p1 - p2
    a, b, c = u1 @ u1, u1 @ u2, u2 @ u2
    d, e = u1 @ w0, u2 @ w0
    den = a*c - b*b
    s = (b*e - c*d) / den
    t = (a*e - b*d) / den
    return np.linalg.norm((p1 + s*u1) - (p2 + t*u2)), s


p1, u1 = np.zeros(3), np.array([0.0, 0.0, 1.0])
p2 = np.array([1.0, 0.0, 0.0])
for label, u2 in [("exactly parallel", np.array([0.0, 0.0, 1.0])),
                  ("tilt 1e-3 toward x", np.array([1e-3, 0.0, 1.0])),
                  ("tilt 1e-3 toward y", np.array([0.0, 1e-3, 1.0]))]:
    length, foot = common_normal(p1, u1, p2, u2)
    w2 = u2 / np.linalg.norm(u2)
    S2 = screw_revolute(w2, p2)
    dS = np.abs(S2 - screw_revolute(u1, p2)).max()
    foot_txt = "undefined (any height)" if foot is None else f"{foot:+.1f}"
    print(f"   {label:18s}: link length a = {length:.4f}, normal foot on axis 1 at z = {foot_txt}, screw change {dS:.4f}")
