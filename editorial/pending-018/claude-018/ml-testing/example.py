import math
import numpy as np

# Synthetic test suite for a toy sentiment scorer, written for teaching.
# No real model, dataset or library is tested; every word list is invented.

WEIGHTS = {"good": 2, "great": 3, "love": 3, "like": 2, "nice": 2,
           "bad": -2, "awful": -3, "hate": -3, "slow": -1, "lame": -2}
NEGATORS = {"not", "don't", "didn't"}          # "never" is missing on purpose


def tokens(text, strip_apostrophes=False):
    text = text.lower().replace(".", " ").replace(",", " ")
    if strip_apostrophes:
        text = text.replace("'", "")
    return text.split()


def score(text, strip_apostrophes=False):
    words = tokens(text, strip_apostrophes)
    total, flip = 0.0, 1
    for w in words:
        if w in NEGATORS:
            flip = -1
            continue
        total += flip * WEIGHTS.get(w, 0)
        flip = 1
    return total / max(len(words), 1)          # mean weight per word


def label(text, **kw):
    s = score(text, **kw)
    return "pos" if s > 0.05 else "neg" if s < -0.05 else "neutral"


def failure_rate(cases):
    return sum(cases) / len(cases)


# 1. Unit test of feature code: one-hot encoding with an unknown bucket.
def one_hot(values, vocab):
    out = np.zeros((len(values), len(vocab) + 1))
    for i, v in enumerate(values):
        out[i, vocab.index(v) + 1 if v in vocab else 0] = 1
    return out

enc = one_hot(["red", "blue", "teal"], ["red", "blue"])
print("unit test one_hot: rows sum to 1:", bool(np.all(enc.sum(1) == 1)),
      "| unseen 'teal' -> unknown bucket:", bool(enc[2, 0] == 1))

# 2. Data validation: schema checks on a small synthetic batch.
rng = np.random.default_rng(0)
age = rng.integers(18, 80, 200).astype(float)
age[[5, 17]] = [-3, 140]                       # impossible values
age[[40, 41, 42]] = np.nan                     # missing values
country = rng.choice(["DE", "FR", "JP"], 200).astype(object)
country[60] = "Mars"                           # unexpected category
checks = {"age missing": np.isnan(age),
          "age outside [0, 120]": (age < 0) | (age > 120),
          "country not in schema": ~np.isin(country, ["DE", "FR", "JP"])}
for name, bad in checks.items():
    print(f"data check {name:22s}: {int(bad.sum())} of 200 rows fail")

# 3. Behaviour tests in the style of CheckList (MFT, INV, DIR).
negs = ["do not", "don't", "never", "didn't"]
verbs = ["like", "love"]
things = ["food", "flight", "service", "seat", "crew"]
mft = [label(f"I {n} {v} the {t}.") != "neg" for n in negs for v in verbs for t in things]
places = ["Paris", "Lagos", "Nice", "Lima", "Oslo", "Quito", "Hanoi", "Cairo", "Perth", "Turin"]
inv = []
for t in things:
    for a in places:
        for b in places:
            if a != b:
                s1 = f"The {t} on the way to {a} was bad."
                s2 = f"The {t} on the way to {b} was bad."
                inv.append(label(s1) != label(s2))
bases = ["awful.", "I hate it.", "The crew was bad.", "Not good at all.",
         "I hate the awful food.", "Great flight.", "The seat was lame."]
tails = [" It was slow.", " You are lame.", " The food was bad."]
dir_ = [score(b + t) - score(b) > 0.1 for b in bases for t in tails]
b, t = bases[0], tails[0]
print()
print(f"MFT negation ({len(mft)} cases): failure rate {failure_rate(mft):.1%}")
print(f"INV change place name ({len(inv)} cases): failure rate {failure_rate(inv):.1%}")
print(f"DIR add negative phrase ({len(dir_)} cases): failure rate {failure_rate(dir_):.1%}")
print(f"  e.g. score({b!r}) = {score(b):.2f}, score({b + t!r}) = {score(b + t):.2f}")

# 4. Golden-set regression test: a tokenizer refactor strips apostrophes.
golden = []
for t in things:
    for adj, y in [("great", "pos"), ("good", "pos"), ("awful", "neg"), ("bad", "neg"), ("fine", "neutral")]:
        golden.append((f"The {t} was {adj}.", y))
    for v, y in [("like", "pos"), ("love", "pos"), ("hate", "neg")]:
        golden.append((f"I {v} the {t}.", y))
golden += [("I don't like the food.", "neg"), ("I didn't love the flight.", "neg"),
           ("I never liked the crew.", "neg")]
old = [label(x) for x, _ in golden]
new = [label(x, strip_apostrophes=True) for x, _ in golden]
truth = [y for _, y in golden]
acc_old = np.mean([p == y for p, y in zip(old, truth)])
acc_new = np.mean([p == y for p, y in zip(new, truth)])
flips = [x for (x, _), a, b in zip(golden, old, new) if a != b]
print()
print(f"golden set: {len(golden)} examples, accuracy {acc_old:.3f} -> {acc_new:.3f}")
print(f"  aggregate gate (drop <= 0.05): {'pass' if acc_old - acc_new <= 0.05 else 'FAIL'}")
print(f"  flip gate (no prediction changes): {'pass' if not flips else 'FAIL'}, "
      f"{len(flips)} flips, e.g. {flips[0]!r}")

# 5. Training smoke test: tiny logistic regression, a few gradient steps.
X = rng.normal(size=(8, 3))
y = (X[:, 0] + 0.5 * X[:, 1] > 0).astype(float)


def train(X, y, steps, lr=0.5, sign=1.0):
    w = np.zeros(X.shape[1])
    losses = []
    for _ in range(steps):
        p = 1 / (1 + np.exp(-X @ w))
        losses.append(float(-np.mean(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))))
        w -= lr * sign * X.T @ (p - y) / len(y)
    return w, losses

for name, sgn in [("correct gradient", 1.0), ("sign bug", -1.0)]:
    w, L = train(X, y, 200, sign=sgn)
    acc = np.mean(((X @ w) > 0) == y)
    ok = L[5] < L[0] and np.isfinite(L).all() and acc == 1.0
    print(f"smoke test, {name:16s}: loss {L[0]:.3f} -> {L[5]:.3f} after 5 steps, "
          f"train acc after 200 steps {acc:.2f}: {'pass' if ok else 'FAIL'}")

# 6. Flaky tests from unseeded training: 400 runs with different seeds.
Xd = rng.normal(size=(300, 5))
yd = (Xd @ np.array([1.0, -1.0, 0.5, 0.0, 0.0]) + rng.normal(0, 1.0, 300) > 0).astype(float)
Xtr, ytr, Xte, yte = Xd[:200], yd[:200], Xd[200:], yd[200:]


def sgd_run(seed, epochs=3, lr=0.3):
    r = np.random.default_rng(seed)
    w = r.normal(0, 0.5, 5)
    for _ in range(epochs):
        for i in r.permutation(200)[:60]:       # a short, noisy run
            p = 1 / (1 + math.exp(-Xtr[i] @ w))
            w -= lr * (p - ytr[i]) * Xtr[i]
    return np.mean(((Xte @ w) > 0) == yte), w

runs = [sgd_run(s) for s in range(400)]
accs = np.array([a for a, _ in runs])
mu, sd = accs.mean(), accs.std()
strict = 0.78
tol = 0.70
print()
print(f"test accuracy over 400 seeds: mean {mu:.3f}, sd {sd:.3f}, "
      f"min {accs.min():.2f}, max {accs.max():.2f}")
print(f"strict test acc >= {strict}: fails in {np.mean(accs < strict):.1%} of runs "
      f"(normal approx {0.5 * math.erfc((mu - strict) / (sd * math.sqrt(2))):.1%})")
print(f"tolerance test acc >= {tol} ({(mu - tol) / sd:.1f} sd below the mean): "
      f"fails in {np.mean(accs < tol):.1%} of runs")
same_w = [np.array_equal(runs[i][1], runs[i + 1][1]) for i in range(0, 400, 2)]
same_acc = [runs[i][0] == runs[i + 1][0] for i in range(0, 400, 2)]
print(f"exact-equality tests on 200 pairs of runs with different seeds: weights equal "
      f"{np.mean(same_w):.0%}, test accuracy equal {np.mean(same_acc):.0%}")
print("same seed twice gives identical weights:", np.array_equal(sgd_run(7)[1], sgd_run(7)[1]))
