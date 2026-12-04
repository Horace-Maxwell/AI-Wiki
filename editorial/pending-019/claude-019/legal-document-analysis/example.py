# Toy: technology-assisted review (rank, review to a cutoff, estimate recall
# from a random sample) and span-level scoring of clause extraction.
# Every document, score, clause and prediction is synthetic.
import math
import numpy as np

rng = np.random.default_rng(2011)


def wilson(x, n, z=1.96):
    """95% Wilson score interval for a binomial proportion x/n."""
    if n == 0:
        return 0.0, 1.0
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, c - h), min(1.0, c + h)


# Part 1: a review collection of 50,000 documents, 1.5% responsive.
N, PREV = 50_000, 0.015
rel = rng.random(N) < PREV
score = rng.normal(0.0, 1.0, N) + 2.6 * rel  # a classifier's relevance score
order = np.argsort(-score)
R = int(rel.sum())
print("collection: %d documents, %d responsive (%.1f%%)" % (N, R, 100 * R / N))
print()
print("review the top-ranked documents, stop at a cutoff:")
print("  reviewed   share of collection   responsive found   true recall   precision")
for cut in (1000, 2000, 4000, 8000):
    found = int(rel[order[:cut]].sum())
    print("  %6d        %5.1f%%              %4d              %.3f        %.3f"
          % (cut, 100 * cut / N, found, found / R, found / cut))

CUT = 4000
reviewed = np.zeros(N, bool)
reviewed[order[:CUT]] = True
found = int(rel[reviewed].sum())
true_recall = found / R
print()
print("chosen cutoff %d: true recall %.3f (unknown in practice)" % (CUT, true_recall))

# (a) direct estimate: a simple random sample of the whole collection.
for n in (1500, 6000):
    s = rng.choice(N, n, replace=False)
    rel_s = rel[s]
    hit = int((rel_s & reviewed[s]).sum())
    lo, hi = wilson(hit, int(rel_s.sum()))
    print("  random sample of %4d docs: %3d responsive in sample, %3d of them above cutoff"
          % (n, int(rel_s.sum()), hit))
    print("    recall estimate %.3f, 95%% interval [%.3f, %.3f]" % (hit / rel_s.sum(), lo, hi))

# (b) elusion estimate: sample only the discard pile, then add what was found.
discard = np.flatnonzero(~reviewed)
n_e = 1500
s = rng.choice(discard, n_e, replace=False)
miss = int(rel[s].sum())
lo_e, hi_e = wilson(miss, n_e)
D = len(discard)
est = found / (found + D * miss / n_e)
print("  elusion sample of %d discarded docs: %d responsive (elusion rate %.4f)"
      % (n_e, miss, miss / n_e))
print("    recall estimate %.3f, 95%% interval [%.3f, %.3f]"
      % (est, found / (found + D * hi_e), found / (found + D * lo_e)))

# How often does the direct 1500-document interval cover the true recall?
cover, width = 0, []
for _ in range(2000):
    s = rng.choice(N, 1500, replace=False)
    k_rel = int(rel[s].sum())
    lo, hi = wilson(int((rel[s] & reviewed[s]).sum()), k_rel)
    cover += lo <= true_recall <= hi
    width.append(hi - lo)
print("  2000 repeated 1500-doc samples: interval covers true recall %.1f%% of the time,"
      " median width %.3f" % (100 * cover / 2000, float(np.median(width))))

# Part 2: clause extraction scored at the span level (Jaccard >= 0.5 on token positions).
def jaccard(a, b):
    a, b = set(range(*a)), set(range(*b))
    return len(a & b) / len(a | b)


gold, pred = [], []  # spans as (contract, start, end); predictions carry a confidence
for c in range(300):
    for _ in range(rng.integers(1, 4)):
        st = int(rng.integers(0, 5000))
        ln = int(rng.integers(20, 80))
        gold.append((c, st, st + ln))
        if rng.random() < 0.85:  # the model finds this clause; each boundary is exact half the time
            a = st + (0 if rng.random() < 0.5 else int(rng.integers(-8, 9)))
            b = st + ln + (0 if rng.random() < 0.5 else int(rng.integers(-8, 9)))
            pred.append((c, a, b, rng.beta(5, 2)))
    for _ in range(rng.poisson(0.8)):  # spurious highlights
        st = int(rng.integers(0, 5000))
        pred.append((c, st, st + int(rng.integers(20, 80)), rng.beta(2, 4)))


def score_spans(pred, min_j, exact=False):
    used, tp = set(), 0
    for c, a, b, _ in sorted(pred, key=lambda p: -p[3]):
        best, bj = None, 0.0
        for g, (gc, gs, ge) in enumerate(gold):
            if gc != c or g in used:
                continue
            j = 1.0 if exact and (a, b) == (gs, ge) else (0.0 if exact else jaccard((a, b), (gs, ge)))
            if j > bj:
                best, bj = g, j
        if best is not None and bj >= min_j:
            used.add(best)
            tp += 1
    return tp, len(pred) - tp, len(gold) - tp


print()
print("clause extraction: %d gold clauses in 300 contracts, %d predicted spans" % (len(gold), len(pred)))
for label, mj, ex in (("Jaccard >= 0.5", 0.5, False), ("exact boundaries", 1.0, True)):
    tp, fp, fn = score_spans(pred, mj, ex)
    print("  %-17s TP %3d FP %3d FN %3d  precision %.3f  recall %.3f"
          % (label, tp, fp, fn, tp / (tp + fp), tp / (tp + fn)))

best_p = {}
for t in np.linspace(0.95, 0.05, 91):
    tp, fp, fn = score_spans([p for p in pred if p[3] >= t], 0.5)
    r, p = tp / (tp + fn), (tp / (tp + fp) if tp + fp else 1.0)
    for level in (0.6, 0.8):
        if r >= level and p > best_p.get(level, -1):
            best_p[level] = p
for level in (0.6, 0.8):
    print("  precision at %.0f%% recall (best threshold): %.3f" % (100 * level, best_p[level]))
print("  the model's maximum recall is %.3f, so no threshold reaches 90%% recall here"
      % (score_spans(pred, 0.5)[0] / len(gold)))
