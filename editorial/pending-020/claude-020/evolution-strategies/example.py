import math
import numpy as np

N = 10
TARGET = 1e-8


def sphere(x):
    return float(x @ x)


SCALES = 10.0 ** (6.0 * np.arange(N) / (N - 1))


def ellipsoid(x):
    return float(SCALES @ (x * x))


Q, _ = np.linalg.qr(np.random.default_rng(99).standard_normal((N, N)))


def rotated_ellipsoid(x):
    return ellipsoid(Q @ x)


def one_plus_one(f, sigma, rule, seed, budget):
    rng = np.random.default_rng(seed)
    x = np.ones(N)
    fx = f(x)
    d = math.sqrt(N + 1)
    for evals in range(1, budget + 1):
        y = x + sigma * rng.standard_normal(N)
        fy = f(y)
        success = fy <= fx
        if rule:
            sigma *= math.exp(((1.0 if success else 0.0) - 0.2) / d)
        if success:
            x, fx = y, fy
        if fx < TARGET:
            return evals, fx
    return None, fx


PARAMS = {}


def cma_es(f, sigma, seed, budget):
    rng = np.random.default_rng(seed)
    lam = 4 + int(3 * math.log(N))
    mu = lam // 2
    w = math.log((lam + 1) / 2) - np.log(np.arange(1, mu + 1))
    w = w / w.sum()
    mueff = 1.0 / float(w @ w)
    cs = (mueff + 2) / (N + mueff + 5)
    ds = 1 + 2 * max(0.0, math.sqrt((mueff - 1) / (N + 1)) - 1) + cs
    cc = (4 + mueff / N) / (N + 4 + 2 * mueff / N)
    c1 = 2 / ((N + 1.3) ** 2 + mueff)
    cmu = min(1 - c1, 2 * (0.25 + mueff + 1 / mueff - 2) / ((N + 2) ** 2 + mueff))
    chi = math.sqrt(N) * (1 - 1 / (4 * N) + 1 / (21 * N * N))
    PARAMS.update(lam=lam, mu=mu, mueff=mueff, cs=cs, ds=ds, cc=cc, c1=c1, cmu=cmu)
    m = np.ones(N)
    C = np.eye(N)
    ps = np.zeros(N)
    pc = np.zeros(N)
    evals, g = 0, 0
    best = f(m)
    while evals < budget:
        g += 1
        vals, B = np.linalg.eigh(C)
        D = np.sqrt(vals)
        z = rng.standard_normal((lam, N))
        y = (z * D) @ B.T
        X = m + sigma * y
        F = np.array([f(xk) for xk in X])
        evals += lam
        order = np.argsort(F)
        best = min(best, float(F[order[0]]))
        if best < TARGET:
            return evals, best, float(vals.max() / vals.min())
        ysel = y[order[:mu]]
        yw = w @ ysel
        m = m + sigma * yw
        invsqrtC = B @ np.diag(1 / D) @ B.T
        ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * mueff) * (invsqrtC @ yw)
        hs = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * (g + 1))) < (1.4 + 2 / (N + 1)) * chi
        pc = (1 - cc) * pc + (math.sqrt(cc * (2 - cc) * mueff) * yw if hs else 0.0)
        delta = (1 - hs) * cc * (2 - cc)
        rank_mu = (ysel.T * w) @ ysel
        C = (1 + c1 * delta - c1 - cmu) * C + c1 * np.outer(pc, pc) + cmu * rank_mu
        C = (C + C.T) / 2
        sigma *= math.exp((cs / ds) * (np.linalg.norm(ps) / chi - 1))
    return None, best, float(vals.max() / vals.min())


def show(result):
    evals, fbest = result[0], result[1]
    return f"{evals:>7}" if evals is not None else f"  none (f={fbest:.1e})"


print("Part 1: evaluations to reach f < 1e-8 in n = 10, start x = (1,...,1)")
problems = [("sphere", sphere), ("ellipsoid", ellipsoid), ("rotated ellipsoid", rotated_ellipsoid)]
seeds = [1, 2, 3]
for name, f in problems:
    print(f"-- {name}")
    for label, run in [
        ("(1+1)-ES, fixed sigma = 0.01  ", lambda s: one_plus_one(f, 0.01, False, s, 20000)),
        ("(1+1)-ES, 1/5 rule, sigma0=1e-3", lambda s: one_plus_one(f, 1e-3, True, s, 60000)),
        ("CMA-ES (positive weights only) ", lambda s: cma_es(f, 0.5, s, 100000)),
    ]:
        results = [run(s) for s in seeds]
        print(f"  {label}: " + " | ".join(show(r) for r in results))

print()
print("Part 2: covariance learned by CMA-ES on the ellipsoid (Hessian condition 1e6)")
print("  defaults used: " + ", ".join(f"{k}={v:.4g}" for k, v in PARAMS.items()))
for name, f in problems[1:]:
    evals, fbest, cond = cma_es(f, 0.5, 1, 100000)
    print(f"  {name}: condition number of C at stop = {cond:.2e}")

print()
print("Part 3: antithetic ES gradient estimate vs true gradient of the sphere, d = 100")
d = 100
theta = np.random.default_rng(7).standard_normal(d)
true_grad = 2 * theta
sig = 0.01
for pairs in [5, 50, 500, 5000]:
    rng = np.random.default_rng(pairs)
    eps = rng.standard_normal((pairs, d))
    fp = np.sum((theta + sig * eps) ** 2, axis=1)
    fm = np.sum((theta - sig * eps) ** 2, axis=1)
    est = ((fp - fm)[:, None] * eps).sum(axis=0) / (2 * pairs * sig)
    cos = float(est @ true_grad / (np.linalg.norm(est) * np.linalg.norm(true_grad)))
    print(f"  {pairs:>5} pairs ({2 * pairs:>5} evaluations): cosine with true gradient = {cos:.3f}")
