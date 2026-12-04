# Two small pieces of machine-assisted science on synthetic data:
# (1) recover a planted law by brute-force symbolic regression,
# (2) choose experiments with a Gaussian-process loop versus at random.
import numpy as np

VARS = ["a", "b", "c"]


def law(a, b, c):
    return 2.5 * a * b / c ** 2


def enumerate_expressions(X, max_size):
    """Bottom-up enumeration; keep one expression per distinct output vector."""
    by_size = {1: [(v, X[:, i]) for i, v in enumerate(VARS)]}
    seen = {np.round(e, 9).tobytes() for _, e in by_size[1]}
    for size in range(2, max_size + 1):
        new = []
        for s, e in by_size.get(size - 1, []):
            cand = ("(%s)^2" % s, e * e)
            new.append(cand)
        for left in range(1, size - 1):
            right = size - 1 - left
            for s1, e1 in by_size.get(left, []):
                for s2, e2 in by_size.get(right, []):
                    new.append(("(%s*%s)" % (s1, s2), e1 * e2))
                    new.append(("(%s/%s)" % (s1, s2), e1 / e2))
                    new.append(("(%s+%s)" % (s1, s2), e1 + e2))
                    new.append(("(%s-%s)" % (s1, s2), e1 - e2))
        kept = []
        for s, e in new:
            if not np.all(np.isfinite(e)) or np.allclose(e, 0):
                continue
            key = np.round(e / np.abs(e).max(), 9).tobytes()
            if key not in seen:
                seen.add(key)
                kept.append((s, e))
        by_size[size] = kept
    return [(s, e, size) for size, items in by_size.items() for s, e in items]


def fit(exprs, y):
    """Fit y = k * g(x) for each candidate g; score with a BIC-style penalty."""
    n, rows = len(y), []
    for s, g, size in exprs:
        k = g @ y / (g @ g)
        mse = np.mean((y - k * g) ** 2)
        rows.append((n / 2 * np.log(mse) + size * np.log(n), s, k, size,
                     np.sqrt(mse) / np.sqrt(np.mean(y ** 2))))
    return sorted(rows)


def run_sr(rng, n, noise, c_range, max_size=6, show=0):
    X = np.column_stack([rng.uniform(1, 5, n), rng.uniform(1, 5, n),
                         rng.uniform(*c_range, n)])
    y = law(*X.T) * (1 + noise * rng.standard_normal(n))
    exprs = enumerate_expressions(X, max_size)
    ranked = fit(exprs, y)
    Xt = np.column_stack([rng.uniform(1, 5, 500) for _ in range(3)])
    best = ranked[0]
    ratio = eval_expr(best[1], Xt) / law(*Xt.T)
    same_form = np.std(ratio) / abs(np.mean(ratio)) < 1e-9
    pred = best[2] * eval_expr(best[1], Xt)
    truth = law(*Xt.T)
    test_err = np.sqrt(np.mean((pred - truth) ** 2) / np.mean(truth ** 2))
    for row in ranked[:show]:
        print("    score %8.1f  size %d  k=%6.3f  rel.err %.3f  %s"
              % (row[0], row[3], row[2], row[4], row[1]))
    return len(exprs), best, test_err, same_form


def eval_expr(s, X):
    env = {v: X[:, i] for i, v in enumerate(VARS)}
    return eval(s.replace("^", "**"), {"__builtins__": {}}, env)


print("1) symbolic regression: planted law y = 2.5*a*b/c^2, a,b in [1,5]")
rng = np.random.default_rng(2020)
count, best, err, _ = run_sr(rng, 200, 0.01, (1, 5), show=5)
print("  distinct expressions up to size 6: %d" % count)
print("  winner %s, k=%.3f, error on fresh wide-range data %.3f" % (best[1], best[2], err))
print("  noise and data sweep (c in [1,5]):")
for n, noise in [(200, 0.01), (200, 0.10), (200, 0.30), (20, 0.10), (20, 0.30)]:
    wins, errs = 0, []
    for rep in range(10):
        _, b, e, same = run_sr(np.random.default_rng(100 + rep), n, noise, (1, 5))
        wins += same
        errs.append(e)
    print("    n=%3d noise %3.0f%%  planted form recovered in %2d/10 runs;"
          " median error on fresh data %.3f" % (n, 100 * noise, wins, np.median(errs)))
print("  narrow range: c in [2.0,2.05] instead of [1,5], n=200, noise 5%, 10 runs:")
winners = {}
for rep in range(10):
    _, b, e, same = run_sr(np.random.default_rng(300 + rep), 200, 0.05, (2.0, 2.05),
                           show=3 if rep == 0 else 0)
    winners.setdefault(b[1], []).append(e)
    if rep == 0:
        print("    (first run's top three shown above)")
for form, errs in sorted(winners.items(), key=lambda kv: -len(kv[1])):
    print("    winner %-16s in %2d/10 runs; median error for c in [1,5]: %.3f"
          % (form, len(errs), np.median(errs)))


def gp_posterior(xs, ys, grid, length=0.08, sig_n=0.05):
    k = lambda u, v: np.exp(-0.5 * (u[:, None] - v[None, :]) ** 2 / length ** 2)
    K = k(xs, xs) + sig_n ** 2 * np.eye(len(xs))
    Ks = k(grid, xs)
    alpha = np.linalg.solve(K, ys - ys.mean())
    mu = ys.mean() + Ks @ alpha
    v = np.linalg.solve(K, Ks.T)
    var = np.clip(1 - np.sum(Ks * v.T, axis=1), 1e-12, None)
    return mu, np.sqrt(var)


def response(x):
    return 0.6 * np.exp(-((x - 0.25) / 0.12) ** 2) + np.exp(-((x - 0.78) / 0.04) ** 2)


print("\n2) choosing experiments: 1-D yield curve, best yield %.3f at x=0.78, noise sd 0.05"
      % response(np.linspace(0, 1, 2001)).max())
grid = np.linspace(0, 1, 401)
true_best = response(grid).max()
budget, reps = 25, 50
found = {"random": [], "GP + UCB": []}
reach = {"random": [], "GP + UCB": []}
for rep in range(reps):
    rng = np.random.default_rng(500 + rep)
    start = list(rng.uniform(0, 1, 3))
    for name in found:
        xs = list(start)
        ys = [response(x) + 0.05 * rng.standard_normal() for x in xs]
        while len(xs) < budget:
            if name == "random":
                x = rng.uniform(0, 1)
            else:
                mu, sd = gp_posterior(np.array(xs), np.array(ys), grid)
                x = grid[np.argmax(mu + 2.0 * sd)]
            xs.append(x)
            ys.append(response(x) + 0.05 * rng.standard_normal())
        true_vals = response(np.array(xs))
        found[name].append(true_vals.max() / true_best)
        hit = np.flatnonzero(true_vals >= 0.95 * true_best)
        reach[name].append(hit[0] + 1 if len(hit) else np.inf)
for name in found:
    r = np.array(reach[name])
    print("  %-9s mean best/true after %d runs %.3f; reached 95%% of optimum in %2d/%d;"
          " median runs to reach %s"
          % (name, budget, np.mean(found[name]), np.isfinite(r).sum(), reps,
             "%.0f" % np.median(r) if np.isfinite(np.median(r)) else "never"))
