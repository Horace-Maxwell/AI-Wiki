import numpy as np

# Illustrative only: a count-based next-token model trained on synthetic token
# sequences. The "works" are random sequences; duplication counts are chosen by us.

rng = np.random.default_rng(0)
V = 100         # vocabulary size
L = 32          # tokens per document
PREFIX = 8      # tokens given as the prompt
ORDER = 3       # the model looks at the previous 3 tokens
DUPS = [0, 1, 2, 4, 8, 16, 32, 64, 128]
PER_BUCKET = 50

# A random first-order Markov chain: each token can be followed by 10 others.
P = np.zeros((V, V))
for a in range(V):
    nxt = rng.choice(V, size=10, replace=False)
    P[a, nxt] = rng.dirichlet(np.ones(10))


pi = np.full(V, 1.0 / V)
for _ in range(500):
    pi = pi @ P  # long-run token frequencies, so documents start like typical text


def sample_doc():
    doc = [int(rng.choice(V, p=pi / pi.sum()))]
    for _ in range(L - 1):
        doc.append(int(rng.choice(V, p=P[doc[-1]])))
    return doc


def near_copy(doc):
    """Change one random token after the prompt: a near-duplicate."""
    out = list(doc)
    i = int(rng.integers(PREFIX, L))
    out[i] = (out[i] + 1 + int(rng.integers(V - 1))) % V
    return out


def add_counts(counts, docs):
    """Count the next token given the previous ORDER tokens (a dict of arrays)."""
    for doc in docs:
        for i in range(ORDER, len(doc)):
            key = tuple(doc[i - ORDER:i])
            if key not in counts:
                counts[key] = np.zeros(V)
            counts[key][doc[i]] += 1


def next_counts(base, extra, context):
    zero = np.zeros(V)
    return base.get(context, zero) + extra.get(context, zero)


def dedup(docs):
    seen, out = set(), []
    for doc in docs:
        if tuple(doc) not in seen:
            seen.add(tuple(doc))
            out.append(doc)
    return out


def extraction(base, extra, docs):
    """Greedy decoding from the 8-token prompt; compare with the true 24-token suffix."""
    exact, matched = 0, 0.0
    for doc in docs:
        out = list(doc[:PREFIX])
        while len(out) < L:
            row = next_counts(base, extra, tuple(out[-ORDER:]))
            if row.sum() == 0:
                row = P[out[-1]]  # unseen context: fall back to the chain itself
            out.append(int(np.argmax(row)))
        same = np.array(out[PREFIX:]) == np.array(doc[PREFIX:])
        exact += bool(same.all())
        matched += same.mean()
    return exact / len(docs), matched / len(docs)


background = [sample_doc() for _ in range(3000)]
base = {}
add_counts(base, background)

def rate(base, docs, make_copies):
    """Each target is added to the background on its own, then prompted."""
    exact, matched = 0.0, 0.0
    for doc in docs:
        extra = {}
        add_counts(extra, make_copies(doc))
        e, m = extraction(base, extra, [doc])
        exact += e
        matched += m
    return exact / len(docs), matched / len(docs)


print("Share of target suffixes (24 tokens) reproduced exactly from an 8-token prompt")
print("(each target is added, with its copies, to 3000 background documents)")
print("copies   raw    raw: share of tokens right   exact dedup   near copies + exact dedup")
for d in DUPS:
    targets = [sample_doc() for _ in range(PER_BUCKET)]
    raw = rate(base, targets, lambda doc: [doc] * d)
    exact_dedup = rate(base, targets, lambda doc: dedup([doc] * d))
    near = rate(base, targets, lambda doc: dedup([doc] + [near_copy(doc) for _ in range(d - 1)]) if d else [])
    print(f"{d:6d}   {raw[0]:.2f}   {raw[1]:26.2f}   {exact_dedup[0]:11.2f}   {near[0]:25.2f}")

# Why a copy wins: at each step its own count must beat the strongest rival.
doc = background[0]
gaps = []
for i in range(PREFIX, L):
    row = base[tuple(doc[i - ORDER:i])]
    rival = np.max(np.delete(row, doc[i]))
    gaps.append(rival - row[doc[i]])
print()
print("One background document (seen once): at each of its 24 steps, how far its own")
print("next-token count trails the strongest rival")
print(f"   steps already won (rival count lower): {sum(g < 0 for g in gaps)} of 24")
print(f"   largest gap: {max(gaps):.0f}, so {int(max(gaps)) + 1} extra copies would win every step")
