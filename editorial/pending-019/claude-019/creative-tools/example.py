import numpy as np

SIDE = 6
D = SIDE * SIDE
CLASSES = ("row", "column", "diagonal", "ring", "cross")


def template(kind, shift):
    img = np.zeros((SIDE, SIDE))
    if kind == "row":
        img[shift % SIDE, :] = 1
    elif kind == "column":
        img[:, shift % SIDE] = 1
    elif kind == "diagonal":
        for i in range(SIDE):
            img[i, (i + shift) % SIDE] = 1
    elif kind == "ring":
        a = shift % 3
        img[a, a:SIDE - a] = img[SIDE - 1 - a, a:SIDE - a] = 1
        img[a:SIDE - a, a] = img[a:SIDE - a, SIDE - 1 - a] = 1
    else:
        c = 1 + shift % 4
        img[c, :] = img[:, c] = 1
    return img.ravel()


def make_images(rng, n):
    labels = rng.integers(len(CLASSES), size=n)
    shifts = rng.integers(SIDE, size=n)
    x = np.array([template(CLASSES[k], s) for k, s in zip(labels, shifts)])
    x = np.clip(x + rng.normal(0, 0.15, size=x.shape), 0, 1)
    return x, labels


def dist(a, b):
    sq = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2 * a @ b.T
    return np.sqrt(np.maximum(sq, 0) / D)


def fit(x, k, rng, iters=25):
    centres = x[rng.choice(len(x), size=k, replace=False)].copy()
    for _ in range(iters):
        assign = dist(x, centres).argmin(1)
        for j in range(k):
            if np.any(assign == j):
                centres[j] = x[assign == j].mean(0)
    assign = dist(x, centres).argmin(1)
    sizes = np.bincount(assign, minlength=k)
    spread = np.array([np.sqrt(((x[assign == j] - centres[j]) ** 2).mean()) if sizes[j] else 0.0
                       for j in range(k)])
    return centres, sizes, spread, assign


def generate(model, labels, m, rng, prompt=None, w=0.0):
    centres, sizes, spread, assign = model
    logits = np.log(np.maximum(sizes, 1e-12))
    logits[sizes == 0] = -np.inf
    if prompt is not None:
        match = np.array([np.mean(labels[assign == j] == prompt) if sizes[j] else 0.0
                          for j in range(len(sizes))])
        logits = logits + w * match
    pi = np.exp(logits - logits.max())
    pi /= pi.sum()
    comp = rng.choice(len(pi), size=m, p=pi)
    noise = rng.normal(size=(m, D)) * spread[comp][:, None]
    return np.clip(centres[comp] + noise, 0, 1), comp


def classify(samples, x, labels):
    return labels[dist(samples, x).argmin(1)]


def near_copy_rate(samples, x, delta):
    return float(np.mean(dist(samples, x).min(1) <= delta))


rng = np.random.default_rng(7)
DELTA = 0.05
K = 32
M = 2000

x, y = make_images(rng, 320)
model = fit(x, K, rng)
print("training images", len(x), "| components", K, "| empty components", int((model[1] == 0).sum()))
print("conditioning on prompt 'ring' (class 3)")
print(" w    adherence  diversity  components_used  near_copy_rate")
for w in (0.0, 2.0, 5.0, 10.0, 20.0):
    s, comp = generate(model, y, M, np.random.default_rng(100), prompt=3, w=w)
    adherence = np.mean(classify(s, x, y) == 3)
    sub = s[:400]
    diversity = dist(sub, sub)[np.triu_indices(len(sub), 1)].mean()
    print(f"{w:4.0f}   {adherence:8.3f}   {diversity:8.3f}   {len(np.unique(comp)):6d}"
          f"   {near_copy_rate(s, x, DELTA):12.3f}")

held_out, _ = make_images(np.random.default_rng(11), M)
print(f"near-copy threshold delta = {DELTA} (normalised l2)")
print("baseline: fresh real images within delta of the training set:",
      f"{near_copy_rate(held_out, x, DELTA):.3f}")
print("  n_train  dup_count  near_copy_rate  copies_of_duplicated_image")
for n in (40, 160, 640):
    for dup in (1, 10, 50):
        xs, ys = make_images(np.random.default_rng(1000 + n), n)
        xs = np.vstack([xs, np.repeat(xs[:1], dup - 1, axis=0)])
        ys = np.concatenate([ys, np.repeat(ys[:1], dup - 1)])
        m = fit(xs, K, np.random.default_rng(5))
        s, _ = generate(m, ys, M, np.random.default_rng(200))
        copies = float(np.mean(dist(s, xs[:1])[:, 0] <= DELTA))
        print(f"  {n:7d}  {dup:9d}  {near_copy_rate(s, xs, DELTA):14.3f}  {copies:12.3f}")
