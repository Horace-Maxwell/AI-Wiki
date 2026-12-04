# Stress-testing a toy bag-of-words sentiment model (numpy only; all text is synthetic).
# Eight models share one pipeline and differ only in their random seed.
# They tie on an i.i.d. test set but behave differently on targeted tests.
import numpy as np

POS_V, NEG_V = ["loved", "enjoyed", "adored"], ["hated", "disliked", "loathed"]
POS_A, NEG_A = ["great", "superb", "charming"], ["dreadful", "dull", "clumsy"]
NOUNS = ["film", "movie", "story", "show"]
VOCAB = POS_V + NEG_V + POS_A + NEG_A + NOUNS + [
    "i", "it", "a", "never", "not", "and", "true", "is", "but", "the", "end", "was", "<unk>"]
INDEX = {w: k for k, w in enumerate(VOCAB)}
TYPO = {"great": "graet", "superb": "suberb", "charming": "charmign",
        "dreadful": "dredful", "dull": "dul", "clumsy": "clumsey"}


def featurize(texts):
    X = np.zeros((len(texts), len(VOCAB)))
    for r, t in enumerate(texts):
        for w in t.replace(",", " ").split():
            X[r, INDEX.get(w, INDEX["<unk>"])] += 1
    return X


def review(rng, label):
    v = rng.choice(POS_V if label else NEG_V)
    a = rng.choice(POS_A if label else NEG_A)
    return f"i {v} it, a {a} {rng.choice(NOUNS)}"


def dataset(rng, n, noise=0.1):
    y = rng.integers(0, 2, size=n)
    texts = [review(rng, lab) for lab in y]
    flip = rng.random(n) < noise
    return texts, np.where(flip, 1 - y, y)


def train(seed, X, y, steps=300, lr=0.5):
    r = np.random.default_rng(seed)
    w = r.normal(scale=1.0, size=X.shape[1])
    b = 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(X @ w + b)))
        w -= lr * X.T @ (p - y) / len(y)
        b -= lr * np.mean(p - y)
    return w, b


def score(model, texts):
    w, b = model
    return featurize(texts) @ w + b


def predict(model, texts):
    return (score(model, texts) > 0).astype(int)


data_rng = np.random.default_rng(1806)
tr_texts, tr_y = dataset(data_rng, 2000)
te_texts, te_y = dataset(data_rng, 4000)
Xtr = featurize(tr_texts)
models = [train(seed, Xtr, tr_y) for seed in range(8)]

# Stress suites built from templates (every combination of the word lists).
pairs = [(v, a, n, 1) for v in POS_V for a in POS_A for n in NOUNS] + \
        [(v, a, n, 0) for v in NEG_V for a in NEG_A for n in NOUNS]
base = [f"i {v} it, a {a} {n}" for v, a, n, _ in pairs]
gold = np.array([lab for *_, lab in pairs])
negated = [f"i never {v} it, it was not a {a} {n}" for v, a, n, _ in pairs]
distract = [t + ", and true is true" for t in base]
typo = [f"i {v} it, a {TYPO[a]} {n}" for v, a, n, _ in pairs]
verb_only = [f"i {v} it" for v, _, _, _ in pairs]
adj_only = [f"a {a} {n}" for _, a, n, _ in pairs]
dir_pos = [t + ", but the end was dull" for t, lab in zip(base, gold) if lab == 1]

rows, piv = [], []
print("seed  iid acc | MFT neg  INV distr  INV typo | verb-only adj-only | DIR   | consist")
for seed, m in enumerate(models):
    iid = np.mean(predict(m, te_texts) == te_y)
    p_base = predict(m, base)
    mft = np.mean(predict(m, negated) != 1 - gold)
    inv_d = np.mean(predict(m, distract) != p_base)
    inv_t = np.mean(predict(m, typo) != p_base)
    acc_v = np.mean(predict(m, verb_only) == gold)
    acc_a = np.mean(predict(m, adj_only) == gold)
    pos_base = [t for t, lab in zip(base, gold) if lab == 1]
    dir_fail = np.mean(score(m, dir_pos) > score(m, pos_base))
    # contrast set per pivot: the pivot, its antonym edit and its negated edit
    flipped = [f"i {POS_V[NEG_V.index(v)] if v in NEG_V else NEG_V[POS_V.index(v)]} it, a "
               f"{POS_A[NEG_A.index(a)] if a in NEG_A else NEG_A[POS_A.index(a)]} {n}"
               for v, a, n, _ in pairs]
    ok = (p_base == gold) & (predict(m, flipped) == 1 - gold) & \
         (predict(m, negated) == 1 - gold)
    piv.append(np.mean(p_base == gold))
    rows.append([iid, mft, inv_d, inv_t, acc_v, acc_a, dir_fail, ok.mean()])
    print(f"{seed:4d}   {iid:.3f}  |  {mft:.3f}    {inv_d:.3f}     {inv_t:.3f}  |"
          f"   {acc_v:.3f}     {acc_a:.3f}   | {dir_fail:.3f} |  {ok.mean():.3f}")

R = np.array(rows)
names = ["iid accuracy", "MFT negation failure", "INV distractor failure", "INV typo failure",
         "verb-only accuracy", "adjective-only accuracy", "DIR failure", "contrast consistency"]
perfect = [None, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0]
print("\nacross the 8 seeds: range (max - min), mean, seeds with a perfect score")
for k, name in enumerate(names):
    col = R[:, k]
    n_ok = "-" if perfect[k] is None else str(int(np.sum(col == perfect[k])))
    print(f"  {name:24s} range {col.max() - col.min():.3f}  mean {col.mean():.3f}  perfect {n_ok}")
print(f"  template (pivot) accuracy: min {min(piv):.3f}, max {max(piv):.3f}")
w0 = models[0][0]
print(f"\nseed 0 weights: 'loved' {w0[INDEX['loved']]:.2f}, 'great' {w0[INDEX['great']]:.2f}, "
      f"'not' {w0[INDEX['not']]:.2f}, 'true' {w0[INDEX['true']]:.2f}")
for seed in (1, 3):
    w = models[seed][0]
    shift_d = w[INDEX["and"]] + 2 * w[INDEX["true"]] + w[INDEX["is"]]
    shift_r = sum(w[INDEX[t]] for t in "but the end was dull".split())
    print(f"seed {seed}: 'and true is true' adds {shift_d:+.2f} to every score; "
          f"'but the end was dull' adds {shift_r:+.2f}")
print(f"test cases: {len(base)} per suite, {len(dir_pos)} for DIR; i.i.d. test set {len(te_y)}")
