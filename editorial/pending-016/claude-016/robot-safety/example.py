# Synthetic 1-D model: a control barrier function (CBF) filter slows a robot approaching a person.
import numpy as np

D_MIN = 0.5      # protective distance kept to the person (m)
ALPHA = 2.0      # CBF gain (1/s)
U_NOM = 1.0      # nominal approach speed (m/s)
DT = 0.001
STEPS = 5000     # 5 s


def cbf_filter(d, u_nom, alpha=ALPHA, d_min=D_MIN):
    # h(d) = d - d_min, d_dot = -u; condition -u >= -alpha*h  <=>  u <= alpha*h.
    # One affine constraint, so the QP min (u - u_nom)^2 has a closed form.
    return min(u_nom, alpha * (d - d_min))


def simulate(use_filter, lag_tau=0.0, alpha=ALPHA, d0=3.0):
    d, v = d0, 0.0 if lag_tau > 0 else None
    min_d, active, log, t_zero = d, 0, {}, None
    for k in range(STEPS):
        u = cbf_filter(d, U_NOM, alpha) if use_filter else U_NOM
        if u < U_NOM - 1e-12:
            active += 1
        if lag_tau > 0:
            v += DT * (u - v) / lag_tau
            speed = v
        else:
            speed = u
        d -= DT * speed
        min_d = min(min_d, d)
        if t_zero is None and d <= 0.0:
            t_zero = (k + 1) * DT
        t = round((k + 1) * DT, 3)
        if t in (0.5, 1.0, 1.5, 2.0, 3.0, 5.0):
            log[t] = (d, speed)
    return min_d, active * DT, log, t_zero


print("1) Filter output at a few distances (alpha = 2/s, d_min = 0.5 m, nominal 1.0 m/s)")
for d in [3.0, 1.5, 1.0, 0.75, 0.6, 0.5, 0.45]:
    print(f"  d = {d:4.2f} m -> commanded speed {cbf_filter(d, U_NOM):+.3f} m/s")

print("\n2) Ideal speed-controlled robot (the model the CBF assumes), start 3.0 m away")
for label, flt in [("no filter", False), ("CBF filter", True)]:
    min_d, act, log, t_zero = simulate(flt)
    reach = f"reaches the person (d = 0) at t = {t_zero:.2f} s" if t_zero else "never reaches the person"
    print(f"  {label}: {reach}; min distance over 5 s {min_d:.4f} m; filter active {act:.2f} s")
    if flt:
        for t, (d, s) in log.items():
            print(f"    t = {t:3.1f} s: d = {d:.4f} m, speed = {s:.4f} m/s")
print("  exact solution after the switch at d = 1.0 m: d(t) = 0.5 + 0.5*exp(-2(t - 2.0))")
print(f"    check at t = 3.0 s: {0.5 + 0.5 * np.exp(-2.0):.4f} m")

print("\n3) Model mismatch: real speed follows the command with a lag (time constant tau)")
for tau in [0.1, 0.3, 0.6]:
    for alpha in [2.0, 1.0]:
        min_d, _, _, _ = simulate(True, lag_tau=tau, alpha=alpha)
        print(f"  tau = {tau:.1f} s, alpha = {alpha:.1f}/s, 4*alpha*tau = {4 * alpha * tau:.1f}: "
              f"min distance {min_d:.4f} m ({'inside' if min_d < D_MIN else 'outside'} the 0.5 m boundary)")

print("\n4) Stopping distance s = v*t_r + v^2/(2a) with reaction 0.1 s, braking 2 m/s^2")
for v in [0.25, 0.5, 1.0, 1.5, 2.0]:
    print(f"  v = {v:4.2f} m/s -> {v * 0.1 + v * v / (2 * 2.0):.4f} m")
