import numpy as np

# Synthetic data: a NARMA-style 10th-order system driven by random input.
def narma10(T, seed):
    rng = np.random.default_rng(seed)
    u = rng.uniform(0.0, 0.5, T + 1)
    y = np.zeros(T + 1)
    for n in range(9, T):
        y[n + 1] = (0.3 * y[n] + 0.05 * y[n] * y[n - 9:n + 1].sum()
                    + 1.5 * u[n - 9] * u[n] + 0.1)
    return u[:T], y[1:]

def make_reservoir(N, rho, seed, density=0.1, in_scale=0.5):
    rng = np.random.default_rng(seed)
    W = rng.uniform(-1.0, 1.0, (N, N)) * (rng.random((N, N)) < density)
    W *= rho / np.max(np.abs(np.linalg.eigvals(W)))
    W_in = rng.uniform(-in_scale, in_scale, N)
    b = rng.uniform(-0.2, 0.2, N)
    return W, W_in, b

def run(W, W_in, b, u, x0=None):
    x = np.zeros(W.shape[0]) if x0 is None else x0.copy()
    X = np.empty((len(u), W.shape[0]))
    for n, un in enumerate(u):
        x = np.tanh(W_in * un + W @ x + b)
        X[n] = x
    return X

def ridge(F, Y, lam):
    A = F.T @ F + lam * np.eye(F.shape[1])
    return np.linalg.solve(A, F.T @ Y)

def features(X, u):
    return np.column_stack([np.ones(len(u)), u, X])

def fmt(d):
    return "<1e-12" if d < 1e-12 else f"{d:.2e}"

def nrmse(y, yhat):
    return np.sqrt(np.mean((y - yhat) ** 2) / np.var(y))

WASH, TRAIN, TEST = 200, 2000, 1000
T = WASH + TRAIN + TEST
u, y = narma10(T, seed=1)
tr = slice(WASH, WASH + TRAIN)
te = slice(WASH + TRAIN, T)
N, LAM = 200, 1e-6

print("Task: NARMA-10 style series; at step n predict y(n+1) from inputs u(0..n)")
print(f"washout {WASH}, train {TRAIN}, test {TEST}; reservoir N = {N}, ridge lambda = {LAM:g}")
print(f"target variance on test = {np.var(y[te]):.5f}")
print()

print("Baseline 1: predict the test mean           NRMSE = 1.000 (by definition)")
for k in (10, 30):
    D = np.column_stack([np.ones(T)] + [np.roll(u, j) for j in range(k)])
    D[:k] = 0.0
    w = ridge(D[tr], y[tr], LAM)
    print(f"Baseline 2: linear model on last {k:2d} inputs  NRMSE = {nrmse(y[te], D[te] @ w):.3f}")
print()

print("ESN test NRMSE by spectral radius (mean and range over reservoir seeds 0, 1, 2)")
print(" rho   mean   min    max")
for rho in (0.1, 0.5, 0.8, 0.9, 0.95, 1.0, 1.1, 1.3):
    errs = []
    for s in range(3):
        W, W_in, b = make_reservoir(N, rho, seed=s)
        F = features(run(W, W_in, b, u), u)
        w = ridge(F[tr], y[tr], LAM)
        errs.append(nrmse(y[te], F[te] @ w))
    print(f"{rho:4.2f}  {np.mean(errs):.3f}  {min(errs):.3f}  {max(errs):.3f}")
print()

print("Ridge strength at rho = 0.9, seed 0 (full 2000-step and short 250-step training)")
W, W_in, b = make_reservoir(N, 0.9, seed=0)
F = features(run(W, W_in, b, u), u)
for ntr in (TRAIN, 250):
    s_tr = slice(WASH, WASH + ntr)
    for lam in (0.0, 1e-6, 1e-4, 1e-2, 1.0):
        if lam == 0.0:
            w = np.linalg.lstsq(F[s_tr], y[s_tr], rcond=None)[0]
        else:
            w = ridge(F[s_tr], y[s_tr], lam)
        print(f"train {ntr:4d}, lambda {lam:5.0e}: train NRMSE {nrmse(y[s_tr], F[s_tr] @ w):.3f}, "
              f"test NRMSE {nrmse(y[te], F[te] @ w):.3f}, |w| {np.linalg.norm(w):9.1f}")
print()

print("Fading memory: two reservoirs with different start states, same input")
rng = np.random.default_rng(7)
for rho in (0.9, 1.1, 1.3):
    W, W_in, b = make_reservoir(N, rho, seed=0)
    xa = rng.uniform(-1, 1, N)
    xb = rng.uniform(-1, 1, N)
    Xa = run(W, W_in, b, u[:300], xa)
    Xb = run(W, W_in, b, u[:300], xb)
    d = np.linalg.norm(Xa - Xb, axis=1)
    Z = np.zeros(300)
    Za = run(W, np.zeros(N), np.zeros(N), Z, xa)
    Zb = run(W, np.zeros(N), np.zeros(N), Z, xb)
    dz = np.linalg.norm(Za[-1] - Zb[-1])
    print(f"rho {rho:3.1f}: distance after 10/50/300 steps with input "
          f"{fmt(d[9])} {fmt(d[49])} {fmt(d[299])}; zero input, no bias, after 300: {fmt(dz)}")
print()

print("Memory capacity: reconstruct u(n-k) for k = 1..60 from one reservoir, i.i.d. input")
rng = np.random.default_rng(3)
v = rng.uniform(-0.5, 0.5, T)
K = 60
for rho in (0.5, 0.9, 0.99):
    W, W_in, b = make_reservoir(N, rho, seed=0, in_scale=0.1)
    X = run(W, W_in, b, v)
    F = np.column_stack([np.ones(T), X])
    Y = np.column_stack([np.roll(v, k) for k in range(1, K + 1)])
    Wout = ridge(F[tr], Y[tr], LAM)
    P = F[te] @ Wout
    mk = np.array([np.corrcoef(P[:, j], Y[te][:, j])[0, 1] ** 2 for j in range(K)])
    print(f"rho {rho:4.2f}: MC = {mk.sum():5.1f} (bound N = {N}); "
          f"MC_k at k=1,10,20,40: {mk[0]:.2f} {mk[9]:.2f} {mk[19]:.2f} {mk[39]:.2f}")
