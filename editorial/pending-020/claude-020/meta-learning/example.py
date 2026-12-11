import numpy as np

# Synthetic few-shot sine regression (task family as in the MAML paper):
# y = A sin(x - phase), A in [0.1, 5], phase in [0, pi], x in [-5, 5].
# Model: MLP 1-40-40-1 with ReLU; inputs are divided by 5 before the first
# layer. Everything is vectorised over tasks.

H = 40
K = 5            # support points per task (shots)
NQ = 10          # query points per task during meta-training
ALPHA = 0.03     # inner-loop step size during meta-training (one step)


def sample_tasks(rng, n):
    amp = rng.uniform(0.1, 5.0, n)
    phase = rng.uniform(0.0, np.pi, n)
    return amp, phase


def sample_xy(rng, amp, phase, m):
    x = rng.uniform(-5.0, 5.0, (len(amp), m, 1))
    y = amp[:, None, None] * np.sin(x - phase[:, None, None])
    return x, y


def init_params(rng):
    return {
        "W1": rng.normal(0, np.sqrt(2.0 / 1), (1, H)), "b1": np.zeros(H),
        "W2": rng.normal(0, np.sqrt(2.0 / H), (H, H)), "b2": np.zeros(H),
        "W3": rng.normal(0, np.sqrt(1.0 / H), (H, 1)), "b3": np.zeros(1),
    }


def tile(p, t):
    return {k: np.repeat(v[None], t, axis=0) for k, v in p.items()}


def loss_and_grad(p, x, y):
    # p: per-task parameters with a leading task axis; x, y: (T, N, 1)
    x = x / 5.0
    a1 = x @ p["W1"] + p["b1"][:, None, :]
    h1 = np.maximum(a1, 0.0)
    a2 = h1 @ p["W2"] + p["b2"][:, None, :]
    h2 = np.maximum(a2, 0.0)
    out = h2 @ p["W3"] + p["b3"][:, None, :]
    err = out - y
    n = x.shape[1]
    loss = np.mean(err ** 2, axis=(1, 2))
    d = 2.0 * err / n
    g = {"W3": h2.transpose(0, 2, 1) @ d, "b3": d.sum(1)}
    d2 = (d @ p["W3"].transpose(0, 2, 1)) * (a2 > 0)
    g["W2"] = h1.transpose(0, 2, 1) @ d2
    g["b2"] = d2.sum(1)
    d1 = (d2 @ p["W2"].transpose(0, 2, 1)) * (a1 > 0)
    g["W1"] = x.transpose(0, 2, 1) @ d1
    g["b1"] = d1.sum(1)
    return loss, g


def adapt(p, x, y, lr, steps):
    for _ in range(steps):
        _, g = loss_and_grad(p, x, y)
        p = {k: p[k] - lr * g[k] for k in p}
    return p


class Adam:
    def __init__(self, p, lr=1e-3):
        self.lr, self.t = lr, 0
        self.m = {k: np.zeros_like(v) for k, v in p.items()}
        self.v = {k: np.zeros_like(v) for k, v in p.items()}

    def step(self, p, g):
        self.t += 1
        c1, c2 = 1 - 0.9 ** self.t, 1 - 0.999 ** self.t
        for k in p:
            self.m[k] = 0.9 * self.m[k] + 0.1 * g[k]
            self.v[k] = 0.999 * self.v[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - self.lr * (self.m[k] / c1) / (np.sqrt(self.v[k] / c2) + 1e-8)


def pretrain_pooled(seed, iters, tasks_per_batch):
    rng = np.random.default_rng(seed)
    p = init_params(rng)
    opt = Adam(p)
    for _ in range(iters):
        amp, ph = sample_tasks(rng, tasks_per_batch)
        x, y = sample_xy(rng, amp, ph, K + NQ)
        # all points of all sampled tasks pooled into one regression batch
        _, g = loss_and_grad(tile(p, 1), x.reshape(1, -1, 1), y.reshape(1, -1, 1))
        opt.step(p, {k: v[0] for k, v in g.items()})
    return p


def fomaml(seed, iters, tasks_per_batch):
    rng = np.random.default_rng(seed)
    p = init_params(rng)
    opt = Adam(p)
    for _ in range(iters):
        amp, ph = sample_tasks(rng, tasks_per_batch)
        x, y = sample_xy(rng, amp, ph, K + NQ)
        fast = adapt(tile(p, tasks_per_batch), x[:, :K], y[:, :K], ALPHA, 1)
        _, g = loss_and_grad(fast, x[:, K:], y[:, K:])
        # first-order approximation: the query gradient at the adapted
        # parameters is used as the meta-gradient (no second derivatives)
        opt.step(p, {k: v.mean(0) for k, v in g.items()})
    return p


def evaluate(p, amp, ph, xs, ys, xq, yq, lr, steps_list):
    t = len(amp)
    fast = tile(p, t)
    out, done = {}, 0
    for s in steps_list:
        fast = adapt(fast, xs, ys, lr, s - done)
        done = s
        out[s] = loss_and_grad(fast, xq, yq)[0]
    return out


# --- Part 1: first-order vs full MAML gradient on a 1-D quadratic ---
print("Part 1: one-step MAML on L(theta) = h/2 (theta - c)^2")
h, c, theta, alpha = 4.0, 1.0, 3.0, 0.1
theta_prime = theta - alpha * h * (theta - c)
full = (1 - alpha * h) ** 2 * h * (theta - c)
first_order = (1 - alpha * h) * h * (theta - c)
eps = 1e-6
f = lambda t: 0.5 * h * (t - alpha * h * (t - c) - c) ** 2
numeric = (f(theta + eps) - f(theta - eps)) / (2 * eps)
print(f"theta' = {theta_prime:.3f}")
print(f"full meta-gradient   = {full:.4f}  (finite difference {numeric:.4f})")
print(f"first-order estimate = {first_order:.4f}  (ratio {first_order / full:.3f})")

# --- Part 2: sine-wave few-shot regression ---
ITERS, BATCH = 8000, 10
p_scratch = init_params(np.random.default_rng(1))
p_pool = pretrain_pooled(2, ITERS, BATCH)
p_maml = fomaml(3, ITERS, BATCH)
models = [("scratch", p_scratch), ("pooled pretraining", p_pool),
          ("first-order MAML", p_maml)]

rng_val, rng_test = np.random.default_rng(10), np.random.default_rng(11)


def make_eval_set(rng, n_tasks, k):
    amp, ph = sample_tasks(rng, n_tasks)
    xs, ys = sample_xy(rng, amp, ph, k)
    xq, yq = sample_xy(rng, amp, ph, 100)
    return amp, ph, xs, ys, xq, yq


val = make_eval_set(rng_val, 200, K)
test = make_eval_set(rng_test, 500, K)
print()
print(f"Part 2: sine regression, meta-training {ITERS} iterations x {BATCH} tasks")
print(f"mean squared amplitude/2 on test tasks (MSE of predicting 0): "
      f"{np.mean(test[0] ** 2) / 2:.3f}")
lrs = [0.001, 0.003, 0.01, 0.03, 0.1]
steps = [0, 1, 5, 10]
print(f"step size chosen on 200 validation tasks (MSE after 10 steps, K={K})")
chosen = {}
for name, p in models:
    with np.errstate(all="ignore"):
        vals = [evaluate(p, *val, lr, [10])[10].mean() for lr in lrs]
    vals = [v if np.isfinite(v) and v < 1e6 else np.inf for v in vals]
    chosen[name] = lrs[int(np.argmin(vals))]
    row = "  ".join(f"{lr:g}:{v:.3f}" if np.isfinite(v) else f"{lr:g}:diverged"
                    for lr, v in zip(lrs, vals))
    print(f"  {name:19s} {row}  -> {chosen[name]:g}")
print()
print(f"test MSE on 500 new tasks, K={K} support points, 100 query points")
print(f"  {'model':19s} {'lr':>6s}" + "".join(f"  {s:>2d} steps" for s in steps))
for name, p in models:
    res = evaluate(p, *test, chosen[name], steps)
    cells = "".join(f"  {res[s].mean():8.3f}" for s in steps)
    print(f"  {name:19s} {chosen[name]:6g}{cells}")
    se = res[10].std(ddof=1) / np.sqrt(len(res[10]))
    print(f"  {'':19s} {'':6s}  (standard error after 10 steps: {se:.3f})")

print()
print("same models, K=10 support points (step size as chosen above)")
test10 = make_eval_set(np.random.default_rng(12), 500, 10)
for name, p in models:
    res = evaluate(p, *test10, chosen[name], [0, 10])
    print(f"  {name:19s} 0 steps {res[0].mean():.3f}   10 steps {res[10].mean():.3f}")
