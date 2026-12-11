# Synthetic toy in the spirit of "MNIST addition": noisy 16-number "digit images",
# a linear softmax perceptor, a symbolic addition rule, and an MLP baseline. numpy only.
# Not a model of any real system; numbers describe this toy only.
import numpy as np

D, K, SIGMA, H = 16, 10, 1.0, 64
SIZES = [25, 100, 400, 1600]
SEEDS = range(5)
EPOCHS, LR = 150, 0.05
PROTO = np.random.default_rng(2026).normal(size=(K, D))
VALID = np.add.outer(np.arange(K), np.arange(K))


def images(rng, digits):
    return PROTO[digits] + SIGMA * rng.normal(size=digits.shape + (D,))


def softmax(z):
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


class Adam:
    def __init__(self, params):
        self.p, self.m = params, [np.zeros_like(q) for q in params]
        self.v, self.t = [np.zeros_like(q) for q in params], 0

    def step(self, grads):
        self.t += 1
        for q, g, m, v in zip(self.p, grads, self.m, self.v):
            m *= 0.9
            m += 0.1 * g
            v *= 0.999
            v += 0.001 * g * g
            q -= LR * (m / (1 - 0.9 ** self.t)) / (np.sqrt(v / (1 - 0.999 ** self.t)) + 1e-8)


def train_perceptor_from_sums(rng, xa, xb, s):
    W, b = 0.01 * rng.normal(size=(D, K)), np.zeros(K)
    opt = Adam([W, b])
    mask = (VALID[None, :, :] == s[:, None, None]).astype(float)
    for _ in range(EPOCHS):
        pa, pb = softmax(xa @ W + b), softmax(xb @ W + b)
        joint = pa[:, :, None] * pb[:, None, :] * mask
        post = joint / joint.sum(axis=(1, 2), keepdims=True)
        ga, gb = pa - post.sum(axis=2), pb - post.sum(axis=1)
        n = len(s)
        opt.step([(xa.T @ ga + xb.T @ gb) / n, (ga.sum(0) + gb.sum(0)) / n])
    return W, b


def train_perceptor_from_digits(rng, xa, xb, da, db):
    W, b = 0.01 * rng.normal(size=(D, K)), np.zeros(K)
    opt = Adam([W, b])
    x, y = np.vstack([xa, xb]), np.eye(K)[np.concatenate([da, db])]
    for _ in range(EPOCHS):
        g = softmax(x @ W + b) - y
        opt.step([x.T @ g / len(x), g.mean(0)])
    return W, b


def train_end_to_end(rng, xa, xb, s):
    x, y = np.hstack([xa, xb]), np.eye(2 * K - 1)[s]
    W1, b1 = rng.normal(size=(2 * D, H)) / np.sqrt(2 * D), np.zeros(H)
    W2, b2 = 0.01 * rng.normal(size=(H, 2 * K - 1)), np.zeros(2 * K - 1)
    opt = Adam([W1, b1, W2, b2])
    for _ in range(EPOCHS):
        h = np.maximum(x @ W1 + b1, 0.0)
        g = (softmax(h @ W2 + b2) - y) / len(x)
        gh = (g @ W2.T) * (h > 0)
        opt.step([x.T @ gh, gh.sum(0), h.T @ g, g.sum(0)])
    return W1, b1, W2, b2


def predict_end_to_end(A, xa, xb):
    h = np.maximum(np.hstack([xa, xb]) @ A[0] + A[1], 0.0)
    return np.argmax(h @ A[2] + A[3], axis=1)


def read_digit(model, x):
    return np.argmax(x @ model[0] + model[1], axis=-1)


test_rng = np.random.default_rng(99)
ta, tb = test_rng.integers(0, K, 2000), test_rng.integers(0, K, 2000)
xta, xtb, ts = images(test_rng, ta), images(test_rng, tb), ta + tb
m4 = test_rng.integers(0, K, (2000, 4))
x4 = images(test_rng, m4)
true4 = 10 * m4[:, 0] + m4[:, 1] + 10 * m4[:, 2] + m4[:, 3]

print("Test: 2000 pairs; sum accuracy unless noted. Mean over 5 seeds (min-max).")
print(f"{'pairs':>6s} | {'A end-to-end':>18s} | {'B rule, sum labels':>18s} | {'C rule, digit labels':>20s}")
per_seed = {}
for n in SIZES:
    acc = {"A": [], "B": [], "C": [], "Bdig": [], "B4": []}
    for seed in SEEDS:
        rng = np.random.default_rng(1000 * n + seed)
        da, db = rng.integers(0, K, n), rng.integers(0, K, n)
        xa, xb, s = images(rng, da), images(rng, db), da + db
        A = train_end_to_end(rng, xa, xb, s)
        B = train_perceptor_from_sums(rng, xa, xb, s)
        C = train_perceptor_from_digits(rng, xa, xb, da, db)
        acc["A"].append(np.mean(predict_end_to_end(A, xta, xtb) == ts))
        acc["B"].append(np.mean(read_digit(B, xta) + read_digit(B, xtb) == ts))
        acc["C"].append(np.mean(read_digit(C, xta) + read_digit(C, xtb) == ts))
        acc["Bdig"].append(np.mean(read_digit(B, xta) == ta))
        r = read_digit(B, x4)
        acc["B4"].append(np.mean(10 * r[:, 0] + r[:, 1] + 10 * r[:, 2] + r[:, 3] == true4))
    per_seed[n] = acc

    def cell(v):
        return f"{np.mean(v):.3f} ({min(v):.2f}-{max(v):.2f})"

    print(f"{n:>6d} | {cell(acc['A']):>18s} | {cell(acc['B']):>18s} | {cell(acc['C']):>20s}")

print("\nB's perceptor read as a single-digit classifier (never saw a digit label):")
for n in SIZES:
    v = per_seed[n]["Bdig"]
    print(f"  {n:>5d} pairs: digit accuracy {np.mean(v):.3f}; per seed " + " ".join(f"{a:.2f}" for a in v))

print("\nReuse without retraining: B's perceptor + rule on two-digit numbers (4 images, sums 0-198)")
for n in SIZES:
    print(f"  {n:>5d} pairs: accuracy {np.mean(per_seed[n]['B4']):.3f}")
print("A has 19 output classes (sums 0-18), so it has no output for sums above 18.")
print(f"Chance level for the 2-image sum: {np.max(np.bincount(VALID.ravel())) / 100:.2f} (always guess 9)")
