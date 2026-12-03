import numpy as np

# Synthetic sim-to-real toy (not a real robot). Scalar plant
#   x[t+1] = a*x[t] + b*u[t-d] + w[t],  w ~ N(0, 0.05^2),  x[0] ~ U(-1, 1)
# Policy: u[t] = -k*x[t]. Episode: 60 steps. Step cost min(x^2 + 0.1*u^2, 25);
# if |x| > 5 the episode fails and every remaining step costs 25.
A_TRUE = 1.2
T = 60
SIGMA_W = 0.05
GAINS = np.round(np.arange(0.0, 2.001, 0.01), 2)


def rollout(k, a, b, d, n_ep, seed):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1.0, 1.0, n_ep)
    w = rng.normal(0.0, SIGMA_W, (T, n_ep))
    u_hist = np.zeros((2, n_ep))  # u[t-1], u[t-2]
    alive = np.ones(n_ep, dtype=bool)
    cost = np.zeros(n_ep)
    for t in range(T):
        u = -k * x
        applied = u if d == 0 else u_hist[0]
        step = np.minimum(x ** 2 + 0.1 * u ** 2, 25.0)
        cost += np.where(alive, step, 25.0)
        x = np.where(alive, a * x + b * applied + w[t], x)
        u_hist[1] = u_hist[0]
        u_hist[0] = u
        alive &= np.abs(x) <= 5.0
    return cost.mean() / T, 1.0 - alive.mean()


def spectral_radius(k, a, b, d):
    if d == 0:
        return abs(a - b * k)
    return max(abs(np.roots([1.0, -a, b * k])))


def tune(models, n_ep, seed):
    # models: list of (a, b, d, weight); pick the gain with the lowest weighted mean cost
    best = None
    for k in GAINS:
        c = sum(wt * rollout(k, a, b, d, n_ep, seed)[0] for a, b, d, wt in models)
        if best is None or c < best[1]:
            best = (k, c)
    return best


SIM = (A_TRUE, 1.0, 0)    # nominal simulator: b = 1, no delay
REAL = (A_TRUE, 1.5, 1)   # "real" plant: 50% stronger actuator, one-step delay

print("1) Gain tuned on the nominal simulator (b=1.0, d=0)")
k_nom, c_sim = tune([SIM + (1.0,)], 200, 1)
c_real, f_real = rollout(k_nom, *REAL, 1000, 2)
print(f"   k_nom = {k_nom:.2f}, sim cost = {c_sim:.4f}")
print(f"   real plant (b=1.5, d=1): cost = {c_real:.3f}, failure rate = {f_real:.3f}")
print(f"   spectral radius sim = {spectral_radius(k_nom, *SIM):.3f}, real = {spectral_radius(k_nom, *REAL):.3f}")

print("2) System identification from 5 real episodes (u = -0.4x + U(-0.3,0.3) excitation)")
rng = np.random.default_rng(3)
X, U = [], []
for ep in range(5):
    x = rng.uniform(-1.0, 1.0)
    u_prev = 0.0
    xs, us = [x], []
    for t in range(T):
        u = -0.4 * x + rng.uniform(-0.3, 0.3)
        x = A_TRUE * x + 1.5 * u_prev + rng.normal(0.0, SIGMA_W)
        u_prev = u
        us.append(u)
        xs.append(x)
    X.append(np.array(xs))
    U.append(np.array(us))
rows_nd, rows_d, ys_nd, ys_d = [], [], [], []
for xs, us in zip(X, U):
    for t in range(1, T):
        rows_nd.append([xs[t], us[t]])
        ys_nd.append(xs[t + 1])
        rows_d.append([xs[t], us[t - 1]])
        ys_d.append(xs[t + 1])
for name, rows, ys, d in [("no-delay model x' = a x + b u[t]  ", rows_nd, ys_nd, 0),
                          ("delay model    x' = a x + b u[t-1]", rows_d, ys_d, 1)]:
    M, y = np.array(rows), np.array(ys)
    theta, *_ = np.linalg.lstsq(M, y, rcond=None)
    resid = np.std(y - M @ theta)
    k_id, c_id = tune([(theta[0], theta[1], d, 1.0)], 200, 1)
    cr, fr = rollout(k_id, *REAL, 1000, 2)
    print(f"   {name}: a = {theta[0]:.3f}, b = {theta[1]:.3f}, residual std = {resid:.4f}")
    print(f"      tuned k = {k_id:.2f}, model cost = {c_id:.4f}, real cost = {cr:.3f}, "
          f"failure = {fr:.3f}, real spectral radius = {spectral_radius(k_id, *REAL):.3f}")

print("3) Gain tuned over randomized simulators (b in 0.5..2.0 log-spaced x d in {0,1})")
b_grid = np.exp(np.linspace(np.log(0.5), np.log(2.0), 5))
models = [(A_TRUE, b, d, 1.0 / 10) for b in b_grid for d in (0, 1)]
k_rob, c_rob = tune(models, 100, 1)
cr, fr = rollout(k_rob, *REAL, 1000, 2)
c_nomsim = rollout(k_rob, *SIM, 1000, 2)[0]
print(f"   b grid = {np.round(b_grid, 3).tolist()}")
print(f"   k_rand = {k_rob:.2f}, mean training cost = {c_rob:.4f}, nominal-sim cost = {c_nomsim:.4f}")
print(f"   real cost = {cr:.3f}, failure = {fr:.3f}, real spectral radius = {spectral_radius(k_rob, *REAL):.3f}")

print("4) Stable gain window on the real plant: 0.2/b < k < 1/b with b=1.5, d=1")
print(f"   window = ({0.2 / 1.5:.4f}, {1.0 / 1.5:.4f}); best real-plant gain by grid:")
k_star, c_star = tune([REAL + (1.0,)], 200, 1)
print(f"   k_real* = {k_star:.2f}, real cost = {rollout(k_star, *REAL, 1000, 2)[0]:.3f}")
