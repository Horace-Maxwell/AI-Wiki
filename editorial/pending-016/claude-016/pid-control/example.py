# Synthetic, deterministic simulation of a single robot joint under gravity
# (parameters from Lynch & Park, Modern Robotics, Sec. 11.4.1). No hardware, no data.
import math
import numpy as np

M, m, r, b, g = 0.5, 1.0, 0.1, 0.1, 9.81   # kg m^2, kg, m, N m s/rad, m/s^2
KP, KD = 2.205, 2.0                         # critical damping for g = 0: (b+KD)/(2*sqrt(KP*M)) = 1
DT, T_END = 1e-4, 15.0
THETA0, THETA_D = -math.pi / 2, 0.0


def simulate(ki, tau_max=None, kaw=0.0, clamp=False, gravity=True):
    th, om, eint = THETA0, 0.0, 0.0
    n = int(round(T_END / DT))
    errs = np.empty(n + 1)
    errs[0] = THETA_D - th
    peak_int, sat_time = 0.0, 0.0
    for k in range(n):
        e = THETA_D - th
        edot = -om
        u = KP * e + KD * edot + ki * eint
        tau = u if tau_max is None else max(-tau_max, min(tau_max, u))
        if tau != u:
            sat_time += DT
        frozen = clamp and tau != u and e * u > 0  # conditional integration
        if not frozen:
            eint += DT * (e + kaw * (tau - u))     # back-calculation when kaw > 0
        peak_int = max(peak_int, abs(eint))
        grav = m * g * r * math.cos(th) if gravity else 0.0
        om += DT * (tau - b * om - grav) / M       # semi-implicit Euler
        th += DT * om
        errs[k + 1] = THETA_D - th
    return errs, peak_int, sat_time


def metrics(errs):
    e0, ess = errs[0], errs[-1]
    overshoot = max(0.0, (ess - errs.min()) / (e0 - ess)) * 100.0
    band = 0.02 * abs(e0 - ess)
    outside = np.nonzero(np.abs(errs - ess) > band)[0]
    t_settle = (outside[-1] + 1) * DT if outside.size else 0.0
    return overshoot, t_settle, ess


print("1) Third-order characteristic polynomial s^3 + (b+Kd)/M s^2 + Kp/M s + Ki/M")
print(f"   Ki upper bound (b+Kd)Kp/M = {(b + KD) * KP / M:.3f}")
for ki in (0.5, 1.0, 5.0, 9.0, 9.5):
    roots = np.roots([1.0, (b + KD) / M, KP / M, ki / M])
    print(f"   Ki={ki:4.1f}  max Re(root) = {roots.real.max():+.4f}")

print("2) Setpoint theta: -pi/2 -> 0, gravity on, no torque limit")
pd_err, _, _ = simulate(0.0)
pid_err, _, _ = simulate(1.0)
f = lambda x: KP * x - m * g * r * math.cos(x)
lo, hi = 0.0, 1.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
print(f"   PD  predicted steady error from Kp*e = mgr*cos(e): {lo:.4f} rad")
for name, errs in (("PD ", pd_err), ("PID", pid_err)):
    os_, ts, ess = metrics(errs)
    print(f"   {name} final error {ess:+.4f} rad, overshoot {os_:5.1f}%, 2% settling {ts:5.2f} s")

print("3) Same task with |tau| <= 1.2 N m and Ki = 2")
for name, kw in (("no anti-windup      ", dict()),
                 ("back-calculation kaw=5", dict(kaw=5.0)),
                 ("conditional integration", dict(clamp=True))):
    errs, peak, sat = simulate(2.0, tau_max=1.2, **kw)
    os_, ts, ess = metrics(errs)
    print(f"   {name}: overshoot {os_:5.1f}%, settling {ts:5.2f} s, "
          f"final {ess:+.4f}, peak |int e| {peak:.3f}, saturated {sat:.2f} s")
