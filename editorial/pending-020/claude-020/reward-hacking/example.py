import itertools
import math

import numpy as np

# Synthetic toy: best-of-n selection against a proxy reward.
# Each candidate answer has a genuine quality Q and two "loophole" amounts
# X1, X2 (think padding or flattery). The true reward dislikes loopholes a
# little; grader 1 is fooled by X1, grader 2 by X2.
#   true  U  = Q - 0.3 * (X1 + X2 - 2 E[X])
#   proxy R1 = U + X1            (true reward plus an exploitable term)
#   proxy R2 = U + X2
SEED, TRIALS, POOL, SIGMA, COST = 0, 1000, 4096, 0.6, 0.3
NS = [1, 4, 16, 64, 256, 1024, 4096]

rng = np.random.default_rng(SEED)
q = rng.standard_normal((TRIALS, POOL))
x1 = np.exp(SIGMA * rng.standard_normal((TRIALS, POOL)))
x2 = np.exp(SIGMA * rng.standard_normal((TRIALS, POOL)))
mean_x = math.exp(SIGMA ** 2 / 2)
true = q - COST * (x1 + x2 - 2 * mean_x)
proxy1 = true + x1
proxy_min = true + np.minimum(x1, x2)
rows = np.arange(TRIALS)


def best_of(score, n):
    pick = np.argmax(score[:, :n], axis=1)
    return pick


print("Part 1: best-of-n against one proxy (1000 trials per n)")
print(f"loophole sigma = {SIGMA}, true-reward cost per unit of loophole = {COST}")
print(f"corr(proxy, true) over all candidates = {np.corrcoef(proxy1.ravel(), true.ravel())[0, 1]:.3f}")
print("     n   KL(nats)  proxy  true(R1)  true(min of R1,R2)")
for n in NS:
    kl = math.log(n) - (n - 1) / n
    p1 = best_of(proxy1, n)
    pm = best_of(proxy_min, n)
    print(f"{n:6d} {kl:9.3f} {proxy1[rows, p1].mean():6.2f} {true[rows, p1].mean():9.2f}"
          f" {true[rows, pm].mean():19.2f}")
oracle = true.max(axis=1).mean()
print(f"best true reward in a pool of 4096 (oracle) = {oracle:.2f}")

# Part 2: a rare loophole. With probability P a candidate hits a bug that the
# proxy scores 6.0 but whose true reward is -3.0. Honest candidates score R = U.
P, BUG_PROXY, BUG_TRUE = 0.001, 6.0, -3.0
bug = rng.random((TRIALS, POOL)) < P
proxy_bug = np.where(bug, BUG_PROXY, q)
true_bug = np.where(bug, BUG_TRUE, q)
print()
print(f"Part 2: rare loophole, p = {P} per candidate, proxy {BUG_PROXY}, true {BUG_TRUE}")
print("     n  P(bug picked) sim / exact   true reward")
for n in NS:
    pick = best_of(proxy_bug, n)
    hit = bug[rows, pick].mean()
    exact = 1 - (1 - P) ** n
    print(f"{n:6d} {hit:14.3f} / {exact:5.3f} {true_bug[rows, pick].mean():13.2f}")

# Part 3: Skalse et al.'s cleaning-robot check. A policy cleans a subset of
# three rooms; J(policy) = sum of the room rewards it cleans. A pair of rewards
# is hackable on this policy set if some pair of policies is ordered strictly
# one way by the first reward and strictly the other way by the second.
policies = list(itertools.product([0, 1], repeat=3))


def witness(r_a, r_b):
    for p, s in itertools.combinations(policies, 2):
        ja = np.dot(p, r_a) - np.dot(s, r_a)
        jb = np.dot(p, r_b) - np.dot(s, r_b)
        if ja * jb < 0:
            return p, s
    return None


print()
print("Part 3: hackability over the 8 deterministic cleaning policies")
cases = [([1, 1, 1], [1, 0, 0]), ([1, 1, 1], [1, 1, 0]),
         ([1, 1.5, 2], [1, 1, 1]), ([1, 1.5, 3], [1, 1, 1])]
for r_true, r_proxy in cases:
    w = witness(r_true, r_proxy)
    verdict = "unhackable" if w is None else f"hackable, e.g. {w[0]} vs {w[1]}"
    print(f"true {r_true} proxy {r_proxy}: {verdict}")
