import numpy as np

rng = np.random.default_rng(2018)
VOCAB, N_DOCS, DOC_LEN, N_ITEMS, ITEM_LEN = 5000, 2000, 150, 300, 24
zipf = 1.0 / np.arange(1, VOCAB + 1) ** 1.1
zipf /= zipf.sum()

# Synthetic web corpus and benchmark items drawn from the same word distribution.
corpus = rng.choice(VOCAB, size=(N_DOCS, DOC_LEN), p=zipf)
items = rng.choice(VOCAB, size=(N_ITEMS, ITEM_LEN), p=zipf)
difficulty = rng.normal(0.0, 1.0, N_ITEMS)

# Boilerplate: five 10-token phrases that recur across the web and in item templates.
boiler = rng.choice(VOCAB, size=(5, 10), p=zipf)
for d in range(N_DOCS):
    if rng.random() < 0.3:
        start = rng.integers(0, DOC_LEN - 10)
        corpus[d, start:start + 10] = boiler[rng.integers(5)]
templated = rng.random(N_ITEMS) < 0.15
items[templated, :10] = boiler[rng.integers(0, 5, templated.sum())]

# Popular (easier) items are more likely to be copied onto the web.
weights = np.exp(-0.8 * difficulty)
copied = rng.choice(N_ITEMS, size=90, replace=False, p=weights / weights.sum())
verbatim, paraphrased = copied[:60], copied[60:]
status = np.zeros(N_ITEMS, dtype=int)  # 0 clean, 1 verbatim copy, 2 paraphrase
status[verbatim], status[paraphrased] = 1, 2
host_docs = rng.choice(N_DOCS, size=90, replace=False)
for item, doc in zip(copied, host_docs):
    text = items[item].copy()
    if status[item] == 2:
        swap = rng.random(ITEM_LEN) < 0.25
        text[swap] = rng.choice(VOCAB, size=swap.sum(), p=zipf)
    start = rng.integers(0, DOC_LEN - ITEM_LEN)
    corpus[doc, start:start + ITEM_LEN] = text


def ngram_hashes(tokens, n):
    h = np.zeros(tokens.shape[:-1] + (tokens.shape[-1] - n + 1,), dtype=np.uint64)
    for j in range(n):
        h = h * np.uint64(1_000_003) + tokens[..., j:tokens.shape[-1] - n + 1 + j].astype(np.uint64)
    return h


def flag_dirty(n, max_docs=None):
    doc_h = ngram_hashes(corpus, n)
    pairs = np.unique(np.stack([doc_h.ravel(), np.repeat(np.arange(N_DOCS), doc_h.shape[1]).astype(np.uint64)]), axis=1)
    grams, doc_freq = np.unique(pairs[0], return_counts=True)
    if max_docs is not None:
        grams = grams[doc_freq <= max_docs]
    return np.isin(ngram_hashes(items, n), grams).any(axis=1)


print("n-gram overlap detector (truth: 60 verbatim, 30 paraphrased, 210 clean items)")
for n, max_docs in [(3, None), (5, None), (8, None), (8, 10), (13, None), (13, 10)]:
    dirty = flag_dirty(n, max_docs)
    tp = (dirty & (status > 0)).sum()
    print(f"  n={n:2d} doc-freq cap={str(max_docs):4s} flagged={dirty.sum():3d} precision={tp / max(dirty.sum(), 1):.3f} "
          f"recall verbatim={dirty[status == 1].mean():.3f} paraphrase={dirty[status == 2].mean():.3f} "
          f"false-flag rate on clean={dirty[status == 0].mean():.3f}")

# Simulated models: the large one memorizes items it saw, the small one cannot.
seen = status > 0
dirty = flag_dirty(8, 10)
sigmoid = lambda x: 1.0 / (1.0 + np.exp(-x))
print("\nclean-vs-dirty comparison (detector n=8, doc-freq cap 10)")
gaps, expected = {}, {}
for name, ability, memo in [("large", 0.5, 0.6), ("small", -0.5, 0.0)]:
    p_base = sigmoid(1.5 * (ability - difficulty))
    p = np.where(seen, p_base + memo * (1 - p_base), p_base)
    correct = rng.random(N_ITEMS) < p
    full, clean, dirt = correct.mean(), correct[~dirty].mean(), correct[dirty].mean()
    gaps[name], expected[name] = full - clean, p.mean() - p[~dirty].mean()
    print(f"  {name}: all={full:.3f} clean={clean:.3f} dirty={dirt:.3f} gap(all-clean)={full - clean:+.3f} "
          f"expected gap={p.mean() - p[~dirty].mean():+.3f} true inflation={p.mean() - p_base.mean():+.3f}")
print(f"  large gap minus small gap: observed={gaps['large'] - gaps['small']:+.3f} expected={expected['large'] - expected['small']:+.3f}")

# Canary strings help only for copies that keep them.
keeps_canary = rng.random(60) < 0.7
print(f"\ncanary filter: verbatim copies removed={keeps_canary.sum()} still in corpus={(~keeps_canary).sum()}")

# Time split: problems published before the training cutoff may be in the corpus.
months = np.repeat(np.arange(1, 13), 40)
before_cutoff = months <= 6
in_corpus = before_cutoff & (rng.random(months.size) < 0.7)
p_pass = np.where(in_corpus, 0.35 + 0.5 * 0.65, 0.35)
passed = rng.random(months.size) < p_pass
monthly = [passed[months == m].mean() for m in range(1, 13)]
print("\ntime split, pass rate by release month (cutoff after month 6):")
print("  " + " ".join(f"{r:.2f}" for r in monthly))
print(f"  before cutoff={passed[before_cutoff].mean():.3f} after cutoff={passed[~before_cutoff].mean():.3f}")

# Min-K% Prob on a toy language model: memorization lifts rare tokens most.
logp = np.log(zipf[items]) + rng.normal(0.0, 0.5, items.shape) + rng.normal(0.0, 0.5, (N_ITEMS, 1))
logp = np.where(seen[:, None], 0.9 * logp, logp)


def auc(score, label):
    ranks = score.argsort().argsort() + 1
    pos = label.sum()
    return (ranks[label].sum() - pos * (pos + 1) / 2) / (pos * (label.size - pos))


k = int(0.2 * ITEM_LEN)
mean_lp = logp.mean(axis=1)
min_k = np.sort(logp, axis=1)[:, :k].mean(axis=1)
print(f"\nmembership scores (AUC, seen vs unseen): mean log-prob={auc(mean_lp, seen):.3f} min-20% prob={auc(min_k, seen):.3f}")
