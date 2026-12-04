# Inter-annotator agreement by hand: percent agreement, Cohen's kappa, Scott's pi,
# Fleiss' kappa and Krippendorff's alpha. The first block re-checks worked examples
# printed in the sources; everything after it uses small synthetic data.
import numpy as np

rng = np.random.default_rng(44)


def two_coder(table):
    t = np.asarray(table, float)
    n = t.sum()
    ao = np.trace(t) / n
    rows, cols = t.sum(1) / n, t.sum(0) / n
    ae_kappa = float(rows @ cols)  # each coder keeps their own label shares
    pooled = (rows + cols) / 2
    ae_pi = float(pooled @ pooled)  # one shared label distribution
    return ao, (ao - ae_kappa) / (1 - ae_kappa), (ao - ae_pi) / (1 - ae_pi)


def weighted_kappa(table, d):
    t = np.asarray(table, float)
    n = t.sum()
    do = (t * d).sum() / n
    de = (np.outer(t.sum(1), t.sum(0)) * d).sum() / n ** 2
    return 1 - do / de


def fleiss(counts):
    c = np.asarray(counts, float)  # items x categories, each row sums to the number of raters
    m = c.sum(1)[0]
    ao = ((c * (c - 1)).sum(1) / (m * (m - 1))).mean()
    p = c.sum(0) / c.sum()
    ae = float(p @ p)
    return ao, (ao - ae) / (1 - ae)


def alpha(units, metric="nominal"):
    # units: list of lists of values given to each unit; missing ratings are simply absent
    vals = sorted({v for u in units for v in u})
    idx = {v: i for i, v in enumerate(vals)}
    o = np.zeros((len(vals), len(vals)))
    for u in units:
        mu = len(u)
        if mu < 2:
            continue  # a lone value cannot be paired
        for a in range(mu):
            for b in range(mu):
                if a != b:
                    o[idx[u[a]], idx[u[b]]] += 1 / (mu - 1)
    nc = o.sum(1)
    n = nc.sum()
    v = np.array(vals, float)
    if not isinstance(metric, str):
        d = np.asarray(metric, float)
    elif metric == "nominal":
        d = 1.0 - np.eye(len(vals))
    elif metric == "interval":
        d = (v[:, None] - v[None, :]) ** 2
    return 1 - (n - 1) * (o * d).sum() / (np.outer(nc, nc) * d).sum()


print("checks against worked examples in the sources:")
ao, k, p = two_coder([[20, 20], [10, 50]])
print("  Artstein & Poesio Table 1: Ao %.2f  kappa %.3f  pi %.3f" % (ao, k, p))
t4 = [[46, 6, 0], [0, 32, 0], [0, 6, 10]]
w4 = np.array([[0, 1, 0.5], [1, 0, 0.5], [0.5, 0.5, 0]])
ao, k, p = two_coder(t4)
units4 = [[a, b] for a in range(3) for b in range(3) for _ in range(t4[a][b])]
print("  Artstein & Poesio Table 4: Ao %.2f  kappa %.4f  pi %.4f  weighted alpha %.4f  weighted kappa %.4f"
      % (ao, k, p, alpha(units4, w4), weighted_kappa(t4, w4)))
K = [[1, 1, None, 1], [2, 2, 3, 2], [3, 3, 3, 3], [3, 3, 3, 3], [2, 2, 2, 2], [1, 2, 3, 4], [4, 4, 4, 4],
     [1, 1, 2, 1], [2, 2, 2, 2], [None, 5, 5, 5], [None, None, 1, 1], [None, 3, None, None]]
K = [[v for v in u if v is not None] for u in K]
print("  Krippendorff section C/D data (7 of 48 values missing): nominal alpha %.3f  interval alpha %.3f"
      % (alpha(K), alpha(K, "interval")))

# 1. Percent agreement depends on how common each label is.
print()
print("two synthetic annotators, 100 items each, both 91% raw agreement:")
for name, t in (("balanced labels", [[45, 5], [4, 46]]), ("rare positive  ", [[90, 5], [4, 1]])):
    ao, k, p = two_coder(t)
    print("  %s table %s  Ao %.2f  kappa %.3f  pi %.3f" % (name, t, ao, k, p))

# 2. Same raw agreement, different marginal imbalance.
print()
print("same Ao = 0.60, different disagreement pattern:")
for name, t in (("symmetric disagreements ", [[40, 20], [20, 20]]), ("one-sided disagreements", [[40, 35], [5, 20]])):
    ao, k, p = two_coder(t)
    print("  %s table %s  Ao %.2f  kappa %.3f  pi %.3f" % (name, t, ao, k, p))

# 3. Five raters, three labels, 40 items: Fleiss' kappa and alpha.
true = rng.choice(3, 40, p=[0.5, 0.3, 0.2])
ratings = np.where(rng.uniform(size=(40, 5)) < 0.75, true[:, None], rng.integers(0, 3, (40, 5)))
counts = np.stack([(ratings == c).sum(1) for c in range(3)], 1)
ao, fk = fleiss(counts)
units = [list(r) for r in ratings]
print()
print("5 synthetic raters, 40 items, 3 labels (each rater copies the true label 75% of the time):")
print("  mean pairwise agreement %.3f  Fleiss' kappa %.3f  Krippendorff's alpha %.3f" % (ao, fk, alpha(units)))
lo, hi = np.percentile([alpha([units[i] for i in rng.integers(0, 40, 40)]) for _ in range(1000)], [2.5, 97.5])
print("  bootstrap 95%% interval for alpha over items: %.3f to %.3f" % (lo, hi))

# 4. Missing ratings: drop 30% of them at random and recompute alpha.
mask = rng.uniform(size=ratings.shape) < 0.7
sparse = [list(r[m]) for r, m in zip(ratings, mask)]
print("  after dropping %d of 200 ratings at random: alpha %.3f (units with fewer than 2 ratings skipped: %d)"
      % ((~mask).sum(), alpha(sparse), sum(len(u) < 2 for u in sparse)))

# 5. Ordinal 1-5 scores: near misses count as full disagreements under the nominal metric.
quality = rng.integers(1, 6, 60)
scores = np.clip(quality[:, None] + rng.choice([-1, 0, 0, 0, 1], (60, 3)), 1, 5)
su = [list(r) for r in scores]
print()
print("3 synthetic raters scoring 60 items on a 1-5 scale, errors of at most one step:")
print("  exact agreement (all pairs) %.3f  nominal alpha %.3f  interval alpha %.3f"
      % (fleiss(np.stack([(scores == c).sum(1) for c in range(1, 6)], 1))[0], alpha(su), alpha(su, "interval")))
