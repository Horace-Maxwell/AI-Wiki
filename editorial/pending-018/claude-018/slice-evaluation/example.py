import math
import numpy as np

rng = np.random.default_rng(1859)
n = 20000

y = rng.integers(0, 2, n)
a = np.where(rng.random(n) < 0.95, y, 1 - y)
signal = y + rng.normal(0, 0.9, n)
score = 0.5 * signal + 1.0 * (a - 0.5)
pred = (score > 0.25).astype(int)
correct = pred == y

print("1) One model, one test set")
print(f"  overall accuracy {correct.mean():.3f} on {n} rows")
worst = None
for yy in (0, 1):
    for aa in (0, 1):
        g = (y == yy) & (a == aa)
        acc = correct[g].mean()
        print(f"  group y={yy} a={aa}: {g.sum():5d} rows ({g.mean():.3f} of data), accuracy {acc:.3f}")
        if worst is None or acc < worst[0]:
            worst = (acc, yy, aa)
print(f"  worst-group accuracy {worst[0]:.3f} (y={worst[1]}, a={worst[2]})")
minority = a != y
print(f"  rows where a disagrees with y: {minority.mean():.3f} of data, accuracy {correct[minority].mean():.3f}")


def one_sided_p(err, mask):
    k1, n1 = err[mask].sum(), mask.sum()
    k2, n2 = err[~mask].sum(), (~mask).sum()
    pooled = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (k1 / n1 - k2 / n2) / se
    return 0.5 * math.erfc(z / math.sqrt(2))


print("\n2) Searching many slices of metadata")
n_meta = 20
meta = rng.integers(0, 2, (n, n_meta)).astype(bool)
site = np.where(rng.random(n) < 0.7, minority, rng.random(n) < 0.05)
columns = [("site", site)] + [(f"m{j:02d}", meta[:, j]) for j in range(n_meta)]
slices = []
for name, col in columns:
    for val in (True, False):
        slices.append(((f"{name}={int(val)}",), col == val))
for i in range(len(columns)):
    for j in range(i + 1, len(columns)):
        for vi in (True, False):
            for vj in (True, False):
                mask = (columns[i][1] == vi) & (columns[j][1] == vj)
                label = (f"{columns[i][0]}={int(vi)}", f"{columns[j][0]}={int(vj)}")
                slices.append((label, mask))
err = ~correct
pvals = np.array([one_sided_p(err, mask) for _, mask in slices])
real = np.array([any(part.startswith("site=1") for part in label) for label, _ in slices])
m = len(slices)
print(f"  slices tested: {m} ({real.sum()} contain site=1, {m - real.sum()} do not)")


def report(name, reject):
    print(f"  {name:18s} flagged {reject.sum():4d}: with site=1 {np.sum(reject & real):3d}, without {np.sum(reject & ~real):3d}")


report("p < 0.05", pvals < 0.05)
report("Bonferroni", pvals < 0.05 / m)
order = np.argsort(pvals, kind="stable")
holm = np.zeros(m, dtype=bool)
for rank, idx in enumerate(order):
    if pvals[idx] <= 0.05 / (m - rank):
        holm[idx] = True
    else:
        break
report("Holm", holm)
best_false = order[~real[order]][0]
print(f"  smallest p among slices without site=1: {pvals[best_false]:.4f} for {' & '.join(slices[best_false][0])}")

print("\n3) Small slices are noisy")
for size in (25, 100, 400, 1600, 6400):
    half = 1.96 * math.sqrt(0.9 * 0.1 / size)
    print(f"  slice of {size:5d} rows at true accuracy 0.90: 95% interval about +/- {half:.3f}")
fair = rng.random((200, 25)) < 0.9
accs = fair.mean(axis=1)
print(f"  200 random slices of 25 rows, every row 90% likely correct:")
print(f"  observed accuracy min {accs.min():.2f}, max {accs.max():.2f}, share below 0.80: {np.mean(accs < 0.8):.3f}")
