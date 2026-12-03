import numpy as np

# Synthetic eye-in-hand IBVS simulation: a camera with 6-DOF velocity control
# looks at four points forming a 0.2 m square. No noise, no robot dynamics,
# perfect feature extraction; normalized image coordinates (intrinsics known).

SIDE = 0.2
P_WORLD = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float) * SIDE / 2
LAMBDA, DT, STEPS = 1.0, 0.05, 300


def skew(w):
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])


def rot(axis, angle):
    k = np.asarray(axis, float) / np.linalg.norm(axis)
    K = skew(k)
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def exp_twist(v, w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3), v.copy()
    K = skew(w / th)
    R = np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
    V = np.eye(3) + (1 - np.cos(th)) / th * K + (th - np.sin(th)) / th * K @ K
    return R, V @ v


def camera_points(R, t):
    return (P_WORLD - t) @ R


def features(Xc):
    return np.column_stack([Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]]).ravel()


def interaction(s, Z):
    rows = []
    for (x, y), z in zip(s.reshape(-1, 2), Z):
        rows.append([-1 / z, 0, x / z, x * y, -(1 + x * x), y])
        rows.append([0, -1 / z, y / z, 1 + y * y, -x * y, -x])
    return np.array(rows)


R_GOAL, T_GOAL = np.eye(3), np.array([0.0, 0.0, -0.5])
S_GOAL = features(camera_points(R_GOAL, T_GOAL))
Z_GOAL = camera_points(R_GOAL, T_GOAL)[:, 2]
L_GOAL = interaction(S_GOAL, Z_GOAL)


def rot_angle(R):
    return np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))


def servo(R, t, mode, zhat=None, steps=STEPS):
    R, t = R.copy(), t.copy()
    norms, zs, vmax, zmin = [], [t[2]], 0.0, np.inf
    for _ in range(steps):
        Xc = camera_points(R, t)
        zmin = min(zmin, Xc[:, 2].min())
        s = features(Xc)
        e = s - S_GOAL
        norms.append(np.linalg.norm(e))
        if mode == "current":
            Lhat = interaction(s, Xc[:, 2])
        elif mode == "desired":
            Lhat = L_GOAL
        elif mode == "mean":
            Lhat = 0.5 * (interaction(s, Xc[:, 2]) + L_GOAL)
        else:
            Lhat = interaction(s, np.full(4, zhat))
        vc = -LAMBDA * np.linalg.pinv(Lhat) @ e
        vmax = max(vmax, np.linalg.norm(vc[:3]))
        dR, dt = exp_twist(vc[:3] * DT, vc[3:] * DT)
        t = t + R @ dt
        R = R @ dR
        zs.append(t[2])
    pos_err = np.linalg.norm(t - T_GOAL) * 1000
    ang_err = rot_angle(R_GOAL.T @ R)
    return np.array(norms), np.array(zs), pos_err, ang_err, vmax, zmin


def first_below(norms, tol):
    idx = np.nonzero(norms < tol)[0]
    return int(idx[0]) if idx.size else -1


R0 = rot([1, 1, 0], np.radians(20)) @ rot([0, 0, 1], np.radians(30))
T0 = np.array([0.08, -0.05, -0.75])
print("1) Interaction matrix of one point at x=0.1, y=-0.2, Z=0.5")
print(np.round(interaction(np.array([0.1, -0.2]), [0.5]), 4))
print("   rank of stacked L at goal (4 points):", np.linalg.matrix_rank(L_GOAL))
print("   rank with 2 points:", np.linalg.matrix_rank(L_GOAL[:4]),
      "| with 3 points:", np.linalg.matrix_rank(L_GOAL[:6]))

print("\n2) Convergence from start pose (20 deg tilt, 30 deg about optical axis)")
print("   initial ||e|| = %.4f" % np.linalg.norm(features(camera_points(R0, T0)) - S_GOAL))
for mode in ["current", "desired", "mean"]:
    n, zs, pe, ae, vm, zm = servo(R0, T0, mode)
    print("   %-8s ||e|| at k=0,20,50,100: %.4f %.4f %.5f %.2e | steps to 1e-4: %3d"
          " | final pos err %.4f mm, rot err %.4f deg | max |v| %.3f m/s"
          % (mode, n[0], n[20], n[50], n[100], first_below(n, 1e-4), pe, ae, vm))
ratio = servo(R0, T0, "current")[0]
print("   'current' ratio ||e||(k=60)/||e||(k=40) = %.4f | (1-lambda*dt)^20 = %.4f"
      " | exp(-lambda*dt*20) = %.4f"
      % (ratio[60] / ratio[40], (1 - LAMBDA * DT) ** 20, np.exp(-LAMBDA * DT * 20)))

print("\n3) Constant depth guess Zhat for all points (true goal depth 0.5 m)")
for zhat in [0.1, 0.25, 0.5, 1.0, 2.5, 25.0]:
    n, zs, pe, ae, vm, zm = servo(R0, T0, "fixed", zhat)
    if pe > 1000:
        print("   Zhat=%5.2f: diverged (lambda*dt*Zhat/Z* = %.2f > 2)"
              % (zhat, LAMBDA * DT * zhat / 0.5))
        continue
    print("   Zhat=%5.2f: ||e|| at k=299 %.2e | steps to 1e-4: %3d | final pos err %.4f mm"
          % (zhat, n[-1], first_below(n, 1e-4), pe))
print("   local condition: eigenvalues of pinv(Lhat) @ L* at the goal")
for c in [0.2, 1.0, 5.0, 20.0, -1.0]:
    Lhat = interaction(S_GOAL, Z_GOAL * c)
    ev = np.linalg.eigvals(np.linalg.pinv(Lhat) @ L_GOAL).real
    print("   Zhat = %5.1f x Z*: min real eig %.4f, max real eig %.4f" % (c, ev.min(), ev.max()))

print("\n4) Pure rotation about the optical axis (start at goal position)")
for deg in [90, 170]:
    Rs = rot([0, 0, 1], np.radians(deg))
    for mode in ["current", "desired", "mean"]:
        n, zs, pe, ae, vm, zm = servo(Rs, T_GOAL, mode)
        print("   %3d deg %-8s camera z in [%.4f, %.4f] m (goal -0.5) | min point depth %.4f m"
              " | final rot err %.4f deg" % (deg, mode, zs.min(), zs.max(), zm, ae))
