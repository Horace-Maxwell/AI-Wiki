import math
import random
import numpy as np

# Part 1: estimating pass@k from n samples per problem.
def pass_at_k(n, c, k):
    # 1 - P(all k drawn without replacement are wrong) = 1 - C(n-c, k) / C(n, k)
    if n - c < k:
        return 1.0
    prob_all_wrong = 1.0
    for j in range(k):
        prob_all_wrong *= (n - c - j) / (n - j)
    return 1.0 - prob_all_wrong

rng = np.random.default_rng(7)
PROBLEMS = 164
N = 20
p_true = rng.beta(0.3, 0.6, PROBLEMS)    # synthetic per-problem success probabilities
c = rng.binomial(N, p_true)

print(f"Part 1: {PROBLEMS} synthetic problems, n = {N} samples each, {c.sum()} correct samples in total")
print(f"  problems with c = 0: {(c == 0).sum()}, with c = n: {(c == N).sum()}")
print("  k   true pass@k   unbiased   naive per problem   naive pooled")
for k in [1, 5, 10]:
    true_k = np.mean(1 - (1 - p_true) ** k)
    unbiased = np.mean([pass_at_k(N, ci, k) for ci in c])
    naive = np.mean(1 - (1 - c / N) ** k)
    pooled = 1 - (1 - np.mean(c / N)) ** k
    print(f"  {k:<2d}  {true_k:11.3f}   {unbiased:8.3f}   {naive:17.3f}   {pooled:12.3f}")

REPS = 2000
C = rng.binomial(N, p_true, size=(REPS, PROBLEMS))
k = 10
true_k = np.mean(1 - (1 - p_true) ** k)
table = np.array([pass_at_k(N, ci, k) for ci in range(N + 1)])
unbiased_runs = table[C].mean(axis=1)
naive_runs = (1 - (1 - C / N) ** k).mean(axis=1)
print(f"  over {REPS} repeated evaluations, k = {k}: true {true_k:.4f}, "
      f"mean unbiased {unbiased_runs.mean():.4f} (sd {unbiased_runs.std():.4f}), "
      f"mean naive {naive_runs.mean():.4f} (sd {naive_runs.std():.4f})")

# Part 2: weak tests inflate pass rates.
# Task: return the second-largest distinct integer in a list, or None if there is none.
def reference(xs):
    distinct = sorted(set(xs))
    return distinct[-2] if len(distinct) >= 2 else None

def cand_correct(xs):
    best = second = None
    for x in xs:
        if best is None or x > best:
            best, second = x, best
        elif x != best and (second is None or x > second):
            second = x
    return second

def cand_ignores_duplicates(xs):
    s = sorted(xs)
    return s[-2] if len(s) >= 2 else None

def cand_zero_start(xs):
    best = second = 0
    for x in xs:
        if x > best:
            best, second = x, best
        elif best > x > second:
            second = x
    return second if len(set(xs)) >= 2 else None

def cand_crashes_on_short(xs):
    distinct = sorted(set(xs))
    return distinct[-2]

def cand_first_five(xs):
    distinct = sorted(set(xs[:5]))
    return distinct[-2] if len(distinct) >= 2 else None

candidates = {
    "correct": cand_correct,
    "ignores duplicates": cand_ignores_duplicates,
    "starts from zero": cand_zero_start,
    "crashes on short input": cand_crashes_on_short,
    "only reads first five items": cand_first_five,
}

weak_tests = [[3, 1, 2], [10, 20, 30, 40], [5, 9], [4]]
gen = random.Random(11)
edge_tests = [[7, 7, 3], [-5, -2, -9], [], [2, 2], [1, 2, 3, 4, 5, 6, 0, 99]]
random_tests = [[gen.randint(-50, 50) for _ in range(gen.randint(0, 12))] for _ in range(500)]
strong_tests = weak_tests + edge_tests + random_tests

def passes(fn, tests):
    for xs in tests:
        try:
            if fn(list(xs)) != reference(xs):
                return False
        except Exception:
            return False
    return True

print()
print(f"Part 2: one task, {len(weak_tests)} weak tests vs {len(strong_tests)} strong tests")
print("  candidate                      weak   strong")
for name, fn in candidates.items():
    print(f"  {name:29s}  {'pass' if passes(fn, weak_tests) else 'FAIL':5s}  {'pass' if passes(fn, strong_tests) else 'FAIL'}")

share = {"correct": 0.35, "ignores duplicates": 0.25, "starts from zero": 0.15,
         "crashes on short input": 0.15, "only reads first five items": 0.10}
names = list(share)
draws = rng.choice(len(names), size=200, p=[share[n] for n in names])
weak_ok = np.array([passes(candidates[names[d]], weak_tests) for d in draws])
strong_ok = np.array([passes(candidates[names[d]], strong_tests) for d in draws])
print(f"  200 simulated samples: correct by weak tests {weak_ok.sum()}, by strong tests {strong_ok.sum()}")
for kk in [1, 5]:
    print(f"  pass@{kk}: weak tests {pass_at_k(200, int(weak_ok.sum()), kk):.3f}, "
          f"strong tests {pass_at_k(200, int(strong_ok.sum()), kk):.3f}")
