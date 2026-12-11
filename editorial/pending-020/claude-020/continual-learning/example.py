import numpy as np

# Synthetic continual learning with a small MLP (2 inputs, 32 tanh units,
# softmax output). Three tasks arrive one after another; only the current
# task's data is used, except by replay (a small buffer of old examples)
# and joint training (all data so far, an upper-bound reference).

H, EPOCHS, BATCH, LR = 32, 20, 32, 0.1
N_TRAIN, N_TEST = 400, 1000


def domain_task(rng, k, n):
    # same two labels in every task; each task lives in its own region
    centres = [(-3.0, 0.0), (3.0, 0.0), (0.0, 3.0)]
    x = rng.normal(0.0, 0.8, (n, 2)) + np.array(centres[k])
    rel = x - np.array(centres[k])
    rule = [rel[:, 1] > 0, rel[:, 1] < 0, rel[:, 0] > 0][k]
    return x, rule.astype(int)


def class_task(rng, k, n):
    # task k introduces two new classes (2k and 2k+1), six classes in all
    y = 2 * k + rng.integers(0, 2, n)
    ang = y * np.pi / 3.0
    x = 3.0 * np.c_[np.cos(ang), np.sin(ang)] + rng.normal(0.0, 0.6, (n, 2))
    return x, y


def init(rng, c):
    return {"W1": rng.normal(0, 0.5, (2, H)), "b1": np.zeros(H),
            "W2": rng.normal(0, 0.5, (H, c)), "b2": np.zeros(c)}


def forward(p, x, c=None):
    # c: if given, only the first c output units are active (others masked)
    h = np.tanh(x @ p["W1"] + p["b1"])
    z = h @ p["W2"] + p["b2"]
    if c is not None:
        z[:, c:] = -np.inf
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return h, e / e.sum(1, keepdims=True)


def grads(p, x, y, c=None):
    h, pr = forward(p, x, c)
    d = pr.copy()
    d[np.arange(len(y)), y] -= 1.0
    d /= len(y)
    dh = (d @ p["W2"].T) * (1 - h ** 2)
    return {"W1": x.T @ dh, "b1": dh.sum(0), "W2": h.T @ d, "b2": d.sum(0)}


def fisher_diag(p, x, c=None):
    # expected Fisher under the model's own predictive distribution
    h, pr = forward(p, x, c)
    f = {k: np.zeros_like(v) for k, v in p.items()}
    for c in range(pr.shape[1]):
        g = -pr.copy()
        g[:, c] += 1.0
        dh = (g @ p["W2"].T) * (1 - h ** 2)
        w = pr[:, c][:, None]
        f["W2"] += (w[:, :, None] * (h[:, :, None] * g[:, None, :]) ** 2).mean(0)
        f["b2"] += (w * g ** 2).mean(0)
        f["W1"] += (w[:, :, None] * (x[:, :, None] * dh[:, None, :]) ** 2).mean(0)
        f["b1"] += (w * dh ** 2).mean(0)
    return f


def accuracy(p, x, y, c=None):
    return float(np.mean(forward(p, x, c)[1].argmax(1) == y))


def run(make_task, n_classes, method, lam=0.0, mem=0, seed=0, mask=False):
    # mask=True (class stream only): while learning task t, only the units of
    # the classes seen so far (0 .. 2t+1) are active, as in van de Ven & Tolias
    rng = np.random.default_rng(seed)
    data_rng = np.random.default_rng(100)
    train = [make_task(data_rng, k, N_TRAIN) for k in range(3)]
    test = [make_task(data_rng, k, N_TEST) for k in range(3)]
    p = init(rng, n_classes)
    anchors, buf_x, buf_y = [], [], []
    R = np.zeros((3, 3))
    snaps = []
    for t in range(3):
        c = 2 * t + 2 if mask else None
        if method == "joint":
            x = np.vstack([train[k][0] for k in range(t + 1)])
            y = np.concatenate([train[k][1] for k in range(t + 1)])
        else:
            x, y = train[t]
        for _ in range(EPOCHS):
            order = rng.permutation(len(y))
            for s in range(0, len(y), BATCH):
                idx = order[s:s + BATCH]
                g = grads(p, x[idx], y[idx], c)
                if method == "replay" and buf_x:
                    bx, by = np.vstack(buf_x), np.concatenate(buf_y)
                    j = rng.integers(0, len(by), BATCH)
                    gr = grads(p, bx[j], by[j], c)
                    g = {k: 0.5 * g[k] + 0.5 * gr[k] for k in g}
                if method == "ewc" and anchors:
                    # gradient step on the task loss, then an exact (implicit)
                    # step on the quadratic penalty, stable for any lambda
                    new = {}
                    for k in p:
                        fsum = sum(f[k] for _, f in anchors)
                        fth = sum(f[k] * th[k] for th, f in anchors)
                        new[k] = (p[k] - LR * g[k] + LR * lam * fth) / (1 + LR * lam * fsum)
                    p = new
                else:
                    p = {k: p[k] - LR * g[k] for k in p}
        if method == "ewc":
            fis = fisher_diag(p, train[t][0][:200], c)
            anchors.append(({k: v.copy() for k, v in p.items()}, fis))
        if method == "replay":
            keep = rng.choice(N_TRAIN, mem, replace=False)
            buf_x.append(train[t][0][keep])
            buf_y.append(train[t][1][keep])
        R[t] = [accuracy(p, *test[k], c) for k in range(3)]
        snaps.append(p)
    return R, snaps, anchors, train


def report(name, make_task, c, method, **kw):
    # seed 0: full accuracy matrix; seeds 0-2: mean (min-max) of ACC
    runs = [run(make_task, c, method, seed=sd, **kw)[0] for sd in range(3)]
    R = runs[0]
    bwt = np.mean([R[2, i] - R[i, i] for i in range(2)])
    rows = " | ".join(" ".join(f"{v:.2f}" for v in R[t]) for t in range(3))
    accs = [r[2].mean() for r in runs]
    print(f"  {name:19s} {rows} | ACC {accs[0]:.3f} BWT {bwt:+.3f} |"
          f" ACC 3 seeds {np.mean(accs):.3f} ({min(accs):.3f}-{max(accs):.3f})")


STREAMS = [("domain-incremental (2 shared labels)", domain_task, 2),
           ("class-incremental (6 classes, 2 per task)", class_task, 6)]
for title, make_task, c in STREAMS:
    print(title)
    print("  accuracy on tasks 1 2 3 after task 1 | after task 2 | after task 3")
    report("fine-tuning", make_task, c, "plain")
    for lam in [1.0, 10.0, 100.0, 1000.0, 10000.0]:
        report(f"EWC lambda={lam:g}", make_task, c, "ewc", lam=lam)
    for mem in [5, 20, 100]:
        report(f"replay {mem}/task", make_task, c, "replay", mem=mem)
    report("joint (all so far)", make_task, c, "joint")
    print()

# hand-checkable EWC penalty: lambda/2 * sum F_i (theta_i - theta*_i)^2
F = np.array([4.0, 0.25])
d = np.array([0.5, 2.0])
print("EWC penalty, lambda=2, F=(4, 0.25), shift=(0.5, 2):",
      f"{2.0 / 2 * np.sum(F * d ** 2):.2f}")


# ---- audit diagnostics (added 2026-12-06) ----
def loss(p, x, y):
    return float(-np.mean(np.log(forward(p, x)[1][np.arange(len(y)), y])))


def flat(p):
    return np.concatenate([p[k].ravel() for k in ("W1", "b1", "W2", "b2")])


def fisher_full(p, x):
    # same expected Fisher as fisher_diag, but keeping the off-diagonal terms
    h, pr = forward(p, x)
    n, F = len(x), 0.0
    for c in range(pr.shape[1]):
        g = -pr.copy()
        g[:, c] += 1.0
        dh = (g @ p["W2"].T) * (1 - h ** 2)
        J = np.hstack([(x[:, :, None] * dh[:, None, :]).reshape(n, -1), dh,
                       (h[:, :, None] * g[:, None, :]).reshape(n, -1), g])
        F = F + (J * pr[:, c:c + 1]).T @ J / n
    return F


print()
print("audit (a): seed 0, EWC, task-1 training loss after task 2 minus at theta*_1,")
print("  vs EWC's quadratic estimate 1/2 d'Fd (d = theta - theta*_1; F on the 200 Fisher points)")
for title, make_task, c in STREAMS:
    for lam in [100.0, 1000.0]:
        R, snaps, anchors, train = run(make_task, c, "ewc", lam=lam)
        th, f = anchors[0]
        x, y = train[0]
        d = flat(snaps[1]) - flat(th)
        print(f"  {title.split()[0]:19s} lambda={lam:<5g} |d| {np.linalg.norm(d):.2f}"
              f"  actual rise {loss(snaps[1], x, y) - loss(th, x, y):.3f}"
              f"  diagonal-F estimate {0.5 * np.sum(flat(f) * d ** 2):.3f}"
              f"  full-F estimate {0.5 * d @ fisher_full(th, x[:200]) @ d:.3f}")
print("audit (b): class stream, fine-tuning, after task 3: share of task-1 and task-2 test points")
shares = []
for sd in range(3):
    R, snaps, anchors, train = run(class_task, 6, "plain", seed=sd)
    data_rng = np.random.default_rng(100)
    [class_task(data_rng, k, N_TRAIN) for k in range(3)]
    test = [class_task(data_rng, k, N_TEST) for k in range(3)]
    xo = np.vstack([test[0][0], test[1][0]])
    shares.append(np.mean(forward(snaps[2], xo)[1].argmax(1) >= 4))
print("  predicted as a task-3 class, seeds 0-2: " + " ".join(f"{v:.3f}" for v in shares))
print("audit (c): class stream, only the units of classes seen so far active (van de Ven & Tolias)")
report("fine-tuning", class_task, 6, "plain", mask=True)
for lam in [10.0, 100.0, 1000.0]:
    report(f"EWC lambda={lam:g}", class_task, 6, "ewc", lam=lam, mask=True)
