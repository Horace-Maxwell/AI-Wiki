# Materials discovery on synthetic data: (1) a formation-energy model that looks
# accurate but misjudges stability on the convex hull; (2) an active-learning
# loop with a Gaussian process versus random choice under a fixed budget.
# Every material, energy and property here is synthetic.
import math

import numpy as np

rng = np.random.default_rng(2019)

# ---- Part 1: formation energy versus stability in binary A-B systems ----
N_SYS = 60
XS = np.arange(1, 10) / 10  # candidate compositions A(1-x)B(x)
d = rng.uniform(0.3, 1.2, N_SYS)  # a per-system descriptor, e.g. a size or charge mismatch
depth = 1.0 * d + rng.normal(0, 0.08, N_SYS)
skew = rng.normal(0, 0.15, N_SYS)
delta = rng.normal(0, 0.06, (N_SYS, len(XS)))  # compound-specific part of the energy
hint = delta + rng.normal(0, 0.06, delta.shape)  # a noisy descriptor of that part
E_true = np.array([-4 * depth[i] * XS * (1 - XS) * (1 + skew[i] * (XS - 0.5))
                   for i in range(N_SYS)]) + delta


def hull_distance(E):
    # energy above the lower convex hull of (0,0), (x, E), (1,0); 0 means stable
    xs = np.concatenate([[0.0], XS, [1.0]])
    es = np.concatenate([[0.0], E, [0.0]])
    hull = [0]
    for i in range(1, len(xs)):
        while len(hull) >= 2:
            a, b = hull[-2], hull[-1]
            cross = (xs[b] - xs[a]) * (es[i] - es[a]) - (es[b] - es[a]) * (xs[i] - xs[a])
            if cross <= 0:
                hull.pop()
            else:
                break
        hull.append(i)
    return es[1:-1] - np.interp(XS, xs[hull], es[hull])


train_sys, test_sys = np.arange(45), np.arange(45, 60)


def features(i):
    u = XS * (1 - XS)
    return np.column_stack([u * d[i], u, u * (XS - 0.5) * d[i], np.ones(len(XS)), hint[i]])


F_tr = np.vstack([features(i) for i in train_sys])
coef = np.linalg.lstsq(F_tr, E_true[train_sys].ravel(), rcond=None)[0]
E_pred = np.array([features(i) @ coef for i in range(N_SYS)])

t = test_sys
above_true = np.array([hull_distance(E_true[i]) for i in t])
above_pred = np.array([hull_distance(E_pred[i]) for i in t])
stable_true, stable_pred = above_true < 1e-9, above_pred < 1e-9
tp = np.sum(stable_true & stable_pred)
print(f"test systems {len(t)}, candidate compounds {stable_true.size}")
print(f"mean |formation energy| {np.abs(E_true[t]).mean():.3f} eV/atom, "
      f"model MAE {np.abs(E_pred[t] - E_true[t]).mean():.3f} eV/atom")
print(f"mean energy above hull (true) {above_true.mean():.3f} eV/atom, "
      f"model MAE on it {np.abs(above_pred - above_true).mean():.3f} eV/atom")
print(f"truly stable {stable_true.sum()}, predicted stable {stable_pred.sum()}, "
      f"both {tp}, false positives {stable_pred.sum() - tp}, missed {stable_true.sum() - tp}")
print(f"stability accuracy {np.mean(stable_true == stable_pred):.3f}, "
      f"always-'unstable' baseline {np.mean(~stable_true):.3f}")

# ---- Part 2: choosing experiments with a Gaussian process ----
g = 30
pool = np.array([(i / g, j / g, 1 - (i + j) / g)
                 for i in range(g + 1) for j in range(g + 1 - i)])
centres = np.array([[0.2, 0.2, 0.6], [0.6, 0.3, 0.1], [0.1, 0.7, 0.2]])
heights, widths = np.array([0.7, 1.0, 0.8]), np.array([0.12, 0.06, 0.10])
dist2 = ((pool[:, None, :] - centres[None]) ** 2).sum(-1)
prop = (heights * np.exp(-dist2 / (2 * widths ** 2))).sum(1)
top_set = set(np.argsort(-prop)[:5].tolist())
NOISE, ELL, START, REPEATS = 0.02, 0.15, 5, 30


def k(a, b):
    return np.exp(-((a[:, None] - b[None]) ** 2).sum(-1) / (2 * ELL ** 2))


def gp(idx, yobs):
    Kx = k(pool[idx], pool[idx]) + NOISE ** 2 * np.eye(len(idx))
    Ks = k(pool, pool[idx])
    m0 = yobs.mean()
    alpha = np.linalg.solve(Kx, yobs - m0)
    mu = m0 + Ks @ alpha
    var = 1.0 - np.einsum("ij,ji->i", Ks, np.linalg.solve(Kx, Ks.T))
    return mu, np.sqrt(np.maximum(var, 1e-12))


def phi(z):
    return np.exp(-z ** 2 / 2) / np.sqrt(2 * np.pi)


def Phi(z):
    return 0.5 * (1 + np.array([math.erf(v) for v in z / np.sqrt(2)]))


def run(policy, seed, budget):
    r = np.random.default_rng(seed)
    idx = list(r.choice(len(pool), START, replace=False))
    yobs = list(prop[idx] + r.normal(0, NOISE, START))
    while len(idx) < START + budget:
        free = np.setdiff1d(np.arange(len(pool)), idx)
        if policy == "random":
            nxt = r.choice(free)
        else:
            mu, sd = gp(np.array(idx), np.array(yobs))
            best = max(yobs)
            if policy == "greedy":
                score = mu
            else:
                z = (mu - best) / sd
                score = (mu - best) * Phi(z) + sd * phi(z)
            nxt = free[np.argmax(score[free])]
        idx.append(nxt)
        yobs.append(prop[nxt] + r.normal(0, NOISE))
    found_best = prop[idx].max() / prop.max()
    hit = [n + 1 for n, i in enumerate(idx) if i in top_set]
    return found_best, len(top_set & set(idx)), (hit[0] if hit else None)


print(f"candidate pool {len(pool)} compositions, {START} random starting experiments, "
      f"{REPEATS} repeats; 'first top-5' counts all experiments incl. the start")
for budget in [25, 40]:
    for policy in ["random", "greedy", "expected improvement"]:
        out = [run(policy, s, budget) for s in range(REPEATS)]
        best = np.array([o[0] for o in out])
        ntop = np.array([o[1] for o in out])
        first = [o[2] for o in out if o[2] is not None]
        print(f"budget {budget}  {policy:21s} best found {best.mean():.3f} of max, "
              f"runs reaching a top-5 candidate {np.mean(ntop > 0):.2f}, "
              f"mean top-5 found {ntop.mean():.2f}, "
              f"median experiments to first top-5 "
              f"{np.median(first) if first else float('nan'):.0f}")
