import numpy as np

np.set_printoptions(precision=4, suppress=True)

M1, M2, L1, L2, G = 1.0, 1.0, 1.0, 1.0, 9.81


def mass_matrix(q):
    c2 = np.cos(q[1])
    m11 = M1 * L1**2 + M2 * (L1**2 + 2 * L1 * L2 * c2 + L2**2)
    m12 = M2 * (L1 * L2 * c2 + L2**2)
    return np.array([[m11, m12], [m12, M2 * L2**2]])


def coriolis(q, qd):
    s2 = np.sin(q[1])
    return np.array([-M2 * L1 * L2 * s2 * (2 * qd[0] * qd[1] + qd[1]**2),
                     M2 * L1 * L2 * qd[0]**2 * s2])


def gravity(q):
    c1, c12 = np.cos(q[0]), np.cos(q[0] + q[1])
    return np.array([(M1 + M2) * L1 * G * c1 + M2 * G * L2 * c12, M2 * G * L2 * c12])


def tau_closed_form(q, qd, qdd):
    return mass_matrix(q) @ qdd + coriolis(q, qd) + gravity(q)


def tau_newton(q, qd, qdd):
    t1, t12 = q[0], q[0] + q[1]
    w1, w12 = qd[0], qd[0] + qd[1]
    a1, a12 = qdd[0], qdd[0] + qdd[1]
    p1 = L1 * np.array([np.cos(t1), np.sin(t1)])
    p2 = p1 + L2 * np.array([np.cos(t12), np.sin(t12)])
    acc1 = L1 * (a1 * np.array([-np.sin(t1), np.cos(t1)]) - w1**2 * np.array([np.cos(t1), np.sin(t1)]))
    acc2 = acc1 + L2 * (a12 * np.array([-np.sin(t12), np.cos(t12)])
                        - w12**2 * np.array([np.cos(t12), np.sin(t12)]))
    g = np.array([0.0, -G])
    f1 = M1 * (acc1 - g)
    f2 = M2 * (acc2 - g)

    def cross(r, f):
        return r[0] * f[1] - r[1] * f[0]

    tau1 = cross(p1, f1) + cross(p2, f2)
    tau2 = cross(p2 - p1, f2)
    return np.array([tau1, tau2])


def potential(q):
    y1 = L1 * np.sin(q[0])
    y2 = y1 + L2 * np.sin(q[0] + q[1])
    return M1 * G * y1 + M2 * G * y2


def tau_christoffel(q, qd, qdd, h=1e-6):
    n = len(q)
    dM = np.zeros((n, n, n))
    for k in range(n):
        e = np.zeros(n)
        e[k] = h
        dM[:, :, k] = (mass_matrix(q + e) - mass_matrix(q - e)) / (2 * h)
    gamma = np.zeros((n, n, n))
    for i in range(n):
        for j in range(n):
            for k in range(n):
                gamma[i, j, k] = 0.5 * (dM[i, j, k] + dM[i, k, j] - dM[j, k, i])
    dP = np.array([(potential(q + h * np.eye(n)[i]) - potential(q - h * np.eye(n)[i])) / (2 * h)
                   for i in range(n)])
    return mass_matrix(q) @ qdd + np.einsum("ijk,j,k->i", gamma, qd, qd) + dP


def energy(q, qd):
    return 0.5 * qd @ mass_matrix(q) @ qd + potential(q)


def forward_dynamics(q, qd, tau):
    return np.linalg.solve(mass_matrix(q), tau - coriolis(q, qd) - gravity(q))


print("1) Mass matrix checks (L1 = L2 = m1 = m2 = 1)")
print("  M(0, 90 deg)  =", mass_matrix(np.radians([0.0, 90.0])).ravel())
print("  M(0, 150 deg) =", mass_matrix(np.radians([0.0, 150.0])).ravel())
print("  eigenvalues of M(0, 90 deg) =", np.linalg.eigvalsh(mass_matrix(np.radians([0.0, 90.0]))))

print("\n2) Three derivations of inverse dynamics on 1000 random states")
rng = np.random.default_rng(0)
d_ne, d_ch = 0.0, 0.0
for _ in range(1000):
    q, qd, qdd = rng.uniform(-np.pi, np.pi, 2), rng.uniform(-3, 3, 2), rng.uniform(-5, 5, 2)
    ref = tau_closed_form(q, qd, qdd)
    d_ne = max(d_ne, np.max(np.abs(tau_newton(q, qd, qdd) - ref)))
    d_ch = max(d_ch, np.max(np.abs(tau_christoffel(q, qd, qdd) - ref)))
print(f"  max |closed form - point-mass Newton| = {d_ne:.1e} N m")
print(f"  max |closed form - Christoffel from M| = {d_ch:.1e} N m")

print("\n3) Static gravity torque and the column-by-column mass matrix")
q = np.radians([0.0, 90.0])
print("  gravity torque at (0, 90 deg) =", gravity(q))
print("  tau at (0, 90 deg), qd = 0, qdd = 0 =", tau_newton(q, np.zeros(2), np.zeros(2)))
q = np.array([0.4, -1.1])
cols = [tau_newton(q, np.zeros(2), np.eye(2)[i]) - tau_newton(q, np.zeros(2), np.zeros(2)) for i in range(2)]
print(f"  max |M from ID calls - M closed form| = {np.max(np.abs(np.array(cols).T - mass_matrix(q))):.1e}")

print("\n4) Skew symmetry of dM/dt - 2C at a random state")
q, qd = np.array([0.7, -0.4]), np.array([1.3, -2.1])
s2, c2 = np.sin(q[1]), np.cos(q[1])
Mdot = np.array([[-2 * M2 * L1 * L2 * s2 * qd[1], -M2 * L1 * L2 * s2 * qd[1]],
                 [-M2 * L1 * L2 * s2 * qd[1], 0.0]])
hh = -M2 * L1 * L2 * s2
C = np.array([[hh * qd[1], hh * (qd[0] + qd[1])], [-hh * qd[0], 0.0]])
S = Mdot - 2 * C
print(f"  |C qd - c(q, qd)| = {np.max(np.abs(C @ qd - coriolis(q, qd))):.1e}")
print("  dM/dt - 2C =", S.ravel(), f" |S + S^T| = {np.max(np.abs(S + S.T)):.1e}")

print("\n5) Passive motion (tau = 0) from (0.5, 0.0) at rest for 5 s: max |E(t) - E0|")
q0, qd0 = np.array([0.5, 0.0]), np.zeros(2)
E0 = energy(q0, qd0)


def f(x):
    return np.concatenate([x[2:], forward_dynamics(x[:2], x[2:], np.zeros(2))])


for dt in [1e-2, 1e-3]:
    n = int(round(5.0 / dt))
    drift = {"explicit Euler": 0.0, "semi-implicit Euler": 0.0, "RK4": 0.0}
    q, qd = q0.copy(), qd0.copy()
    for _ in range(n):
        q, qd = q + dt * qd, qd + dt * forward_dynamics(q, qd, np.zeros(2))
        drift["explicit Euler"] = max(drift["explicit Euler"], abs(energy(q, qd) - E0))
    q, qd = q0.copy(), qd0.copy()
    for _ in range(n):
        qd = qd + dt * forward_dynamics(q, qd, np.zeros(2))
        q = q + dt * qd
        drift["semi-implicit Euler"] = max(drift["semi-implicit Euler"], abs(energy(q, qd) - E0))
    x = np.concatenate([q0, qd0])
    for _ in range(n):
        k1 = f(x)
        k2 = f(x + 0.5 * dt * k1)
        k3 = f(x + 0.5 * dt * k2)
        k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        drift["RK4"] = max(drift["RK4"], abs(energy(x[:2], x[2:]) - E0))
    print(f"  dt = {dt:g}: " + ", ".join(f"{k} {v:.1e} J" for k, v in drift.items()))
print(f"  initial energy E0 = {E0:.4f} J")

print("\n6) What the energy test can and cannot catch (RK4, dt = 0.001, 5 s)")


def rk4_drift(accel, energy_fn, dt=1e-3, T=5.0):
    x = np.array([0.5, 0.0, 0.0, 0.0])
    e0 = energy_fn(x[:2], x[2:])
    worst = 0.0
    g = lambda s: np.concatenate([s[2:], accel(s[:2], s[2:])])
    for _ in range(int(round(T / dt))):
        k1 = g(x)
        k2 = g(x + 0.5 * dt * k1)
        k3 = g(x + 0.5 * dt * k2)
        k4 = g(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        worst = max(worst, abs(energy_fn(x[:2], x[2:]) - e0))
    return worst


doubled = lambda q, qd: np.linalg.solve(mass_matrix(q), -2 * coriolis(q, qd) - gravity(q))
flipped = lambda q, qd: np.linalg.solve(mass_matrix(q), -coriolis(q, qd) + gravity(q))
flipped_energy = lambda q, qd: 0.5 * qd @ mass_matrix(q) @ qd - potential(q)
print(f"  Coriolis vector doubled (bug):            max |dE| = {rk4_drift(doubled, energy):.2e} J")
print(f"  gravity sign flipped in model and energy: max |dE| = {rk4_drift(flipped, flipped_energy):.2e} J")
print("  c(q, qd) at q = (0, 90 deg), qd = (1, 0):", coriolis(np.radians([0.0, 90.0]), np.array([1.0, 0.0])))
print("  gravity torque at q = (0, 0):", gravity(np.zeros(2)))
