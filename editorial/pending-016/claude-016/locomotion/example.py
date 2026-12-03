# Synthetic locomotion calculations (made-up robot, numpy only):
# 1) linear inverted pendulum (LIP) and capture point after a push,
# 2) CoP limits on CoM acceleration, 3) rimless-wheel step-to-step return map.
import numpy as np

g, z0 = 9.81, 0.80
w = np.sqrt(g / z0)                 # LIP natural frequency (1/s)
heel, toe = -0.05, 0.15             # support interval of the foot, relative to the ankle (m)
print("1) Linear inverted pendulum, z0 = 0.80 m")
print(f"   omega = sqrt(g/z0) = {w:.4f} 1/s, time constant 1/omega = {1 / w:.4f} s")
print(f"   divergence doubles every ln2/omega = {np.log(2) / w:.4f} s")


def lip(x0, v0, p, t):
    """Exact LIP solution with a constant centre of pressure p."""
    a = x0 - p
    x = p + a * np.cosh(w * t) + v0 / w * np.sinh(w * t)
    v = a * w * np.sinh(w * t) + v0 * np.cosh(w * t)
    return x, v


def capture_point(x, v):
    return x + v / w


def orbital_energy(x, v, p):
    return 0.5 * v ** 2 - 0.5 * (g / z0) * (x - p) ** 2


for v0 in (0.3, 0.7):
    xi = capture_point(0.0, v0)
    inside = heel <= xi <= toe
    print(f"\n   push: CoM over the ankle (x = 0) gets v0 = {v0:.1f} m/s -> capture point "
          f"{xi:.4f} m, inside foot [{heel}, {toe}]: {inside}")
    if inside:
        x, v = lip(0.0, v0, xi, 2.0)
        print(f"   CoP held at the capture point: after 2 s x = {x:.4f} m, v = {v:.5f} m/s")
        print("   orbital energy about that CoP at the push is zero (1e-12):",
              bool(abs(orbital_energy(0.0, v0, xi)) < 1e-12))
    else:
        T = 0.30
        x, v = lip(0.0, v0, toe, T)
        xiT = capture_point(x, v)
        print(f"   CoP pushed to the toe ({toe} m) while the swing leg moves for {T:.2f} s:")
        print(f"   at the step x = {x:.4f} m, v = {v:.4f} m/s, capture point = {xiT:.4f} m")
        print(f"   capture point moved {xiT - xi:+.4f} m during the swing; "
              f"check (xi0 - toe) e^(omega T) + toe = {(xi - toe) * np.exp(w * T) + toe:.4f}")
        print(f"   step so the new CoP sits at {xiT:.4f} m: orbital energy about it is zero (1e-12):",
              bool(abs(orbital_energy(x, v, xiT)) < 1e-12))
        x2, v2 = lip(x, v, xiT, 2.0)
        print(f"   2 s after the step: x = {x2:.4f} m, v = {v2:.5f} m/s (comes to rest)")
        x3, v3 = lip(x, v, xiT - 0.03, 1.0)
        print(f"   stepping 3 cm short instead: 1 s later x = {x3:.4f} m, v = {v3:.4f} m/s "
              f"(still diverging)")

print("\n2) CoM acceleration allowed by the foot (CoM at x = 0, constant height)")
acc = [w ** 2 * (0.0 - p) for p in (toe, heel)]
print(f"   xdd = omega^2 (x - p): CoP at toe -> {acc[0]:.4f} m/s^2, at heel -> {acc[1]:.4f} m/s^2")
mu = 0.6
print(f"   friction limit |xdd| <= mu g with mu = {mu}: {mu * g:.4f} m/s^2 (not the binding limit here)")

print("\n3) Rimless wheel return map (m = 1, l = 1, g = 9.8, alpha = pi/8, gamma = 0.08)")
gw, l, alpha, gamma = 9.8, 1.0, np.pi / 8, 0.08
w1 = np.sqrt(2 * gw / l * (1 - np.cos(gamma - alpha)))
c2 = np.cos(2 * alpha)
K = 4 * gw / l * np.sin(alpha) * np.sin(gamma)
w_roll = (c2 / np.sin(2 * alpha)) * np.sqrt(K)
P = lambda wd: c2 * np.sqrt(wd ** 2 + K)
print(f"   step threshold omega_1 = {w1:.4f} rad/s, rolling fixed point = {w_roll:.4f} rad/s")
print("   P(omega*) = omega* (1e-12):", bool(abs(P(w_roll) - w_roll) < 1e-12))
h = 1e-6
slope = (P(w_roll + h) - P(w_roll - h)) / (2 * h)
print(f"   slope of the map at the fixed point = {slope:.4f} (cos^2(2 alpha) = {c2 ** 2:.4f})")
for start in (1.0, 2.0, 3.0):
    seq = [start]
    for _ in range(8):
        seq.append(P(seq[-1]))
    print(f"   start {start:.1f}: " + ", ".join(f"{s:.4f}" for s in seq))
print(f"   start 0.9 rad/s < omega_1: the wheel cannot vault over the stance leg (no step)")
