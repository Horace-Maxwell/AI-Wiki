import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # small matrices: avoid thread overhead
import numpy as np

# Synthetic, deterministic illustration of direct trajectory optimization.
# Block move: x'' = u, x(0)=0, v(0)=0, x(1)=1, v(1)=0, minimise integral u^2.
# Known optimum: x*(t) = 3t^2 - 2t^3, u*(t) = 6 - 12t, cost 12.


def kkt(Hq, Aeq):
    p = Aeq.shape[0]
    return np.block([[Hq, Aeq.T], [Aeq, np.zeros((p, p))]])


def eq_qp(Hq, Aeq, beq):
    # Solve min 0.5 z'Hz s.t. Aeq z = beq through its KKT system.
    n = Hq.shape[0]
    sol = np.linalg.solve(kkt(Hq, Aeq), np.concatenate([np.zeros(n), beq]))
    return sol[:n]


def single_shooting(N):
    # Piecewise-constant u, exact integration; states are not variables.
    h = 1.0 / N
    G = np.zeros((2, N))
    for k in range(N):
        rest = 1.0 - (k + 1) * h
        G[0, k] = h * h / 2 + h * rest
        G[1, k] = h
    u = eq_qp(2 * h * np.eye(N), G, np.array([1.0, 0.0]))
    return u, h * np.sum(u * u)


def trapezoid(N):
    # Variables per knot k: x_k, v_k, u_k (index 3k, 3k+1, 3k+2).
    h = 1.0 / N
    nz = 3 * (N + 1)
    Hq = np.zeros((nz, nz))
    rows, rhs = [], []
    for k in range(N):
        i, j = 3 * k, 3 * (k + 1)
        Hq[i + 2, i + 2] += h
        Hq[j + 2, j + 2] += h
        r = np.zeros(nz); r[j] = 1; r[i] = -1; r[i + 1] = -h / 2; r[j + 1] = -h / 2
        rows.append(r); rhs.append(0.0)
        r = np.zeros(nz); r[j + 1] = 1; r[i + 1] = -1; r[i + 2] = -h / 2; r[j + 2] = -h / 2
        rows.append(r); rhs.append(0.0)
    for idx, val in ((0, 0.0), (1, 0.0), (3 * N, 1.0), (3 * N + 1, 0.0)):
        r = np.zeros(nz); r[idx] = 1; rows.append(r); rhs.append(val)
    z = eq_qp(Hq, np.array(rows), np.array(rhs))
    u = z[2::3]
    cost = sum(h / 2 * (u[k] ** 2 + u[k + 1] ** 2) for k in range(N))
    return u, cost


def hermite_simpson(N):
    # Knot variables x_k, v_k, u_k plus a midpoint control m_k per segment.
    h = 1.0 / N
    nk = 3 * (N + 1)
    nz = nk + N
    Hq = np.zeros((nz, nz))
    rows, rhs = [], []
    for k in range(N):
        i, j, c = 3 * k, 3 * (k + 1), nk + k
        Hq[i + 2, i + 2] += h / 3
        Hq[j + 2, j + 2] += h / 3
        Hq[c, c] += 4 * h / 3
        # v_mid = (v_k + v_k1)/2 + h/8 (u_k - u_k1)
        vm = np.zeros(nz)
        vm[i + 1] = 0.5; vm[j + 1] = 0.5; vm[i + 2] = h / 8; vm[j + 2] = -h / 8
        r = -h / 6 * (4 * vm)
        r[j] += 1; r[i] -= 1; r[i + 1] -= h / 6; r[j + 1] -= h / 6
        rows.append(r); rhs.append(0.0)
        r = np.zeros(nz)
        r[j + 1] = 1; r[i + 1] = -1; r[i + 2] = -h / 6; r[c] = -4 * h / 6; r[j + 2] = -h / 6
        rows.append(r); rhs.append(0.0)
    for idx, val in ((0, 0.0), (1, 0.0), (3 * N, 1.0), (3 * N + 1, 0.0)):
        r = np.zeros(nz); r[idx] = 1; rows.append(r); rhs.append(val)
    z = eq_qp(Hq, np.array(rows), np.array(rhs))
    u, m = z[2:nk:3], z[nk:]
    cost = sum(h / 6 * (u[k] ** 2 + 4 * m[k] ** 2 + u[k + 1] ** 2) for k in range(N))
    return u, m, cost


def replay(control, steps=320):
    # RK4 on the true dynamics; steps align with every knot grid used here,
    # so a piecewise-linear control is integrated exactly.
    dt = 1.0 / steps
    s = np.array([0.0, 0.0])
    f = lambda t, s: np.array([s[1], control(t)])
    for n in range(steps):
        t = n * dt
        k1 = f(t, s)
        k2 = f(t + dt / 2, s + dt / 2 * k1)
        k3 = f(t + dt / 2, s + dt / 2 * k2)
        k4 = f(t + dt, s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return s


print("Part 1: block move, optimal cost 12")
for N in (4, 8, 16, 32):
    t = np.linspace(0, 1, N + 1)
    us, Js = single_shooting(N)
    ut, Jt = trapezoid(N)
    uh, mh, Jh = hermite_simpson(N)
    err_t = np.abs(ut - (6 - 12 * t)).max()
    err_h = np.abs(uh - (6 - 12 * t)).max()
    end_t = replay(lambda s: np.interp(s, t, ut))
    print(f"  N={N:2d}  shooting J={Js:.4f}  trapezoid J={Jt:.4f} (max|u-u*|={err_t:.1e},"
          f" replay x(1)={end_t[0]:.5f})  Hermite-Simpson J={Jh:.6f} (max|u-u*|<1e-12: {err_h < 1e-12})")

print()
print("Part 2: unstable plant x'' = 25 x + u, N = 50 intervals, KKT conditioning")
a = 5.0
for T in (1.0, 2.0, 3.0, 4.0):
    N = 50
    h = T / N
    Ac = np.array([[0.0, 1.0], [a * a, 0.0]])
    w, V = np.linalg.eig(Ac)
    Ad = (V @ np.diag(np.exp(w * h)) @ np.linalg.inv(V)).real
    Bd = np.linalg.solve(Ac, (Ad - np.eye(2)) @ np.array([0.0, 1.0]))
    # Shooting: terminal state = Ad^N x0 + sum Ad^(N-1-k) Bd u_k.
    G = np.zeros((2, N))
    P = np.eye(2)
    for k in range(N - 1, -1, -1):
        G[:, k] = P @ Bd
        P = Ad @ P
    c_shoot = np.linalg.cond(kkt(2 * h * np.eye(N), G))
    # Transcription: states and inputs are variables, dynamics are constraints.
    nz = 2 * (N + 1) + N
    Hq = np.zeros((nz, nz))
    Hq[2 * (N + 1):, 2 * (N + 1):] = 2 * h * np.eye(N)
    rows = []
    for k in range(N):
        r = np.zeros((2, nz))
        r[:, 2 * (k + 1):2 * (k + 2)] = np.eye(2)
        r[:, 2 * k:2 * k + 2] = -Ad
        r[:, 2 * (N + 1) + k] = -Bd
        rows.append(r)
    E = np.zeros((4, nz)); E[0, 0] = 1; E[1, 1] = 1; E[2, 2 * N] = 1; E[3, 2 * N + 1] = 1
    Aeq = np.vstack(rows + [E])
    c_tran = np.linalg.cond(kkt(Hq, Aeq))
    print(f"  T={T:.0f}s  max|entry of shooting map|={np.abs(G).max():.2e}"
          f"  cond(KKT) shooting={c_shoot:.2e}  transcription={c_tran:.2e}")
