# Exact Shapley values, KernelSHAP and two value functions on a synthetic model
# (original toy model with Gaussian features, not real data).
import itertools
import math
import numpy as np

# model f(x) = c + w.x + x'Ax : 2*x1 + x2 + x1*x3, and x4 is never used
M = 4
c = 0.0
w = np.array([2.0, 1.0, 0.0, 0.0])
A = np.zeros((M, M))
A[0, 2] = A[2, 0] = 0.5
mu = np.zeros(M)
Sigma = np.array([[1.0, 0.5, 0.0, 0.9],
                  [0.5, 1.0, 0.0, 0.45],
                  [0.0, 0.0, 1.0, 0.0],
                  [0.9, 0.45, 0.0, 1.0]])
x = np.array([1.0, -0.5, 2.0, 1.2])


def f(z):
    return c + w @ z + z @ A @ z


def value(S, kind, x=x, mu=mu, Sigma=Sigma):
    # expected model output when the features in S are fixed at x
    S = list(S)
    R = [j for j in range(len(x)) if j not in S]
    m, C = x.astype(float).copy(), np.zeros((len(x), len(x)))
    if R:
        if kind == "conditional" and S:
            K = Sigma[np.ix_(R, S)] @ np.linalg.inv(Sigma[np.ix_(S, S)])
            m[R] = mu[R] + K @ (x[S] - mu[S])
            C[np.ix_(R, R)] = Sigma[np.ix_(R, R)] - K @ Sigma[np.ix_(S, R)]
        else:  # interventional: unknown features keep their own joint law
            m[R] = mu[R]
            C[np.ix_(R, R)] = Sigma[np.ix_(R, R)]
    return c + w @ m + m @ A @ m + np.trace(A @ C)


def shapley_exact(v, M):
    phi = np.zeros(M)
    for i in range(M):
        others = [j for j in range(M) if j != i]
        for k in range(M):
            for S in itertools.combinations(others, k):
                weight = math.factorial(k) * math.factorial(M - k - 1) / math.factorial(M)
                phi[i] += weight * (v(S + (i,)) - v(S))
    return phi


def shapley_by_orderings(v, M):
    phi = np.zeros(M)
    perms = list(itertools.permutations(range(M)))
    for order in perms:
        before = ()
        for i in order:
            phi[i] += v(before + (i,)) - v(before)
            before = before + (i,)
    return phi / len(perms)


def kernel_shap(v, M, coalitions, weights):
    # weighted least squares with the two end constraints eliminated:
    # phi_0 = v(empty) and sum(phi) = v(full) - v(empty)
    v0, v1 = v(()), v(tuple(range(M)))
    Z = np.array(coalitions, dtype=float)
    y = np.array([v(tuple(np.flatnonzero(z))) for z in coalitions]) - v0
    Xd = Z[:, :-1] - Z[:, [-1]]
    yd = y - Z[:, -1] * (v1 - v0)
    W = np.asarray(weights)
    b = np.linalg.solve(Xd.T @ (W[:, None] * Xd), Xd.T @ (W * yd))
    return np.append(b, (v1 - v0) - b.sum())


def shapley_kernel(M, s):
    return (M - 1) / (math.comb(M, s) * s * (M - s))


v_int = lambda S: value(S, "interventional")
v_con = lambda S: value(S, "conditional")

print("Part 1: exact Shapley values by enumerating all coalitions")
print("f(x) = %.3f, E[f(X)] = %.3f" % (f(x), v_int(())))
for name, v in [("interventional", v_int), ("conditional", v_con)]:
    phi = shapley_exact(v, M)
    print("%-14s phi = [%s]  sum = %.3f" % (name, " ".join("%+.3f" % p for p in phi), phi.sum()))
print("orderings formula gives the same interventional values:",
      np.allclose(shapley_by_orderings(v_int, M), shapley_exact(v_int, M)))
print("v({x4}) interventional %.3f, conditional %.3f" % (v_int((3,)), v_con((3,))))

print()
print("Part 2: KernelSHAP as weighted regression on all 14 coalitions")
print("Shapley kernel weight by coalition size 1, 2, 3:",
      " ".join("%.3f" % shapley_kernel(M, s) for s in range(1, M)))
coal = [z for z in itertools.product([0, 1], repeat=M) if 0 < sum(z) < M]
kw = [shapley_kernel(M, sum(z)) for z in coal]
for name, v in [("interventional", v_int), ("conditional", v_con)]:
    phi_k = kernel_shap(v, M, coal, kw)
    print("KernelSHAP, Shapley kernel, %-14s [%s]" % (name + ":", " ".join("%+.3f" % p for p in phi_k)))
Zf = np.array([(1,) + z for z in coal] + [(1,) + (0,) * M, (1,) * (M + 1)], dtype=float)
yf = np.array([v_con(tuple(np.flatnonzero(z[1:]))) for z in Zf])
b = np.linalg.lstsq(Zf, yf, rcond=None)[0]
print("equal weights, no constraints, conditional: [%s]  sum = %.3f"
      % (" ".join("%+.3f" % p for p in b[1:]), b[1:].sum()))

print()
print("Part 3: sampled KernelSHAP on a 10-feature model")
M2 = 10
rng = np.random.default_rng(1705)
w2 = rng.normal(0, 1, M2)
A2 = np.triu(rng.normal(0, 0.5, (M2, M2)), 1)
A2 = (A2 + A2.T) / 2
x2 = rng.normal(0, 1, M2)


def v2(S):
    m = np.zeros(M2)
    S = list(S)
    m[S] = x2[S]
    return w2 @ m + m @ A2 @ m  # independent standard normals, A2 has a zero diagonal


phi2 = shapley_exact(v2, M2)
print("exact: %d coalitions, sum of phi = %.4f, f(x) - E f = %.4f"
      % (2 ** M2, phi2.sum(), v2(tuple(range(M2))) - v2(())))
sizes = np.arange(1, M2)
p_size = np.array([shapley_kernel(M2, s) * math.comb(M2, s) for s in sizes])
p_size = p_size / p_size.sum()
for K in [50, 200, 1000]:
    errs = []
    for rep in range(50):
        cs = []
        for s in rng.choice(sizes, size=K, p=p_size):
            z = np.zeros(M2, dtype=int)
            z[rng.choice(M2, size=s, replace=False)] = 1
            cs.append(tuple(z))
        est = kernel_shap(v2, M2, cs, np.ones(K))
        errs.append(np.abs(est - phi2).max())
    print("K = %4d sampled coalitions: mean max error %.4f over 50 runs (|phi| up to %.3f)"
          % (K, np.mean(errs), np.abs(phi2).max()))
