import numpy as np

rng = np.random.default_rng(20)
N_TRAIN, N_TEST, MU = 200, 2000, 1.5
CORNER = np.array([-4.0, 4.0])
RADIUS = 3.5


def make(n):
    x = np.vstack([rng.normal([-MU, 0.0], 1.0, (n, 2)),
                   rng.normal([MU, 0.0], 1.0, (n, 2))])
    return x, np.r_[-np.ones(n), np.ones(n)]


def fit(x, y, lam=0.01, iters=25):
    a = np.c_[x, np.ones(len(x))]
    w = np.zeros(3)
    reg = lam * np.diag([1.0, 1.0, 0.0])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(y * (a @ w)))
        g = -(a * (y * p)[:, None]).mean(0) + reg @ w
        h = (a * (p * (1 - p))[:, None]).T @ a / len(x) + reg
        w -= np.linalg.solve(h, g)
    return w


def predict(w, x):
    return np.sign(np.c_[x, np.ones(len(x))] @ w)


def acc(w, x, y):
    return float(np.mean(predict(w, x) == y))


def robust_keep(x, y):
    # per labelled class: median centre, MAD scale, drop points beyond RADIUS
    keep = np.ones(len(y), bool)
    for c in (-1.0, 1.0):
        m = y == c
        med = np.median(x[m], axis=0)
        mad = 1.4826 * np.median(np.abs(x[m] - med), axis=0)
        d = np.sqrt((((x[m] - med) / mad) ** 2).sum(1))
        keep[np.where(m)[0][d > RADIUS]] = False
    return keep


def flip_random(x, y, k):
    y = y.copy()
    y[rng.choice(len(y), k, replace=False)] *= -1
    return x, y, np.zeros(len(y), bool)


def flip_far(x, y, k, w):
    # flips the k points the clean model w is most confident about
    y = y.copy()
    idx = np.argsort(-(y * (np.c_[x, np.ones(len(x))] @ w)))[:k]
    bad = np.zeros(len(y), bool)
    bad[idx] = True
    y[idx] *= -1
    return x, y, bad


def inject(x, y, k, point, label):
    # adds k near-copies of one chosen point with the chosen label
    xp = np.vstack([x, np.tile(point, (k, 1)) + rng.normal(0, 0.05, (k, 2))])
    return xp, np.r_[y, np.full(k, label)], np.r_[np.zeros(len(y), bool), np.ones(k, bool)]


xtr, ytr = make(N_TRAIN)
xte, yte = make(N_TEST)
n = len(ytr)
w0 = fit(xtr, ytr)
print("Synthetic 2-D data: two Gaussian classes, 400 training and 4000 test points")
print(f"clean logistic regression: test accuracy {acc(w0, xte, yte):.3f}")

print("\n1) Availability poisoning: budget k = rate x 400 training points")
print("rate | random flip | far flip | injected at corner | injected, after filter")
for rate in [0.0, 0.05, 0.10, 0.20, 0.30]:
    k = int(round(rate * n))
    row = []
    for x, y, bad in [flip_random(xtr, ytr, k), flip_far(xtr, ytr, k, w0),
                      inject(xtr, ytr, k, CORNER, 1.0)]:
        row.append(acc(fit(x, y), xte, yte))
    keep = robust_keep(x, y)
    row.append(acc(fit(x[keep], y[keep]), xte, yte))
    print(f"{rate:.2f} |    {row[0]:.3f}    |  {row[1]:.3f}   |       {row[2]:.3f}        |   {row[3]:.3f}")

print("\n2) Robust-statistics filter (median and MAD per class, radius 3.5)")
cases = [("far flip, rate 0.20", flip_far(xtr, ytr, 80, w0)),
         ("corner injection, rate 0.20", inject(xtr, ytr, 80, CORNER, 1.0)),
         ("corner injection, rate 0.30", inject(xtr, ytr, 120, CORNER, 1.0))]
for name, (x, y, bad) in cases:
    keep = robust_keep(x, y)
    print(f"{name}: poisons removed {int((bad & ~keep).sum())}/{int(bad.sum())}, "
          f"clean points removed {int((~bad & ~keep).sum())}/{int((~bad).sum())}, "
          f"accuracy {acc(fit(x, y), xte, yte):.3f} -> {acc(fit(x[keep], y[keep]), xte, yte):.3f}")
print(f"share of poisons among points labelled +1 at rate 0.30: {120 / (200 + 120):.3f}")

med = np.median(xtr[ytr == 1], axis=0)
mad = 1.4826 * np.median(np.abs(xtr[ytr == 1] - med), axis=0)
u = np.array([-1.0, 1.0]) / np.sqrt(2.0)
edge = med + 0.95 * RADIUS * mad * u
x, y, bad = inject(xtr, ytr, 80, edge, 1.0)
keep = robust_keep(x, y)
print(f"filter-aware injection at ({edge[0]:.2f}, {edge[1]:.2f}), rate 0.20: poisons removed "
      f"{int((bad & ~keep).sum())}/80, accuracy {acc(fit(x, y), xte, yte):.3f} -> "
      f"{acc(fit(x[keep], y[keep]), xte, yte):.3f}")

print("\n3) Targeted poisoning: copies of a class -1 point, labelled +1, added until it flips")
print("target point  | distance to clean boundary | poisons needed | test accuracy | filter removes")
for t in [(-0.4, 2.0), (-0.5, 1.0), (-0.5, 0.0), (-1.0, 0.5)]:
    t = np.array(t)
    dist = abs(np.r_[t, 1.0] @ w0) / np.linalg.norm(w0[:2])
    for k in range(1, 81):
        x, y, bad = inject(xtr, ytr, k, t, 1.0)
        w = fit(x, y)
        if predict(w, t[None])[0] > 0:
            keep = robust_keep(x, y)
            print(f"({t[0]:+.1f}, {t[1]:+.1f})  |          {dist:.2f}              |  {k:2d} ({k / n:.1%})  "
                  f"|     {acc(w, xte, yte):.3f}     |   {int((bad & ~keep).sum())}/{k}")
            break
    else:
        print(f"({t[0]:+.1f}, {t[1]:+.1f})  |          {dist:.2f}              |  not flipped with 80")
