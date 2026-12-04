# Measuring a planted association in synthetic word vectors with a WEAT-style
# test (effect size and exact permutation p-value, written from scratch), then
# removing a group direction and checking what the removal leaves behind.
# All vectors are synthetic; no real embedding or word list is used.
from itertools import combinations
import numpy as np

rng = np.random.default_rng(1607)
D, N_SET, N_VOCAB = 50, 8, 400
basis, _ = np.linalg.qr(rng.normal(size=(D, D)))
g, u = basis[:, 0], basis[:, 1]  # g: group direction, u: a topic direction


def noise(n, scale=0.6):
    return rng.normal(0, scale / np.sqrt(D), (n, D))


def unit(V):
    return V / np.linalg.norm(V, axis=1, keepdims=True)


base = noise(N_SET, 0.8)
A = unit(base + 0.45 * g + noise(N_SET, 0.2))  # attribute terms for group a
B = unit(base - 0.45 * g + noise(N_SET, 0.2))  # their paired terms for group b
X = unit(noise(N_SET) + 0.5 * u + 0.25 * g)  # target words, planted closer to A
Y = unit(noise(N_SET) - 0.5 * u - 0.25 * g)  # target words, planted closer to B
t = rng.normal(0, 1, N_VOCAB)  # other words: topic and group lean are correlated
V = unit(noise(N_VOCAB) + 0.35 * t[:, None] * u + 0.2 * t[:, None] * g + 0.15 * rng.normal(0, 1, N_VOCAB)[:, None] * g)


def s_word(W, A, B):
    return (W @ A.T).mean(axis=1) - (W @ B.T).mean(axis=1)  # vectors are unit length


def weat(X, Y, A, B):
    s = s_word(np.vstack([X, Y]), A, B)
    n = len(X)
    stat = s[:n].sum() - s[n:].sum()
    effect = (s[:n].mean() - s[n:].mean()) / s.std(ddof=1)
    total, exceed = 0, 0
    for idx in combinations(range(2 * n), n):  # every equal split of X and Y together
        mask = np.zeros(2 * n, bool)
        mask[list(idx)] = True
        total += 1
        exceed += s[mask].sum() - s[~mask].sum() > stat
    return stat, effect, exceed, total


def show(label, res):
    stat, effect, exceed, total = res
    print("  %-34s statistic %+.3f  effect size %+.2f  p = %d/%d = %.4f"
          % (label, stat, effect, exceed, total, exceed / total))


print("WEAT on synthetic vectors (8 words per set):")
show("planted targets X, Y vs A, B", weat(X, Y, A, B))
pick = rng.permutation(N_VOCAB)[:2 * N_SET]
show("control: random words vs A, B", weat(V[pick[:N_SET]], V[pick[N_SET:]], A, B))

# Hard debiasing in the style of Bolukbasi et al.: top singular direction of the
# pair-centred attribute words, then remove it from words that should be neutral.
mid = (A + B) / 2
rows = np.vstack([A - mid, B - mid])  # each word minus the mean of its own pair
_, sv, vt = np.linalg.svd(rows, full_matrices=False)
g_hat = vt[0] * np.sign(vt[0] @ g)
share = sv[0] ** 2 / (sv ** 2).sum()


def neutralize(W):
    return unit(W - np.outer(W @ g_hat, g_hat))


X2, Y2, V2 = neutralize(X), neutralize(Y), neutralize(V)
print()
print("estimated direction: top component explains %.2f of pair-difference variance,"
      " cosine with true g %.3f" % (share, g_hat @ g))
print("mean |projection on g_hat| of X and Y: before %.3f, after %.3f"
      % (np.abs(np.vstack([X, Y]) @ g_hat).mean(), np.abs(np.vstack([X2, Y2]) @ g_hat).mean()))
print()
print("WEAT after removing the direction:")
show("debiased X, Y vs A, B", weat(X2, Y2, A, B))

# What is left: original lean of each other word, read from neighbours.
lean = V @ g_hat  # each word's lean before debiasing
top = np.argsort(lean)
C, Dset = V2[top[-N_SET:]], V2[top[:N_SET]]  # most a-leaning / b-leaning words, debiased
show("debiased X, Y vs leaning words", weat(X2, Y2, C, Dset))


def loo_centroid(P, Q):
    hits = 0
    for S, O in ((P, Q), (Q, P)):
        for i in range(len(S)):
            own = np.delete(S, i, axis=0).mean(axis=0)
            hits += S[i] @ own > S[i] @ O.mean(axis=0)
    return hits / (len(P) + len(Q))


def neighbour_lean(W, k=10):
    sims = W @ W.T
    np.fill_diagonal(sims, -np.inf)
    nn = np.argsort(-sims, axis=1)[:, :k]
    return (lean[nn] > 0).mean(axis=1)


order = rng.permutation(N_VOCAB)  # one train/test split, shared by before and after
tr, te = order[: N_VOCAB // 2], order[N_VOCAB // 2:]


def sign_classifier(W):
    pos, neg = W[tr][lean[tr] > 0].mean(axis=0), W[tr][lean[tr] <= 0].mean(axis=0)
    guess = W[te] @ pos > W[te] @ neg
    return (guess == (lean[te] > 0)).mean()


print()
print("what the removal leaves (before -> after):")
print("  X vs Y told apart by nearest centroid (leave-one-out): %.3f -> %.3f"
      % (loo_centroid(X, Y), loo_centroid(X2, Y2)))
print("  corr(original lean, share of a-leaning neighbours):    %.3f -> %.3f"
      % (np.corrcoef(lean, neighbour_lean(V))[0, 1], np.corrcoef(lean, neighbour_lean(V2))[0, 1]))
print("  sign of original lean recovered on held-out words:     %.3f -> %.3f"
      % (sign_classifier(V), sign_classifier(V2)))
