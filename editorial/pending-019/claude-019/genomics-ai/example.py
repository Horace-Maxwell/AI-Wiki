# Sequence-to-function on synthetic DNA: a motif scanner versus a k-mer
# baseline, a random split versus held-out "chromosomes", and in-silico
# mutagenesis. Every sequence and label is synthetic.
import numpy as np

rng = np.random.default_rng(19)
BASES = "ACGT"
L, MOTIF = 60, "TGACTCA"
N_CHROM, N_FAM, N_MEM = 8, 30, 8


def mutate(seq, rate):
    seq = seq.copy()
    hit = rng.random(len(seq)) < rate
    seq[hit] = (seq[hit] + rng.integers(1, 4, hit.sum())) % 4
    return seq


motif = np.array([BASES.index(b) for b in MOTIF])
seqs, labels, chrom, fam_id, has_motif = [], [], [], [], []
for c in range(N_CHROM):
    for f in range(N_FAM):
        parent = rng.integers(0, 4, L)
        active = rng.random() < 0.5
        label = active if rng.random() > 0.2 else not active  # family-level effect
        for m in range(N_MEM):
            s = mutate(parent, 0.05)
            if active:
                p = rng.integers(0, L - len(MOTIF) + 1)
                s[p:p + len(MOTIF)] = mutate(motif, 0.05)
            seqs.append(s)
            labels.append(float(label))
            chrom.append(c)
            fam_id.append(c * N_FAM + f)
            has_motif.append(active)
seqs, y = np.array(seqs), np.array(labels)
chrom, has_motif = np.array(chrom), np.array(has_motif)
X = np.eye(4)[seqs]  # one-hot, shape (n, L, 4)
print(f"sequences {len(y)}, positives {y.mean():.3f}, "
      f"label agrees with motif {np.mean(y == has_motif):.3f}")


def auroc(score, label):
    order = np.argsort(score, kind="mergesort")
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    for v in np.unique(score):
        tie = score == v
        ranks[tie] = ranks[tie].mean()
    pos = label == 1
    n1, n0 = pos.sum(), (~pos).sum()
    return (ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def kmer_counts(s, k=4):
    codes = np.zeros((len(s), L - k + 1), dtype=int)
    for j in range(k):
        codes = codes * 4 + s[:, j:L - k + 1 + j]
    out = np.zeros((len(s), 4 ** k))
    for i in range(len(s)):
        np.add.at(out[i], codes[i], 1.0)
    return out


def fit_logistic(F, t, lam=1e-3, steps=600, lr=0.5):
    mu, sd = F.mean(0), F.std(0) + 1e-9
    Z = (F - mu) / sd
    w, b = np.zeros(Z.shape[1]), 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(Z @ w + b)))
        w -= lr * (Z.T @ (p - t) / len(t) + lam * w)
        b -= lr * np.mean(p - t)
    return lambda G: ((G - mu) / sd) @ w + b


W_LEN = len(MOTIF)


def windows(Xs):
    idx = np.arange(L - W_LEN + 1)[:, None] + np.arange(W_LEN)
    return Xs[:, idx, :]  # (n, positions, W_LEN, 4)


def scan_logit(Xs, W, b):
    return np.einsum("npwk,wk->np", windows(Xs), W).max(1) + b


def fit_scanner(Xs, t, restarts=4, steps=400, lr=0.05):
    best = None
    win = windows(Xs).reshape(len(t), L - W_LEN + 1, W_LEN * 4)
    for r in range(restarts):
        w = rng.normal(0, 0.1, W_LEN * 4)
        b = 0.0
        m, v = np.zeros_like(w), np.zeros_like(w)
        for step in range(1, steps + 1):
            act = win @ w
            top = act.argmax(1)
            p = 1 / (1 + np.exp(-(act.max(1) + b)))
            g = p - t
            gw = g @ win[np.arange(len(t)), top] / len(t)
            m = 0.9 * m + 0.1 * gw
            v = 0.999 * v + 0.001 * gw ** 2
            w -= lr * (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.999 ** step)) + 1e-8)
            b -= lr * np.mean(g)
        p = 1 / (1 + np.exp(-((win @ w).max(1) + b)))
        loss = -np.mean(t * np.log(p + 1e-12) + (1 - t) * np.log(1 - p + 1e-12))
        if best is None or loss < best[0]:
            best = (loss, w.reshape(W_LEN, 4), b)
    return best[1], best[2]


K = kmer_counts(seqs)
splits = {}
perm = rng.permutation(len(y))
test_r = np.zeros(len(y), bool)
test_r[perm[: len(y) // 4]] = True
splits["random split"] = test_r
splits["held-out chromosomes"] = chrom >= 6

results = {}
for name, test in splits.items():
    tr = ~test
    kmer = fit_logistic(K[tr], y[tr])
    W, b = fit_scanner(X[tr], y[tr])
    results[name] = (W, b, test)
    print(f"{name:21s} test n={test.sum():4d}  "
          f"k-mer AUROC {auroc(kmer(K[test]), y[test]):.3f}  "
          f"train {auroc(kmer(K[tr]), y[tr]):.3f} | "
          f"motif scanner AUROC {auroc(scan_logit(X[test], W, b), y[test]):.3f}  "
          f"train {auroc(scan_logit(X[tr], W, b), y[tr]):.3f}")

shared = len(set(np.array(fam_id)[test_r]) & set(np.array(fam_id)[~test_r]))
print(f"families with members on both sides of the random split: {shared} of {N_CHROM * N_FAM}")
print("AUROC of the true motif indicator itself (no family memory): "
      f"{auroc(has_motif.astype(float), y):.3f}")

W, b, test = results["held-out chromosomes"]
print("learned filter consensus:", "".join(BASES[i] for i in W.argmax(1)),
      " planted motif:", MOTIF)

# In-silico mutagenesis on one held-out sequence that carries the motif
pick = np.where(test & has_motif & (y == 1))[0][0]
s = seqs[pick]
ref = scan_logit(X[pick:pick + 1], W, b)[0]
loss = np.zeros(L)
for pos in range(L):
    drops = []
    for alt in range(4):
        if alt == s[pos]:
            continue
        s2 = s.copy()
        s2[pos] = alt
        drops.append(ref - scan_logit(np.eye(4)[s2][None], W, b)[0])
    loss[pos] = max(drops)
start = max(range(L - W_LEN + 1),
            key=lambda p: np.sum(s[p:p + W_LEN] == motif))
print("sequence:", "".join(BASES[i] for i in s))
print(f"motif copy at positions {start}-{start + W_LEN - 1}: "
      + "".join(BASES[i] for i in s[start:start + W_LEN]))
top = np.argsort(-loss)[:W_LEN]
print("7 positions with the largest loss score:", sorted(top.tolist()))
print(f"largest drop inside the motif {loss[start:start + W_LEN].max():.2f}, "
      f"largest drop elsewhere {np.delete(loss, range(start, start + W_LEN)).max():.2f}")
