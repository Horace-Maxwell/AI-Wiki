import numpy as np

rng = np.random.default_rng(19)
SIZE, P, STRIDE = 32, 8, 4  # image side, patch side, patch stride (pixels)
yy, xx = np.mgrid[0:SIZE, 0:SIZE]


def surface(n, wavelength=6.0, light=0.0):
    """Synthetic woven texture: two crossing waves with small random jitter."""
    imgs = np.empty((n, SIZE, SIZE))
    for i in range(n):
        th = rng.normal(0, 0.05)
        lam = wavelength * rng.uniform(0.97, 1.03)
        a = np.sin(2 * np.pi * (xx * np.cos(th) + yy * np.sin(th)) / lam + rng.uniform(0, 6.3))
        b = np.sin(2 * np.pi * (yy * np.cos(th) - xx * np.sin(th)) / lam + rng.uniform(0, 6.3))
        imgs[i] = 0.5 + 0.2 * a * b + rng.normal(0, 0.05, (SIZE, SIZE)) + light
    return imgs


def add_defect(img, kind):
    """Insert one defect; return the image and its pixel mask."""
    mask = np.zeros((SIZE, SIZE), bool)
    cy, cx = rng.integers(6, SIZE - 6, 2)
    if kind == "scratch":
        length, ang = rng.integers(5, 13), rng.uniform(0, np.pi)
        for t in np.linspace(-length / 2, length / 2, 4 * length):
            mask[int(round(cy + t * np.sin(ang))) % SIZE, int(round(cx + t * np.cos(ang))) % SIZE] = True
        img = img + 0.25 * mask
    elif kind == "spot":
        mask = (yy - cy) ** 2 + (xx - cx) ** 2 <= rng.uniform(1.0, 2.5) ** 2
        img = img - 0.2 * mask
    else:  # weave fault: the pattern fades inside a small square
        h = rng.integers(3, 6)
        mask[cy - h:cy + h, cx - h:cx + h] = True
        img = np.where(mask, 0.25 * img + 0.375 + rng.normal(0, 0.05, img.shape), img)  # pattern at a quarter
    return img, mask


def patches(imgs):
    idx = range(0, SIZE - P + 1, STRIDE)
    return np.stack([imgs[:, r:r + P, c:c + P].reshape(len(imgs), -1) for r in idx for c in idx], 1)


def nn_dist(q, bank):
    """Distance from each query patch to its nearest patch in the memory bank."""
    q2, b2 = np.sum(q ** 2, 1), np.sum(bank ** 2, 1)
    out = np.empty(len(q))
    for i in range(0, len(q), 4096):
        d2 = q2[i:i + 4096, None] + b2[None, :] - 2 * q[i:i + 4096] @ bank.T
        out[i:i + 4096] = np.sqrt(np.maximum(d2.min(1), 0))
    return out


def scores(imgs, bank):
    pt = patches(imgs)
    return nn_dist(pt.reshape(-1, P * P), bank).reshape(len(imgs), -1)  # per-patch scores


def auroc(neg, pos):
    r = np.argsort(np.argsort(np.r_[neg, pos])) + 1
    return (r[len(neg):].sum() - len(pos) * (len(pos) + 1) / 2) / (len(neg) * len(pos))


def coreset(x, k):
    """Greedy k-centre selection: repeatedly add the point farthest from the chosen set."""
    chosen = [int(rng.integers(len(x)))]
    dmin = np.sum((x - x[chosen[0]]) ** 2, 1)
    for _ in range(k - 1):
        chosen.append(int(np.argmax(dmin)))
        dmin = np.minimum(dmin, np.sum((x - x[chosen[-1]]) ** 2, 1))
    return x[chosen]


# Training sees only normal parts.
train = surface(100)
bank = patches(train).reshape(-1, P * P)
print("memory bank: %d normal images -> %d patches of %dx%d pixels" % (len(train), len(bank), P, P))

# Test line: 800 normal parts and 100 defective parts of three kinds.
normal = surface(800)
kinds = np.array(["scratch", "spot", "weave"])[rng.integers(0, 3, 100)]
pairs = [add_defect(img, k) for img, k in zip(surface(100), kinds)]
bad, masks = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
print("test: %d normal, %d defective (%s)" % (len(normal), len(bad),
      ", ".join("%d %s" % (np.sum(kinds == k), k) for k in ("scratch", "spot", "weave"))))

s_norm, s_bad = scores(normal, bank), scores(bad, bank)
img_norm, img_bad = s_norm.max(1), s_bad.max(1)  # image score = worst patch
print("\nimage-level AUROC (full bank): %.3f" % auroc(img_norm, img_bad))
for name, sub in (("greedy coreset 10%", coreset(bank, len(bank) // 10)),
                  ("random 10%", bank[rng.choice(len(bank), len(bank) // 10, replace=False)])):
    print("image-level AUROC (%s): %.3f" % (name, auroc(scores(normal, sub).max(1), scores(bad, sub).max(1))))

# Threshold 1: chosen with the defects known, to catch 99 of 100 defects.
t99 = np.sort(img_bad)[1]
# Threshold 2: chosen from 200 extra normal parts only (99.5% quantile).
t_norm = np.quantile(scores(surface(200), bank).max(1), 0.995)
print("\nthresholds and their errors on the test line:")
for name, t in (("catch 99%% of defects (t = %.3f)" % t99, t99),
                ("normal-only 99.5%% quantile (t = %.3f)" % t_norm, t_norm)):
    frr, rec = np.mean(img_norm >= t), np.mean(img_bad >= t)
    per10k_fr, per10k_esc = 9900 * frr, 100 * (1 - rec)
    print("  %-40s false-reject rate %.3f, defect recall %.2f" % (name, frr, rec))
    print("  %-40s per 10,000 parts at 1%% defects: %.0f false rejects, %.0f escapes, cost %.0f"
          % ("", per10k_fr, per10k_esc, 1 * per10k_fr + 50 * per10k_esc))
print("  recall by defect kind at the normal-only threshold: "
      + ", ".join("%s %.2f" % (k, np.mean(img_bad[kinds == k] >= t_norm)) for k in ("scratch", "spot", "weave")))

# Pixel level: each pixel takes the highest score of the patches covering it.
def pixel_map(ps):
    out = np.zeros((len(ps), SIZE, SIZE))
    j = 0
    for r in range(0, SIZE - P + 1, STRIDE):
        for c in range(0, SIZE - P + 1, STRIDE):
            out[:, r:r + P, c:c + P] = np.maximum(out[:, r:r + P, c:c + P], ps[:, j, None, None])
            j += 1
    return out


m_norm, m_bad = pixel_map(s_norm), pixel_map(s_bad)
neg_pix = np.r_[m_norm.ravel(), m_bad[~masks]]
print("\npixel-level AUROC: %.3f (%.1f%% of test pixels are defective)"
      % (auroc(neg_pix, m_bad[masks]), 100 * masks.sum() / (masks.size + m_norm.size)))
t_pix = np.quantile(neg_pix, 0.99)  # 1% of normal pixels flagged
pro = np.mean([np.mean(m[k]) for m, k in zip(m_bad >= t_pix, masks)])
area = np.mean(masks.sum((1, 2))) / SIZE ** 2
print("at 1%% pixel false-positive rate: per-region overlap %.2f; mean defect area %.1f%% of the image"
      % (pro, 100 * area))

# Limits: the same threshold after a lighting change or a new product variant.
print("\nfalse-reject rate at the normal-only threshold:")
for name, imgs in (("same product, same lighting", surface(200)),
                   ("lamp 0.03 brighter", surface(200, light=0.03)),
                   ("new variant, wavelength 7 px", surface(200, wavelength=7.0))):
    print("  %-30s %.3f" % (name, np.mean(scores(imgs, bank).max(1) >= t_norm)))
