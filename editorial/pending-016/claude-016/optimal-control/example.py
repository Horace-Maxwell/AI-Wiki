# Synthetic, deterministic optimal-control study (numpy only).
import numpy as np

print("A. Maximum principle vs direct transcription")
print("   xdot = a x + b u, J = 0.5*int u^2 dt + 0.5*c*x(T)^2, a = b = 1, x0 = 1, T = 1")
a, b, x0, T = 1.0, 1.0, 1.0, 1.0


def pmp_solution(c):
    xT = 2 * a * np.exp(a * T) * x0 / (2 * a - b * b * c * (1 - np.exp(2 * a * T)))
    u0 = -b * c * xT * np.exp(a * T)
    J = 0.5 * (b * c * xT) ** 2 * (np.exp(2 * a * T) - 1) / (2 * a) + 0.5 * c * xT ** 2
    return xT, u0, J


def direct_solution(c, N):
    h = T / N
    k = np.arange(N)
    g = np.exp(a * h * (N - 1 - k)) * (np.exp(a * h) - 1) / a * b
    free = np.exp(a * T) * x0
    xT = free / (1 + c * (g @ g) / h)
    u = -(c * xT / h) * g
    J = 0.5 * h * (u @ u) + 0.5 * c * xT ** 2
    return xT, u[0], J


for c in (1.0, 10.0, 100.0, 1e4):
    xT, u0, J = pmp_solution(c)
    xT_d, u0_d, J_d = direct_solution(c, 1000)
    print(f"   c = {c:>7g}: PMP x(T) = {xT:.5f}, u(0) = {u0:.4f}, J = {J:.5f} | "
          f"direct N=1000: x(T) = {xT_d:.5f}, u(0) = {u0_d:.4f}, J = {J_d:.5f}")
c = 10.0
for N in (10, 100, 1000):
    print(f"   c = 10, N = {N:>4}: |J_direct - J_PMP| = {abs(direct_solution(c, N)[2] - pmp_solution(c)[2]):.2e}")

print()
print("B. Minimum-time double integrator, |u| <= 1, start (q, qdot) = (1, 0)")


def time_to_go(q, qd):
    s = q + 0.5 * qd * abs(qd)
    if s > 0:
        return qd + 2 * np.sqrt(0.5 * qd * qd + q)
    if s < 0:
        return 2 * np.sqrt(0.5 * qd * qd - q) - qd
    return abs(qd)


def bang_bang(q, qd):
    s = q + 0.5 * qd * abs(qd)
    if s > 0:
        return -1.0
    if s < 0:
        return 1.0
    return -np.sign(qd)


print(f"   analytic time-to-go from (1, 0): {time_to_go(1.0, 0.0):.4f} s")
q, qd, t, dt = 1.0, 0.0, 0.0, 1e-4
switches, u_prev = 0, None
while q * q + qd * qd > 1e-6 and t < 10:
    u = bang_bang(q, qd)
    if u_prev is not None and u != u_prev:
        switches += 1
    u_prev = u
    qd += dt * u
    q += dt * qd
    t += dt
print(f"   simulated bang-bang feedback (dt = 1e-4): reached |x| < 1e-3 at t = {t:.3f} s, "
      f"input sign changes = {switches}")
for start in ((1.0, 0.0), (0.0, 1.0), (-2.0, 1.0)):
    print(f"   time-to-go from {start}: {time_to_go(*start):.4f} s")
for umax in (0.5, 1.0, 2.0):
    print(f"   input bound |u| <= {umax:g}: minimum time from (1, 0) = {2 * np.sqrt(1 / umax):.4f} s")

print()
print("C. Verifying an HJB solution: l = q^2 + qdot^2 + u^2, no input bound")
s3 = np.sqrt(3.0)


def hjb_residual(scale, q, qd):
    dJq = scale * (2 * s3 * q + 2 * qd)
    dJqd = scale * (2 * q + 2 * s3 * qd)
    u = -0.5 * dJqd
    return q * q + qd * qd + u * u + dJq * qd + dJqd * u


grid = [(q, qd) for q in np.linspace(-2, 2, 9) for qd in np.linspace(-2, 2, 9)]
for scale in (1.0, 1.1):
    r = max(abs(hjb_residual(scale, q, qd)) for q, qd in grid)
    print(f"   J = {scale:g} * (sqrt3 q^2 + 2 q qdot + sqrt3 qdot^2): max |HJB residual| on 9x9 grid = {r:.2e}")
dt = 1e-4
print(f"   J(1, 0) = sqrt3 = {s3:.4f}; simulated costs from (1, 0), Euler dt = 1e-4, 30 s:")
for kq, kd in ((1.0, s3), (2.0, 2.0), (0.5, 1.0)):
    q, qd, cost = 1.0, 0.0, 0.0
    for _ in range(300000):
        u = -kq * q - kd * qd
        cost += (q * q + qd * qd + u * u) * dt
        q, qd = q + dt * qd, qd + dt * u
    print(f"   policy u = -{kq:g} q - {kd:.4g} qdot: cost {cost:.4f}")
