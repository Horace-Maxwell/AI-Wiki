import numpy as np

# Synthetic toy: an operator closes the loop through a delayed camera view.
# Each 20 ms step (50 Hz) the operator moves the leader by a fraction K of the
# error they SEE; the follower copies the leader (naive position forwarding),
# but the operator sees the follower D steps late (round-trip delay).
#   x[t+1] = x[t] + K * (goal - x[t-D])
dt = 0.02
goal = 1.0


def simulate(K, D, T=1500):
    x = np.zeros(T + 1)
    for t in range(T):
        seen = x[t - D] if t - D >= 0 else 0.0
        x[t + 1] = x[t] + K * (goal - seen)
    return x


def settle_time(x, tol=0.02):
    bad = np.where(np.abs(x - goal) > tol)[0]
    if len(bad) == 0:
        return 0.0
    if bad[-1] >= len(x) - 1:
        return float("inf")
    return (bad[-1] + 1) * dt


def spectral_radius(K, D):
    # characteristic polynomial z^(D+1) - z^D + K = 0 (error dynamics)
    c = np.zeros(D + 2)
    c[0], c[1] = 1.0, -1.0
    c[-1] += K
    return float(np.max(np.abs(np.roots(c))))


def k_max(D):
    return 2.0 * np.sin(np.pi / (2 * (2 * D + 1)))


print("step %.0f ms; stability limit K < 2 sin(pi / (2(2D+1)))" % (dt * 1000))
for D in [0, 5, 25]:
    print("D = %2d steps (%3.0f ms): K_max = %.4f" % (D, D * dt * 1000, k_max(D)))

print("%-6s %-10s %-10s %-10s %-12s %s" % ("K", "delay ms", "rho", "overshoot", "settle (s)", "verdict"))
for K, D in [(0.2, 0), (0.2, 5), (0.2, 25), (0.05, 25), (0.02, 25)]:
    x = simulate(K, D)
    rho = spectral_radius(K, D)
    over = max(0.0, float(x.max() - goal))
    st = settle_time(x)
    verdict = "stable" if rho < 1 else "UNSTABLE"
    over_s = "%.3f" % over if over < 1e3 else ">1e3"
    st_s = "%.2f" % st if np.isfinite(st) else "never"
    print("%-6.2f %-10.0f %-10.4f %-10s %-12s %s" % (K, D * dt * 1000, rho, over_s, st_s, verdict))

# The fastest stable response at each delay: scan K and keep the best settle time.
print("best settle time over K in (0, K_max):")
for D in [0, 5, 25]:
    best = min(((settle_time(simulate(K, D)), K) for K in np.linspace(0.01, k_max(D) * 0.999, 200)))
    print("  delay %3.0f ms: K = %.3f, settle %.2f s" % (D * dt * 1000, best[1], best[0]))
