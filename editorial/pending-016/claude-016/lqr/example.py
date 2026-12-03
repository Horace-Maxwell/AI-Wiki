# Synthetic, deterministic LQR study (numpy only, no SciPy).
import numpy as np

np.set_printoptions(precision=4, suppress=True)


def care(A, B, Q, R):
    """Continuous algebraic Riccati equation via the stable invariant
    subspace of the Hamiltonian matrix."""
    n = A.shape[0]
    Ri = np.linalg.inv(R)
    H = np.block([[A, -B @ Ri @ B.T], [-Q, -A.T]])
    w, V = np.linalg.eig(H)
    Vs = V[:, w.real < 0]
    S = np.real(Vs[n:, :] @ np.linalg.inv(Vs[:n, :]))
    S = 0.5 * (S + S.T)
    K = Ri @ B.T @ S
    return K, S


def care_residual(A, B, Q, R, S):
    M = A.T @ S + S @ A - S @ B @ np.linalg.solve(R, B.T) @ S + Q
    return np.abs(M).max()


def riccati_step(A, B, Q, R, S):
    K = np.linalg.solve(R + B.T @ S @ B, B.T @ S @ A)
    S_prev = Q + A.T @ S @ A - A.T @ S @ B @ K
    return 0.5 * (S_prev + S_prev.T), K


A = np.array([[0.0, 1.0], [0.0, 0.0]])
B = np.array([[0.0], [1.0]])

print("A. Continuous-time double integrator, Q = I, R = 1")
K, S = care(A, B, np.eye(2), np.eye(1))
print("   K =", K.ravel(), " (analytic [1, sqrt(3)] =", np.array([1, np.sqrt(3)]), ")")
print("   S =", S.ravel(), " residual =", f"{care_residual(A, B, np.eye(2), np.eye(1), S):.1e}")
print("   closed-loop eigenvalues:", np.linalg.eigvals(A - B @ K))
for q in (1.0, 4.0):
    Qx = np.diag([q * q, 0.0])
    K, S = care(A, B, Qx, np.eye(1))
    lam = np.linalg.eigvals(A - B @ K)
    wn = abs(lam[0])
    zeta = -lam[0].real / wn
    print(f"   Qx = diag({q*q:g}, 0): K = {K.ravel()}, wn = {wn:.4f}, zeta = {zeta:.4f}")

print()
print("B. Effect of the input weight R (Q = I), x0 = (1, 0), Euler dt = 1e-3, 20 s")
dt = 1e-3
steps = 20000
w = np.logspace(-3, 3, 4001)
for r in (0.01, 1.0, 100.0):
    R = np.array([[r]])
    K, S = care(A, B, np.eye(2), R)
    x = np.array([1.0, 0.0])
    peak_u, xcost, ucost, t_in = 0.0, 0.0, 0.0, 0.0
    for k in range(steps):
        u = -(K @ x)[0]
        peak_u = max(peak_u, abs(u))
        xcost += (x @ x) * dt
        ucost += r * u * u * dt
        if abs(x[0]) >= 0.02:
            t_in = (k + 1) * dt
        x = x + dt * (A @ x + B[:, 0] * u)
    ret = min(abs(1 + (K @ np.linalg.solve(1j * wi * np.eye(2) - A, B))[0, 0]) for wi in w)
    lam = np.linalg.eigvals(A - B @ K)
    print(f"   R = {r:>6g}: K = {K.ravel()}, eig = {np.round(lam, 3)}")
    print(f"              peak|u| = {peak_u:.3f}, |q|<0.02 after {t_in:.2f} s, "
          f"state cost {xcost:.3f}, input cost {ucost:.3f}, total {xcost+ucost:.3f}, "
          f"x0'Sx0 = {S[0,0]:.3f}, min|1+L(jw)| = {ret:.4f}")

print()
print("C. Discrete time (exact ZOH, h = 0.1), Q = I, R = 1, S[N] = 0")
h = 0.1
Ad = np.array([[1.0, h], [0.0, 1.0]])
Bd = np.array([[h * h / 2], [h]])
Q, R = np.eye(2), np.eye(1)
S = np.zeros((2, 2))
gains = {}
for N in range(1, 501):
    S, K = riccati_step(Ad, Bd, Q, R, S)
    gains[N] = (K.copy(), S.copy())
S_inf, K_inf = gains[500][1], gains[500][0]
dare = Q + Ad.T @ S_inf @ Ad - Ad.T @ S_inf @ Bd @ np.linalg.solve(R + Bd.T @ S_inf @ Bd, Bd.T @ S_inf @ Ad) - S_inf
print("   K_inf =", K_inf.ravel(), " DARE residual =", f"{np.abs(dare).max():.1e}",
      " spectral radius(A-BK) =", f"{max(abs(np.linalg.eigvals(Ad - Bd @ K_inf))):.4f}")
for N in (1, 2, 5, 10, 20, 50, 100):
    K0 = gains[N][0]
    print(f"   horizon N = {N:>3}: first-step gain K0 = {K0.ravel()}, "
          f"|K0 - K_inf| = {np.abs(K0 - K_inf).max():.2e}")

N = 20
x0 = np.array([1.0, 0.0])
G = np.zeros((2 * N, N))
F = np.zeros((2 * N, 2))
Ap = np.eye(2)
for i in range(N):
    Ap = Ad @ Ap
    F[2 * i:2 * i + 2] = Ap
    for j in range(i + 1):
        G[2 * i:2 * i + 2, j] = (np.linalg.matrix_power(Ad, i - j) @ Bd)[:, 0]
Gm, Fm = G[:-2], F[:-2]
H_ls = Gm.T @ Gm + np.eye(N)
u_ls = -np.linalg.solve(H_ls, Gm.T @ Fm @ x0)
xs = Fm @ x0 + Gm @ u_ls
J_ls = x0 @ x0 + xs @ xs + u_ls @ u_ls
x = x0.copy()
J_dp = 0.0
u_dp = []
for k in range(N):
    Kk = gains[N - k][0]
    u = -(Kk @ x)[0]
    u_dp.append(u)
    J_dp += x @ x + u * u
    x = Ad @ x + Bd[:, 0] * u
print(f"   N = 20 from x0 = (1, 0): batch least squares J = {J_ls:.6f}, "
      f"Riccati policy J = {J_dp:.6f}, x0'S0x0 = {x0 @ gains[N][1] @ x0:.6f}, "
      f"max|u diff| = {np.abs(np.array(u_dp) - u_ls).max():.1e}")

print()
print("D. Cart-pole linearised about upright (mc = 1, mp = 0.1, l = 0.5, g = 9.81)")
mc, mp, l, g = 1.0, 0.1, 0.5, 9.81
Ac = np.array([[0, 0, 1, 0], [0, 0, 0, 1],
               [0, mp * g / mc, 0, 0], [0, (mc + mp) * g / (mc * l), 0, 0]])
Bc = np.array([[0], [0], [1 / mc], [1 / (mc * l)]])
print("   open-loop eigenvalues:", np.sort(np.linalg.eigvals(Ac).real))
Qc = np.diag([1.0, 10.0, 1.0, 1.0])
Kc, Sc = care(Ac, Bc, Qc, np.eye(1))
print("   K =", Kc.ravel(), " closed-loop eig real parts:",
      np.sort(np.linalg.eigvals(Ac - Bc @ Kc).real))


def cartpole_f(s, f):
    x, phi, xd, phid = s
    th = np.pi + phi
    M = np.array([[mc + mp, mp * l * np.cos(th)], [mp * l * np.cos(th), mp * l * l]])
    rhs = np.array([f + mp * l * phid ** 2 * np.sin(th), -mp * g * l * np.sin(th)])
    xdd, thdd = np.linalg.solve(M, rhs)
    return np.array([xd, phid, xdd, thdd])


def run(phi0, fmax):
    s = np.array([0.0, phi0, 0.0, 0.0])
    dt = 5e-3
    for _ in range(int(10 / dt)):
        f = float(np.clip(-(Kc @ s)[0], -fmax, fmax))
        k1 = cartpole_f(s, f)
        k2 = cartpole_f(s + 0.5 * dt * k1, f)
        k3 = cartpole_f(s + 0.5 * dt * k2, f)
        k4 = cartpole_f(s + dt * k3, f)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if abs(s[1]) > np.pi / 2:
            return False, s
    return abs(s[1]) < 1e-3 and abs(s[0]) < 1e-2, s


for fmax in (np.inf, 10.0):
    ok = [round(p, 1) for p in np.arange(0.1, 1.51, 0.1) if run(p, fmax)[0]]
    print(f"   nonlinear sim, |f| <= {fmax:g} N: initial angles recovered (of 0.1..1.5 rad): {ok}")
