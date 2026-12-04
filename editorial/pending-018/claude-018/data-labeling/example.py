# Making a labeled dataset from noisy crowd labels: redundancy, majority vote,
# Dawid-Skene EM, gold questions, cost, and test-set label errors.
# Everything here is synthetic; prices and worker types are invented.
import numpy as np
from math import comb

rng = np.random.default_rng(2018)

# Sheng, Provost and Ipeirotis, Eq. 1: majority vote of 2N+1 labelers of equal quality p.
print("integrated quality q of a majority vote (equal labelers, quality p):")
for p in (0.6, 0.7, 0.9):
    qs = [sum(comb(n, i) * p ** (n - i) * (1 - p) ** i for i in range(n // 2 + 1)) for n in (1, 3, 5, 11)]
    print("  p=%.1f  1 label %.3f  3 labels %.3f  5 labels %.3f  11 labels %.3f" % (p, *qs))

# A synthetic pool of 30 workers. Each has a sensitivity (says 1 when truth is 1)
# and a specificity (says 0 when truth is 0).
kinds = ["careful"] * 10 + ["sloppy"] * 10 + ["spammer"] * 6 + ["yes-sayer"] * 4
sens = np.array([0.92] * 10 + [0.72] * 10 + [0.50] * 6 + [0.95] * 4)
spec = np.array([0.92] * 10 + [0.72] * 10 + [0.50] * 6 + [0.35] * 4)
W = len(kinds)
N, PREV, PRICE = 2000, 0.3, 0.02  # items, share of positives, dollars per label
truth = (rng.uniform(size=N) < PREV).astype(int)


def answer(w, y):
    p_one = np.where(y == 1, sens[w], 1 - spec[w])
    return (rng.uniform(size=len(y)) < p_one).astype(int)


def collect(k, pool):
    workers = np.array([rng.choice(pool, k, replace=False) for _ in range(N)])
    labels = np.array([answer(workers[:, j], truth) for j in range(k)]).T
    return workers, labels


def majority(labels):
    ones = labels.sum(1)
    k = labels.shape[1]
    tie = ones * 2 == k
    return np.where(tie, rng.integers(0, 2, N), (ones * 2 > k).astype(int))


def dawid_skene(workers, labels, iters=50):
    post = labels.mean(1)  # start from the vote share
    for _ in range(iters):
        prior = post.mean()
        a = np.ones(W)
        b = np.ones(W)  # Laplace pseudocounts
        c = np.ones(W)
        d = np.ones(W)
        for j in range(labels.shape[1]):
            w, l = workers[:, j], labels[:, j]
            np.add.at(a, w, post * l)
            np.add.at(b, w, post * (1 - l))
            np.add.at(c, w, (1 - post) * (1 - l))
            np.add.at(d, w, (1 - post) * l)
        se, sp = a / (a + b), c / (c + d)
        log1 = np.full(N, np.log(prior))
        log0 = np.full(N, np.log(1 - prior))
        for j in range(labels.shape[1]):
            w, l = workers[:, j], labels[:, j]
            log1 += np.where(l == 1, np.log(se[w]), np.log(1 - se[w]))
            log0 += np.where(l == 1, np.log(1 - sp[w]), np.log(sp[w]))
        post = 1 / (1 + np.exp(log0 - log1))
    return (post > 0.5).astype(int), se, sp


everyone = np.arange(W)
print()
print("simulated pool: 10 careful (0.92/0.92), 10 sloppy (0.72/0.72), 6 spammers (0.50/0.50), 4 yes-sayers (0.95/0.35)")
print("labels/item  majority  Dawid-Skene  cost/item  $ per correct label (MV, DS)")
for k in (1, 3, 5, 7, 9):
    workers, labels = collect(k, everyone)
    mv = (majority(labels) == truth).mean()
    ds_pred, se, sp = dawid_skene(workers, labels)
    ds = (ds_pred == truth).mean()
    cost = k * PRICE
    print("  %d          %.3f     %.3f        $%.2f      $%.4f  $%.4f" % (k, mv, ds, cost, cost / mv, cost / ds))
    if k == 5:
        est = (se, sp)

print()
print("Dawid-Skene estimates at 5 labels/item (true sensitivity/specificity in brackets):")
for name, idx in (("careful", 0), ("sloppy", 10), ("spammer", 20), ("yes-sayer", 26)):
    grp = [i for i in range(W) if kinds[i] == name]
    print("  %-9s sensitivity %.2f [%.2f]  specificity %.2f [%.2f]"
          % (name, est[0][grp].mean(), sens[idx], est[1][grp].mean(), spec[idx]))

# Gold questions: every worker first answers 20 items with known answers.
GOLD = 20
gold_truth = (rng.uniform(size=GOLD) < PREV).astype(int)
gold_acc = np.array([(answer(np.full(GOLD, w), gold_truth) == gold_truth).mean() for w in range(W)])
kept = np.flatnonzero(gold_acc >= 0.75)
print()
print("gold filter: keep workers with >= 75%% right on %d gold items -> %d of %d kept" % (GOLD, len(kept), W))
print("  kept by type:", {t: sum(kinds[i] == t for i in kept) for t in ("careful", "sloppy", "spammer", "yes-sayer")})
overhead = W * GOLD * PRICE / N
for k in (3, 5):
    _, labels = collect(k, kept)
    mv = (majority(labels) == truth).mean()
    cost = k * PRICE + overhead
    print("  %d labels/item from kept workers: majority %.3f, cost/item $%.4f (incl. gold), $ per correct $%.4f"
          % (k, mv, cost, cost / mv))

# Label errors in a test set: two models, one that has learned the annotators' systematic mistake.
M, ERR = 10000, 0.06
y_true = rng.integers(0, 2, M)
wrong = rng.uniform(size=M) < ERR  # annotators flipped these labels systematically
y_given = np.where(wrong, 1 - y_true, y_true)
big = np.where(rng.uniform(size=M) < 0.95, np.where(wrong & (rng.uniform(size=M) < 0.8), y_given, y_true), 1 - y_true)
small = np.where(rng.uniform(size=M) < 0.93, y_true, 1 - y_true)
print()
print("test set with %.0f%% systematic label errors (%d of %d items):" % (100 * ERR, wrong.sum(), M))
for name, pred in (("big model", big), ("small model", small)):
    print("  %-11s accuracy on given labels %.3f   on corrected labels %.3f   on the mislabeled items %.3f"
          % (name, (pred == y_given).mean(), (pred == y_true).mean(), (pred[wrong] == y_true[wrong]).mean()))
