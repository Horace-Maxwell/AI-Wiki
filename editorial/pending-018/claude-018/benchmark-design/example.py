import numpy as np

rng = np.random.default_rng(1958)
sigmoid = lambda x: 1.0 / (1.0 + np.exp(-x))

# 1. How many items separate two models? Paired items, McNemar test at alpha = 0.05.
print("power of McNemar's test (models disagree on 15% of items)")
for gap in [0.01, 0.02, 0.03, 0.05]:
    p_only_b, p_only_a = (0.15 + gap) / 2, (0.15 - gap) / 2
    row = []
    for n in [100, 300, 1000, 3000, 10000]:
        cells = rng.multinomial(n, [p_only_b, p_only_a, 1 - 0.15], size=4000)
        b, c = cells[:, 0], cells[:, 1]
        chi2 = (b - c) ** 2 / np.maximum(b + c, 1)
        row.append(((chi2 > 3.841) & (b > c)).mean())
    print(f"  gap={gap:.2f}  " + "  ".join(f"n={n}:{pw:.2f}" for n, pw in zip([100, 300, 1000, 3000, 10000], row)))

# 2. Headroom and saturation: five model generations on an easy and a hard test.
abilities = np.array([-1.0, 0.0, 1.0, 2.0, 3.0])
easy = rng.normal(-1.5, 1.0, 1000)
hard = rng.normal(1.5, 1.0, 1000)
print("\nexpected accuracy of five model generations")
for name, items in [("easy", easy), ("hard", hard)]:
    acc = np.array([sigmoid(1.7 * (a - items)).mean() for a in abilities])
    print(f"  {name}: " + " ".join(f"{x:.3f}" for x in acc) + "   step gains: " + " ".join(f"{x:+.3f}" for x in np.diff(acc)))

# 3. Label noise caps what a test can show (binary labels, 5% flipped at random).
eps = 0.05
print("\nmeasured accuracy with 5% wrong labels")
for true_acc in [0.90, 0.95, 0.99, 1.00]:
    print(f"  true={true_acc:.2f} -> measured={(1 - eps) * true_acc + eps * (1 - true_acc):.3f}")

# 4. Annotation shortcut: a hypothesis-only rule on a synthetic 3-class inference test.
def make_set(n, p_neg, mean_len):
    label = rng.integers(0, 3, n)  # 0 entail, 1 neutral, 2 contradict
    has_neg = rng.random(n) < np.array(p_neg)[label]
    length = rng.poisson(np.array(mean_len)[label])
    return label, has_neg, length


def shortcut_predict(has_neg, length):
    return np.where(has_neg, 2, np.where(length >= 9, 1, 0))


for name, p_neg, mean_len in [("artifact-laden", [0.05, 0.08, 0.60], [6.0, 10.0, 8.0]),
                              ("balanced", [0.20, 0.20, 0.20], [8.0, 8.0, 8.0])]:
    label, has_neg, length = make_set(3000, p_neg, mean_len)
    guess = shortcut_predict(has_neg, length)
    easy_mask = guess == label
    reads_premise = rng.random(label.size) < 0.5
    model = np.where(reads_premise, label, guess)
    print(f"\n{name} test: majority-class={np.bincount(label).max() / label.size:.3f} "
          f"hypothesis-only rule={easy_mask.mean():.3f}")
    print(f"  model that reads the premise half the time: full={(model == label).mean():.3f} "
          f"easy={(model == label)[easy_mask].mean():.3f} hard={(model == label)[~easy_mask].mean():.3f}")
