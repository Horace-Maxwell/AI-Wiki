# Supply-chain toy: bullwhip, base-stock and (s, S) policies, predict-then-optimize.
# Everything is synthetic; numbers show mechanisms, not industry performance.
import math
import numpy as np

rng = np.random.default_rng(2019)

# 1. Bullwhip: AR(1) customer demand D_t = d + rho * D_(t-1) + u_t (Lee et al. 1997, section 3.1).
T, d, rho, sigma = 100000, 70.0, 0.3, 4.0
u = rng.normal(0.0, sigma, T)
D = np.empty(T)
D[0] = d / (1 - rho)
for t in range(1, T):
    D[t] = d + rho * D[t - 1] + u[t]
D = D[1000:]  # drop warm-up


def retailer_orders(D, v):
    # optimal order-up-to rule under AR(1): z_t = c (D_(t-1) - D_(t-2)) + D_(t-1)
    c = rho * (1 - rho ** (v + 1)) / (1 - rho)
    return c * (D[1:-1] - D[:-2]) + D[1:-1]


def theory_ratio(v):
    return 1 + 2 * rho * (1 - rho ** (v + 1)) * (1 - rho ** (v + 2)) / (1 - rho)


print("1) bullwhip ratio Var(retailer orders) / Var(customer demand), rho = %.1f" % rho)
for v in (0, 1, 3):
    z = retailer_orders(D, v)
    print("   lead time v=%d: simulated %.3f, formula %.3f" % (v, z.var() / D[2:].var(), theory_ratio(v)))


def upstream(x, signal, alpha=0.3, L=1):
    # order-up-to with exponential smoothing: order = incoming + (L+1) * change in forecast of 'signal'
    f = np.empty_like(signal)
    f[0] = signal[0]
    for t in range(1, len(signal)):
        f[t] = f[t - 1] + alpha * (signal[t] - f[t - 1])
    return x[1:] + (L + 1) * (f[1:] - f[:-1])


z = retailer_orders(D, 1)
cust = D[2:]
wh = upstream(z, z)  # wholesaler forecasts the orders it receives
fa = upstream(wh, wh)  # factory forecasts the wholesaler's orders
wh_s = upstream(z, cust)  # with shared point-of-sale data, both forecast customer demand
fa_s = upstream(wh_s, cust[1:])
base = cust.var()
print("   three stages, each forecasting its incoming orders (alpha=0.3, L=1):")
print("     retailer %.2f  wholesaler %.2f  factory %.2f" % (z.var() / base, wh.var() / base, fa.var() / base))
print("   same chain, upstream stages forecast shared customer demand instead:")
print("     retailer %.2f  wholesaler %.2f  factory %.2f" % (z.var() / base, wh_s.var() / base, fa_s.var() / base))

# 2. Base-stock level: critical fractile versus simulation (Poisson demand, backlog).
lam, L, h, b = 20, 2, 1.0, 9.0
mu = lam * (L + 1)  # demand over lead time plus one review period
pmf = [math.exp(-mu)]
for k in range(1, 200):
    pmf.append(pmf[-1] * mu / k)
pmf = np.array(pmf)
cdf = np.cumsum(pmf)
frac = b / (b + h)
S_frac = int(np.argmax(cdf >= frac))
ks = np.arange(len(pmf))


def exact_cost(S):
    return float(np.sum(pmf * (h * np.maximum(S - ks, 0) + b * np.maximum(ks - S, 0))))


def simulate(s_lev, S_lev, K, periods=20000, seed=5):
    # periodic review; order up to S when inventory position <= s; arrival after L periods
    r = np.random.default_rng(seed)
    dem = r.poisson(lam, periods)
    n = len(S_lev)
    net = np.array(S_lev, float)
    pipe = np.zeros((L, n))
    cost = np.zeros(n)
    for t in range(periods):
        net += pipe[0]
        pipe = np.roll(pipe, -1, axis=0)
        pipe[-1] = 0
        pos = net + pipe.sum(axis=0)
        q = np.where(pos <= s_lev, S_lev - pos, 0.0)
        pipe[-1] = q
        net -= dem[t]
        if t >= 1000:
            cost += h * np.maximum(net, 0) + b * np.maximum(-net, 0) + K * (q > 0)
    return cost / (periods - 1000)


grid = np.arange(55, 86)
c_sim = simulate(grid - 1, grid, K=0.0)
S_sim = int(grid[np.argmin(c_sim)])
z90 = 1.2815515655446004
print()
print("2) base-stock level, Poisson(%d) per period, lead time %d, h=%.0f, b=%.0f" % (lam, L, h, b))
print("   critical fractile b/(b+h) = %.2f -> S = %d (normal approx %.1f)" % (frac, S_frac, mu + z90 * math.sqrt(mu)))
print("   best S by simulation over %d..%d: %d" % (grid[0], grid[-1], S_sim))
for S in (S_frac - 5, S_frac, S_frac + 5):
    print("   S=%d: exact expected cost %.2f, simulated %.2f" % (S, exact_cost(S), c_sim[grid == S][0]))

K = 100.0
ss = np.repeat(np.arange(40, 76), 21)
SS = ss + np.tile(np.arange(1, 106, 5), 36)
c_ss = simulate(ss, SS, K=K)
i = int(np.argmin(c_ss))
c_bs = simulate(grid - 1, grid, K=K)
j = int(np.argmin(c_bs))
print("   with a fixed cost K=%.0f per order:" % K)
print("     best base-stock S=%d costs %.1f per period" % (grid[j], c_bs[j]))
print("     best (s, S) = (%d, %d) costs %.1f per period" % (ss[i], SS[i], c_ss[i]))

# 3. Predict-then-optimize: pick the cheaper of two shipping lanes from a feature x.
def lanes(n):
    x = rng.uniform(0, 1, n)
    mean = np.stack([1.0 + 3.0 * x ** 6, 1.4 + 0.6 * x], axis=1)
    return x, mean, mean + rng.normal(0, 0.15, (n, 2))


def phi(x):
    return np.stack([x, np.ones_like(x)], axis=1)


def choose(C):
    w = np.zeros_like(C)
    w[np.arange(len(C)), np.argmin(C, axis=1)] = 1
    return w


x_tr, _, C_tr = lanes(400)
x_te, M_te, C_te = lanes(20000)
B_ls = np.linalg.lstsq(phi(x_tr), C_tr, rcond=None)[0]  # least squares: most accurate line
B_spo = B_ls.copy()
for _ in range(3000):  # subgradient descent on the SPO+ loss (Elmachtoub and Grigas)
    g = 2 * (choose(C_tr) - choose(2 * phi(x_tr) @ B_spo - C_tr))
    B_spo -= 0.05 * phi(x_tr).T @ g / len(x_tr)


def report(name, C_hat):
    mse = np.mean((C_hat - C_te) ** 2)
    regret = np.sum(C_te * choose(C_hat)) - np.sum(C_te.min(axis=1))
    print("   %-28s MSE %.3f  extra cost %.2f%% of optimal" % (name, mse, 100 * regret / np.sum(C_te.min(axis=1))))


def boundary(B):
    return (B[1, 1] - B[1, 0]) / (B[0, 0] - B[0, 1])


print()
print("3) predict-then-optimize, two lanes, linear models fitted on 400 rows")
report("true mean curve (oracle)", M_te)
report("least squares", phi(x_te) @ B_ls)
report("SPO+", phi(x_te) @ B_spo)
xs = np.linspace(0, 1, 100001)
print("   switch point: true %.3f, least squares %.3f, SPO+ %.3f"
      % (xs[np.argmin(np.abs(1 + 3 * xs ** 6 - 1.4 - 0.6 * xs))], boundary(B_ls), boundary(B_spo)))
