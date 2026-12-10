import math

import numpy as np

# Synthetic toy, not a reproduction of any paper's experiment.
# A task is a chain of L small steps. An answer lists every intermediate value.
# A judge can check one step with accuracy A (a wrong check flips the verdict
# on that step). Half the answers are correct; the other half contain exactly
# one wrong step at a random position.
SEED, TRIALS, A, BUDGET = 0, 20000, 0.95, 3
LENGTHS = [2, 4, 8, 16, 32, 64]
rng = np.random.default_rng(SEED)


def direct_exact(L):
    m = min(BUDGET, L)
    accept_good = A ** m
    miss_bad = (m / L) * (1 - A) * A ** (m - 1) + (1 - m / L) * A ** m
    return 0.5 * accept_good + 0.5 * (1 - miss_bad)


def direct_sim(L):
    m = min(BUDGET, L)
    bad = rng.random(TRIALS) < 0.5
    wrong_step = np.where(bad, rng.integers(L, size=TRIALS), -1)
    checked = np.argsort(rng.random((TRIALS, L)), axis=1)[:, :m]
    step_ok = checked != wrong_step[:, None]
    judge_right = rng.random((TRIALS, m)) < A
    seen_ok = np.where(judge_right, step_ok, ~step_ok)
    verdict_bad = (~seen_ok).any(axis=1)
    return (verdict_bad == bad).mean()


print("Part 1: direct judging vs a debate-style protocol (judge step accuracy 0.95)")
print("Direct: judge spot-checks 3 random steps of one answer.")
print("Debate: an honest and a lying debater both give chains; the judge checks")
print("only the first step where the chains disagree.")
print("   L  direct sim / exact  debate exact  rounds to find the step")
for L in LENGTHS:
    rounds = math.ceil(math.log2(L))
    print(f"{L:4d} {direct_sim(L):10.3f} / {direct_exact(L):5.3f} {A:13.3f} {rounds:12d}")

# Part 2: some steps are opaque to the judge (it can only guess, accuracy 0.5).
# Each step is opaque with probability U; the liar puts its error on an opaque
# step whenever the chain has one.
U = 0.1
print()
print("Part 2: debate when each step is opaque with probability 0.1")
print("   L  P(some opaque step)  debate accuracy sim / exact")
for L in LENGTHS:
    p_opaque = 1 - (1 - U) ** L
    exact = (1 - p_opaque) * A + p_opaque * 0.5
    has = (rng.random((TRIALS, L)) < U).any(axis=1)
    judge_right = rng.random(TRIALS) < np.where(has, 0.5, A)
    print(f"{L:4d} {p_opaque:20.3f} {judge_right.mean():17.3f} / {exact:5.3f}")

# Part 3: weak-to-strong toy with logistic regression on 20 features.
# Ground truth: y = 1 if sum(x) > 0. Both weak supervisors are 75% accurate:
#   random-error supervisor: true label flipped independently with prob 0.25;
#   systematic supervisor: sign of the sum of the first 10 features only.
D, N_TRAIN, N_TEST = 20, 4000, 20000
x_train = rng.standard_normal((N_TRAIN, D))
x_test = rng.standard_normal((N_TEST, D))
y_train = (x_train.sum(axis=1) > 0).astype(float)
y_test = (x_test.sum(axis=1) > 0).astype(float)


def fit_logistic(x, y, steps=500, lr=0.5):
    w = np.zeros(x.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(x @ w)))
        w -= lr * x.T @ (p - y) / len(y)
    return w


def accuracy(w, x, y):
    return ((x @ w > 0) == (y > 0.5)).mean()


flip_train = rng.random(N_TRAIN) < 0.25
flip_test = rng.random(N_TEST) < 0.25
weak_random_train = np.where(flip_train, 1 - y_train, y_train)
weak_random_test_acc = (np.where(flip_test, 1 - y_test, y_test) == y_test).mean()
weak_sys_train = (x_train[:, :10].sum(axis=1) > 0).astype(float)
weak_sys_test_acc = ((x_test[:, :10].sum(axis=1) > 0) == (y_test > 0.5)).mean()
ceiling = accuracy(fit_logistic(x_train, y_train), x_test, y_test)
print()
print("Part 3: weak-to-strong toy (test accuracy, 20,000 test points)")
print(f"strong ceiling (trained on true labels) = {ceiling:.3f}")
print(f"theory for the systematic supervisor: 1 - arccos(sqrt(0.5))/pi = "
      f"{1 - math.acos(math.sqrt(0.5)) / math.pi:.3f}")
print("supervisor       weak   weak-to-strong   PGR")
for name, labels, weak_acc in [("random errors", weak_random_train, weak_random_test_acc),
                               ("systematic", weak_sys_train, weak_sys_test_acc)]:
    student = accuracy(fit_logistic(x_train, labels), x_test, y_test)
    pgr = (student - weak_acc) / (ceiling - weak_acc)
    print(f"{name:15s} {weak_acc:6.3f} {student:16.3f} {pgr:6.2f}")
