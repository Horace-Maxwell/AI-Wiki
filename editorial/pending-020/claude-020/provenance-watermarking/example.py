import math
import numpy as np

V, GAMMA, DELTA, KEY = 1000, 0.25, 2.0, 7
rng = np.random.default_rng(2023)
base = -np.log(np.arange(1, V + 1))       # Zipf-like word frequencies
ctx_noise = rng.normal(0.0, 1.5, (V, V))  # how each previous token reshapes the next


def green_mask(prev):
    perm = np.random.default_rng(KEY * 100003 + prev).permutation(V)
    mask = np.zeros(V, dtype=bool)
    mask[perm[: int(GAMMA * V)]] = True
    return mask


GREEN = np.array([green_mask(p) for p in range(V)])


def sampler(watermark, temp):
    logits = (base + ctx_noise) / temp + (DELTA * GREEN if watermark else 0.0)
    cdf = np.cumsum(np.exp(logits - logits.max(axis=1, keepdims=True)), axis=1)
    cdf = cdf / cdf[:, -1:]
    cdf[:, -1] = 1.0
    return (cdf + np.arange(V)[:, None]).ravel()  # row i of the table lives in [i, i + 1]


TABLES = {}


def generate(n, T, watermark, temp=1.0):
    table = TABLES.setdefault((watermark, temp), sampler(watermark, temp))
    toks = np.empty((n, T + 1), dtype=int)
    toks[:, 0] = rng.integers(V, size=n)
    for t in range(T):
        prev = toks[:, t]
        pos = np.searchsorted(table, prev + rng.random(n), side="right")
        toks[:, t + 1] = np.minimum(pos - prev * V, V - 1)  # inverse-CDF draw of the next token
    return toks


def z_scores(toks, skip_repeats=False):
    green = GREEN[toks[:, :-1], toks[:, 1:]].astype(float)
    counted = np.ones_like(green)
    if skip_repeats:  # count each (previous, next) pair only the first time it appears
        for i, row in enumerate(toks[:, :-1] * V + toks[:, 1:]):
            counted[i] = 0.0
            counted[i, np.unique(row, return_index=True)[1]] = 1.0
    T = counted.sum(axis=1)
    g = (green * counted).sum(axis=1)
    return (g - GAMMA * T) / np.sqrt(T * GAMMA * (1 - GAMMA))


print(f"One-sided false-positive rate for z > 4: {0.5 * math.erfc(4 / math.sqrt(2)):.1e}")
print("Length  mean z (watermarked)  detected at z>4  mean z (plain)")
for T in (25, 50, 100, 200):
    zw, zp = z_scores(generate(500, T, True)), z_scores(generate(500, T, False))
    print(f"{T:>6}  {zw.mean():>20.2f}  {np.mean(zw > 4):>15.3f}  {zp.mean():>14.2f}")

plain = generate(2000, 200, False)
print(f"Plain texts of 200 tokens flagged at z>4: {np.sum(z_scores(plain) > 4)} of 2000")
print(f"Plain texts, mean z with repeated pairs counted once: {z_scores(plain, skip_repeats=True).mean():.2f}")

marked = generate(500, 200, True)
print("Random substitution (paraphrase stand-in), 200 tokens")
for eps in (0.0, 0.1, 0.2, 0.3, 0.5):
    attacked = marked.copy()
    for row in attacked:
        idx = rng.choice(np.arange(1, 201), int(eps * 200), replace=False)
        row[idx] = rng.integers(V, size=len(idx))
    z = z_scores(attacked)
    print(f"  {eps:.0%} of tokens replaced: mean z {z.mean():.2f}, detected {np.mean(z > 4):.3f}")

low = generate(500, 200, True, temp=0.3)


def share(toks):
    return np.mean([len(set(zip(r[:-1], r[1:]))) for r in toks]) / (toks.shape[1] - 1)


print(f"Share of distinct (previous, next) pairs: normal model {share(plain):.3f}, low-entropy model {share(low):.3f}")
for skip in (False, True):
    z = z_scores(low, skip_repeats=skip)
    label = "repeated pairs counted once" if skip else "all pairs counted"
    print(f"Low-entropy model (temperature 0.3), {label}: mean z {z.mean():.2f}, detected {np.mean(z > 4):.3f}")

LOGP = base + ctx_noise
LOGP = LOGP - np.log(np.exp(LOGP).sum(axis=1, keepdims=True))  # the scoring model's log-probabilities


def mean_logprob(toks):
    return LOGP[toks[:, :-1], toks[:, 1:]].mean(axis=1)


group_a = generate(1000, 200, False, temp=1.0)   # writers with varied word choice
group_b = generate(1000, 200, False, temp=0.95)  # writers who prefer slightly more common words
cut = np.quantile(mean_logprob(group_a), 0.95)   # perplexity cut-off that flags 5% of group A
print(f"Perplexity detector false positives: group A {np.mean(mean_logprob(group_a) > cut):.3f}, "
      f"group B {np.mean(mean_logprob(group_b) > cut):.3f}")
print(f"Watermark test false positives at z>4: group A {np.mean(z_scores(group_a) > 4):.3f}, "
      f"group B {np.mean(z_scores(group_b) > 4):.3f}")

basis = np.linalg.qr(rng.normal(size=(256, 16)))[0]  # 'natural images' live near this subspace
spread = np.linspace(6.0, 0.5, 16)                    # natural variation differs by direction


def images(n):
    return rng.normal(0.0, 1.0, (n, 16)) * spread @ basis.T + rng.normal(0.0, 0.1, (n, 256))


def regenerate(x, sigma=0.5):
    return (x + rng.normal(0.0, sigma, x.shape)) @ basis @ basis.T  # add noise, then denoise


r = rng.normal(size=256)
keys = {"pixel-level key (off the image subspace)": (r - basis @ (basis.T @ r), 1.5),
        "semantic key (inside the image subspace)": (basis[:, -1], 2.0)}
for name, (direction, size) in keys.items():
    unit = direction / np.linalg.norm(direction)
    clean, clean2 = images(2000), images(2000)
    marked_img = clean + size * unit
    regen = regenerate(marked_img)
    before = np.mean(marked_img @ unit > np.quantile(clean2 @ unit, 0.99))
    after = np.mean(regen @ unit > np.quantile(regenerate(clean2) @ unit, 0.99))
    norm = np.linalg.norm(clean, axis=1).mean()
    print(f"{name}: watermark size {size / norm:.3f} of image, TPR@1%FPR {before:.3f} -> {after:.3f}, "
          f"regenerated image differs from original by {np.linalg.norm(regen - clean, axis=1).mean() / norm:.3f}")
