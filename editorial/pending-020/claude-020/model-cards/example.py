# A model card in miniature, on synthetic data only.
# Part 1 evaluates an invented binary classifier overall and disaggregated
# by two factors (group, input condition) with 95% Wilson intervals.
# Part 2 renders the numbers into a short model-card table.
# Part 3 scores the completeness of six invented model cards.
import numpy as np

rng = np.random.default_rng(0)  # fixed seed, chosen before running, not tuned

# Part 1. Synthetic test set: 4000 items in four cells.
# Each cell has its own true error rates; the evaluator does not see them.
CELLS = [  # group, condition, share of test set, true FPR, true FNR
    ("A", "clear", 0.56, 0.05, 0.06),
    ("A", "noisy", 0.24, 0.08, 0.12),
    ("B", "clear", 0.14, 0.06, 0.08),
    ("B", "noisy", 0.06, 0.10, 0.30),
]
N, PREVALENCE = 4000, 0.4
group, cond, y, yhat = [], [], [], []
for g, c, share, fpr, fnr in CELLS:
    n = int(round(share * N))
    labels = rng.random(n) < PREVALENCE
    flip = np.where(labels, rng.random(n) < fnr, rng.random(n) < fpr)
    group += [g] * n
    cond += [c] * n
    y.append(labels)
    yhat.append(labels ^ flip)
group, cond = np.array(group), np.array(cond)
y, yhat = np.concatenate(y), np.concatenate(yhat)


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return p, centre - half, centre + half


def metrics(mask):
    t, p = y[mask], yhat[mask]
    acc = wilson(int(np.sum(t == p)), int(mask.sum()))
    fpr = wilson(int(np.sum(p & ~t)), int(np.sum(~t)))
    fnr = wilson(int(np.sum(~p & t)), int(np.sum(t)))
    return int(mask.sum()), acc, fpr, fnr


def fmt(m):
    return "%.3f [%.3f, %.3f]" % m


slices = [("overall", np.ones(len(y), bool))]
slices += [("group=" + g, group == g) for g in ("A", "B")]
slices += [("condition=" + c, cond == c) for c in ("clear", "noisy")]
slices += [("%s & %s" % (g, c), (group == g) & (cond == c))
           for g in ("A", "B") for c in ("clear", "noisy")]

print("Part 1: disaggregated evaluation at threshold 0.5 (95% Wilson intervals)")
print("%-16s %5s  %-22s %-22s %s" % ("slice", "n", "accuracy", "FPR", "FNR"))
rows = {}
for name, mask in slices:
    n, acc, fpr, fnr = metrics(mask)
    rows[name] = (n, acc, fpr, fnr)
    print("%-16s %5d  %-22s %-22s %s" % (name, n, fmt(acc), fmt(fpr), fmt(fnr)))
worst = max(rows, key=lambda k: rows[k][3][0])
best = min(rows, key=lambda k: rows[k][3][0])
print("largest FNR: %s %.3f; smallest FNR: %s %.3f; gap %.3f"
      % (worst, rows[worst][3][0], best, rows[best][3][0],
         rows[worst][3][0] - rows[best][3][0]))
n_pos = int(np.sum(y[(group == "B") & (cond == "noisy")]))
print("positives in B & noisy: %d; FNR interval width %.3f"
      % (n_pos, rows["B & noisy"][3][2] - rows["B & noisy"][3][1]))

# Part 2. A minimal model card built from the numbers above.
print()
print("Part 2: minimal model card (synthetic)")
card = [
    ("Model details", "toy binary classifier v1, synthetic, 2026"),
    ("Intended use", "teaching example; not for decisions about people"),
    ("Factors", "group (A, B); input condition (clear, noisy)"),
    ("Metrics", "accuracy, FPR, FNR at threshold 0.5; 95% Wilson intervals"),
    ("Evaluation data", "4000 synthetic items, 40% positive"),
    ("Training data", "not applicable: predictions are simulated"),
    ("Quantitative analyses", "overall acc %.3f; worst-cell FNR %.3f (%s)"
     % (rows["overall"][1][0], rows[worst][3][0], worst)),
    ("Ethical considerations", "groups are invented labels"),
    ("Caveats", "B & noisy has only %d positives; wide interval" % n_pos),
]
for k, v in card:
    print("| %-22s | %-58s |" % (k, v))

# Part 3. Completeness of six invented cards over the nine sections.
SECTIONS = ["details", "intended_use", "factors", "metrics", "eval_data",
            "train_data", "quant", "ethics", "caveats"]
PRESENT = np.array([  # 1 = section present
    [1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 1, 0, 1, 1, 1, 1, 0, 0],
    [1, 0, 0, 0, 0, 1, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 1, 0, 1, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 1, 0, 0],
])
# Depth check on the quantitative section: disaggregated AND has intervals.
DISAGG = np.array([1, 0, 0, 0, 1, 0])
HAS_CI = np.array([1, 0, 0, 1, 0, 0])
print()
print("Part 3: completeness of six synthetic cards over %d sections" % len(SECTIONS))
completeness = PRESENT.mean(axis=1)
for j, c in enumerate(completeness):
    deep = PRESENT[j, SECTIONS.index("quant")] and DISAGG[j] and HAS_CI[j]
    print("card %d: %d/9 sections = %.2f; quantitative section disaggregated with CIs: %s"
          % (j + 1, PRESENT[j].sum(), c, "yes" if deep else "no"))
fill = PRESENT.mean(axis=0)
print("fill rate by section: " + ", ".join("%s %.2f" % (s, f) for s, f in zip(SECTIONS, fill)))
print("mean completeness %.3f; cards at 9/9: %d; of those passing the depth check: %d"
      % (completeness.mean(), int(np.sum(completeness == 1)),
         int(np.sum((completeness == 1) & (DISAGG == 1) & (HAS_CI == 1)))))
