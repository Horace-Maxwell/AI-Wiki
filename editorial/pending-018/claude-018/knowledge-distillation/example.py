import numpy as np

K, D = 5, 10


def softmax(z, T=1.0):
    z = z / T
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def make_data(n, rng, centers):
    y = rng.integers(0, K, size=n)
    x = centers[y] + rng.normal(0, 1.6, size=(n, D))
    return x, y


def init(hidden, rng):
    return [rng.normal(0, 1 / np.sqrt(D), (D, hidden)), np.zeros(hidden),
            rng.normal(0, 1 / np.sqrt(hidden), (hidden, K)), np.zeros(K)]


def logits(p, x):
    h = np.maximum(x @ p[0] + p[1], 0)
    return h @ p[2] + p[3], h


def train(p, x, y, steps, lr, soft=None, T=1.0, alpha=0.0, wd=0.0):
    """Full-batch Adam on (1 - alpha) * CE(hard labels) + alpha * T^2 * CE(soft targets at T)."""
    n = len(x)
    onehot = np.eye(K)[y]
    m = [np.zeros_like(w) for w in p]
    v = [np.zeros_like(w) for w in p]
    for t in range(1, steps + 1):
        z, h = logits(p, x)
        g = (1 - alpha) * (softmax(z) - onehot)
        if soft is not None:
            g = g + alpha * T * T * (softmax(z, T) - soft) / T
        g /= n
        gh = (g @ p[2].T) * (h > 0)
        grads = [x.T @ gh + wd * p[0], gh.sum(0), h.T @ g + wd * p[2], g.sum(0)]
        for i, gr in enumerate(grads):
            m[i] = 0.9 * m[i] + 0.1 * gr
            v[i] = 0.999 * v[i] + 0.001 * gr * gr
            p[i] -= lr * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    return p


def accuracy(p, x, y):
    return float(np.mean(np.argmax(logits(p, x)[0], axis=1) == y))


rng = np.random.default_rng(0)
centers = rng.normal(0, 1, size=(K, D))
x_big, y_big = make_data(4000, rng, centers)
x_test, y_test = make_data(20000, rng, centers)

teacher = train(init(128, rng), x_big, y_big, steps=300, lr=0.01, wd=1e-2)
print(f"teacher: 128 hidden units, {sum(w.size for w in teacher)} parameters, "
      f"trained on 4000 examples, test accuracy {accuracy(teacher, x_test, y_test):.3f}")

# The student sees only 100 labelled examples (the transfer set) and has 4 hidden units.
x_small, y_small = x_big[:100], y_big[:100]
z_teacher = logits(teacher, x_small)[0]
for T in (1, 4):
    q = softmax(z_teacher, T)
    print(f"teacher soft targets at T={T}: mean max-probability {q.max(1).mean():.3f}, "
          f"mean entropy {-(q * np.log(q)).sum(1).mean():.3f} nats")

seeds = range(10)
results = {}
for name, T, alpha in (("hard labels only", 1, 0.0), ("distill T=1", 1, 0.9), ("distill T=2", 2, 0.9),
                       ("distill T=4", 4, 0.9), ("distill T=8", 8, 0.9)):
    accs = []
    for s in seeds:
        r = np.random.default_rng(100 + s)
        soft = softmax(z_teacher, T) if alpha > 0 else None
        student = train(init(4, r), x_small, y_small, steps=400, lr=0.02, soft=soft, T=T, alpha=alpha)
        accs.append(accuracy(student, x_test, y_test))
    results[name] = accs
    print(f"student ({sum(w.size for w in student)} parameters), {name:<16}: "
          f"mean test accuracy {np.mean(accs):.3f} (min {min(accs):.3f}, max {max(accs):.3f}) over {len(accs)} seeds")

# T^2 scaling: the soft-target gradient on the student logits shrinks like 1/T^2.
r = np.random.default_rng(7)
z_s = r.normal(0, 1, size=(1, K))
z_t = r.normal(0, 1, size=(1, K))
z_s -= z_s.mean()
z_t -= z_t.mean()
print("T      |grad|        T^2*|grad|    (z_s - z_t)/(K*T^2) max abs diff")
for T in (1, 2, 4, 8, 16):
    grad = (softmax(z_s, T) - softmax(z_t, T)) / T
    approx = (z_s - z_t) / (K * T * T)
    print(f"{T:<6} {np.linalg.norm(grad):.6f}      {T * T * np.linalg.norm(grad):.6f}      "
          f"{np.abs(grad - approx).max():.2e}")
