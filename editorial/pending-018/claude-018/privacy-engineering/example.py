# Privacy engineering on synthetic data: why removing names fails, what k-anonymity
# costs, and how a toy model memorizes a planted secret. Everything here is invented.
import numpy as np

rng = np.random.default_rng(2024)
N = 20000
zip_code = rng.integers(0, 40, N)                 # 40 neighbouring ZIP codes
birth_year = rng.integers(1940, 2005, N)          # 65 birth years
birth_day = rng.integers(0, 365, N)               # day of the year
sex = rng.integers(0, 2, N)
diagnosis = rng.choice(5, N, p=[0.6, 0.2, 0.1, 0.06, 0.04])  # the sensitive column


def class_sizes(*cols):
    keys = np.zeros(N, dtype=np.int64)
    for c in cols:
        keys = keys * (int(c.max()) + 1) + c
    _, inverse, counts = np.unique(keys, return_inverse=True, return_counts=True)
    return counts[inverse], inverse


print("1. A health table with names removed (%d rows)" % N)
for label, cols in [("ZIP + birth date + sex", (zip_code, birth_year, birth_day, sex)),
                    ("ZIP + birth year + sex", (zip_code, birth_year, sex)),
                    ("birth date alone", (birth_year, birth_day))]:
    size, _ = class_sizes(*cols)
    print("  unique on %-24s %5.1f%% of rows" % (label + ":", 100 * np.mean(size == 1)))

voters = rng.random(N) < 0.6                      # a public list with names covers 60% of people
size, _ = class_sizes(zip_code, birth_year, birth_day, sex)
linked = voters & (size == 1)
print("  linking a public list (60%% of people) on ZIP, birth date, sex: %d of %d listed people"
      " re-identified (%.1f%%), each with a diagnosis" % (linked.sum(), voters.sum(), 100 * linked.mean() / voters.mean()))

print()
print("2. Generalizing the quasi-identifiers to reach k-anonymity")
print("  %-30s %5s %16s %18s %14s" % ("release", "k", "rows in class<5", "birth error (yrs)", "same-diagnosis"))
year = birth_year + birth_day / 365
levels = [("ZIP5, full birth date", zip_code, year, 1 / 365),
          ("ZIP5, birth month", zip_code, birth_year + (birth_day // 31) * 31 / 365, 31 / 365),
          ("ZIP5, birth year", zip_code, birth_year, 1),
          ("ZIP5, 5-year band", zip_code, 1940 + (birth_year - 1940) // 5 * 5, 5),
          ("ZIP4 area, birth year", zip_code // 10, birth_year, 1),
          ("ZIP4 area, 5-year band", zip_code // 10, 1940 + (birth_year - 1940) // 5 * 5, 5),
          ("ZIP4 area, 10-year band", zip_code // 10, 1940 + (birth_year - 1940) // 10 * 10, 10)]
for label, z, lo, width in levels:
    size, inverse = class_sizes(z, np.round(lo * 365).astype(np.int64), sex)
    err = np.mean(np.abs(year - (lo + width / 2)))  # birth time guessed as the middle of the released range
    kinds = np.bincount(np.unique(inverse * 5 + diagnosis) // 5)  # distinct diagnoses per class
    print("  %-30s %5d %15.1f%% %18.2f %13.1f%%"
          % (label, size.min(), 100 * np.mean(size < 5), err, 100 * np.mean(kinds[inverse] == 1)))

print()
print("3. A toy model memorizing a planted secret (5-digit code, 100000 possibilities)")
corpus = rng.integers(0, 10, (3000, 5))           # ordinary training lines: random codes
cands = np.array(np.meshgrid(*[np.arange(10)] * 5, indexing="ij")).reshape(5, -1).T


def contexts(seqs):
    start = np.full((len(seqs), 2), 10)
    padded = np.hstack([start, seqs])
    return [(padded[:, i], padded[:, i + 1], seqs[:, i]) for i in range(5)]


def exposure(canary, copies):
    data = np.vstack([corpus] + [canary[None, :]] * copies)
    counts = np.ones((11, 11, 10))                # add-one smoothing
    for a, b, d in contexts(data):
        np.add.at(counts, (a, b, d), 1)
    logp = np.log2(counts / counts.sum(axis=2, keepdims=True))
    score = sum(logp[a, b, d] for a, b, d in contexts(cands))
    mine = sum(logp[a, b, d] for a, b, d in contexts(canary[None, :]))[0]
    rank = np.sum(score >= mine)                  # ties count against the canary
    return np.log2(len(cands)) - np.log2(rank)


canaries = rng.integers(0, 10, (10, 5))
print("  copies of the canary in training -> median exposure over 10 canaries (max %.1f bits)" % np.log2(1e5))
for copies in [0, 1, 2, 4, 8, 16]:
    ex = [exposure(c, copies) for c in canaries]
    print("  %2d copies -> %5.1f bits" % (copies, np.median(ex)))
