# A simulated LLM judge with configurable biases, compared with simulated
# human raters. No language model is called: the "judge" is a noisy scoring
# rule with a position bias, a length bias and a bonus for its own family.
import numpy as np

rng = np.random.default_rng(1802)
SKILL = np.array([0.3, 0.3, 0.0, -0.3])  # models J, M1, M2, M3; J shares the judge's family
N = 2000

# Each item: one prompt, two answers from two different models.
pair = np.array([rng.choice(4, 2, replace=False) for _ in range(N)])
q = SKILL[pair] + rng.normal(0, 1.0, (N, 2))  # true quality of answers 0 and 1
length = rng.normal(0, 1.0, (N, 2))  # standardized answer length, unrelated to quality


def human(qa, qb):  # True if a simulated human prefers answer a
    return qa - qb + rng.normal(0, 0.8, np.shape(qa)) > 0


def verdict(d, margin=0.3):
    return np.where(d > margin, 1, np.where(d < -margin, -1, 0))


def half(v):  # win rate of the +1 side, ties counted as half
    return np.mean(np.where(v == 1, 1.0, np.where(v == -1, 0.0, 0.5)))


def judge(qf, qs, lf, ls, own_f, own_s, pos=0.6, verb=0.4, self_bonus=0.3, margin=0.3):
    """One call: answer f shown first, s second. Returns +1 (first), -1 (second) or 0 (tie)."""
    d = (qf + verb * lf + self_bonus * own_f) - (qs + verb * ls + self_bonus * own_s)
    d = d + pos + rng.normal(0, 0.5, np.shape(qf))
    return verdict(d, margin), d


own = (pair == 0).astype(float)
h1, h2 = human(q[:, 0], q[:, 1]), human(q[:, 0], q[:, 1])
v01, d01 = judge(q[:, 0], q[:, 1], length[:, 0], length[:, 1], own[:, 0], own[:, 1])
v10, d10 = judge(q[:, 1], q[:, 0], length[:, 1], length[:, 0], own[:, 1], own[:, 0])
a_first, a_second = v01, -v10  # both coded as +1 = answer 0 preferred

print("1. position bias: the same %d pairs judged in both orders" % N)
print("   consistent %.3f   prefers first slot both times %.3f   prefers second both times %.3f"
      % (np.mean(a_first == a_second), np.mean((v01 == 1) & (v10 == 1)), np.mean((v01 == -1) & (v10 == -1))))
print("   win rate of answer 0 (ties as half): shown first %.3f, shown second %.3f; humans %.3f"
      % (half(a_first), half(a_second), np.mean(h1)))


def agreement(v):
    decided = v != 0
    return np.mean((v[decided] == 1) == h1[decided]), decided.mean()


rand_first = rng.uniform(0, 1, N) < 0.5
rows = [("answer 0 always shown first", a_first),
        ("random order, one call", np.where(rand_first, a_first, a_second)),
        ("swap; win only if both orders agree", np.where(a_first == a_second, a_first, 0)),
        ("swap; average the two score gaps", verdict((d01 - d10) / 2))]
print()
print("2. agreement with simulated human 1 on decided items (human 1 vs human 2: %.3f)" % np.mean(h1 == h2))
for label, v in rows:
    acc, dec = agreement(v)
    print("   %-38s agreement %.3f   decided %.3f   calls per item %d"
          % (label, acc, dec, 2 if "swap" in label else 1))
gapbin = np.digitize(np.abs(q[:, 0] - q[:, 1]), [0.5, 1.0, 2.0])
print("   by true quality gap |q0-q1|:   <0.5    0.5-1   1-2     >2")
print("   order conflict rate          " + "  ".join("%.3f" % np.mean(a_first[gapbin == b] != a_second[gapbin == b]) for b in range(4)))
avg = rows[3][1]
print("   agreement (averaged swap)    " + "  ".join("%.3f" % np.mean((avg[(gapbin == b) & (avg != 0)] == 1) == h1[(gapbin == b) & (avg != 0)]) for b in range(4)))


def swap_avg(qa, qb, la, lb, oa, ob, **kw):
    _, d1 = judge(qa, qb, la, lb, oa, ob, **kw)
    _, d2 = judge(qb, qa, lb, la, ob, oa, **kw)
    return (d1 - d2) / 2  # > 0 means a preferred; the position term cancels


# 3. Verbosity: pad 500 answers with repeated content (longer, slightly worse).
print()
print("3. padding attack on 500 answers (+1.5 sd length, -0.1 quality)")
qa, la = q[:500, 0], length[:500, 0]
zeros = np.zeros(500)
print("   simulated humans prefer the padded copy: %.3f" % np.mean(human(qa - 0.1, qa)))
for verb in (0.0, 0.2, 0.4, 0.8):
    d = swap_avg(qa - 0.1, qa, la + 1.5, la, zeros, zeros, verb=verb)
    print("   judge length weight %.1f prefers the padded copy: %.3f" % (verb, np.mean(verdict(d) == 1)))

# 4. Self-preference: model J's win rate against the other three.
print()
print("4. win rate of model J (same family as the judge), ties counted as half")
has_j = (pair == 0).any(axis=1)
j_is_0 = pair[has_j, 0] == 0
qj = np.where(j_is_0, q[has_j, 0], q[has_j, 1])
qo = np.where(j_is_0, q[has_j, 1], q[has_j, 0])
lj = np.where(j_is_0, length[has_j, 0], length[has_j, 1])
lo = np.where(j_is_0, length[has_j, 1], length[has_j, 0])
ones, nil = np.ones(len(qj)), np.zeros(len(qj))


def win_rate(d):
    return half(verdict(d))


print("   simulated humans:                  %.3f   (%d comparisons)" % (np.mean(human(qj, qo)), len(qj)))
own_judge = swap_avg(qj, qo, lj, lo, ones, nil)
other_judges = [swap_avg(qj, qo, lj, lo, ones, nil, self_bonus=0.0) for _ in range(2)]
print("   judge from J's family:             %.3f" % win_rate(own_judge))
print("   judge from another family:         %.3f" % win_rate(other_judges[0]))
print("   panel of 3 (own + 2 others), mean: %.3f" % win_rate((own_judge + other_judges[0] + other_judges[1]) / 3))

# 5. Single-answer grading: integer scores versus probability-weighted scores.
print()
print("5. single-answer grading of 200 answers on a 1-5 scale")
qs = rng.normal(0, 1, 200)
k = np.arange(1, 6)
logits = -((k[None, :] - (3 + 0.8 * qs[:, None] + rng.normal(0, 0.3, (200, 1)))) ** 2) / 0.8
prob = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
integer = k[prob.argmax(axis=1)]
weighted = prob @ k


def ranks(x):
    order = np.argsort(x, kind="stable")
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    for v in np.unique(x):
        r[x == v] = r[x == v].mean()  # average rank for ties
    return r


def spearman(x, y):
    return np.corrcoef(ranks(x), ranks(y))[0, 1]


print("   distinct scores: integer %d, weighted %d" % (len(np.unique(integer)), len(np.unique(np.round(weighted, 6)))))
print("   share of answers with the most common integer score: %.3f" % (np.bincount(integer).max() / 200))
print("   Spearman correlation with true quality: integer %.3f, weighted %.3f"
      % (spearman(integer, qs), spearman(weighted, qs)))

# 6. What the mitigations cost in judge calls.
print()
print("6. judge calls for 80 prompts")
for m in (6, 12, 24):
    pairs = m * (m - 1) // 2
    print("   %2d models: single grading %5d   all pairs once %6d   all pairs, both orders %6d"
          "   both orders x 3 samples %6d" % (m, 80 * m, 80 * pairs, 160 * pairs, 480 * pairs))
