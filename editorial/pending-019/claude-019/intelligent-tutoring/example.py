# Bayesian knowledge tracing (BKT) and a mastery-learning stopping rule.
# Everything here is synthetic: invented parameters and simulated students.
import numpy as np

L0, T, G, S = 0.20, 0.15, 0.20, 0.10   # prior, learn, guess, slip
MASTERY = 0.95


def p_correct(p_known):
    return p_known * (1 - S) + (1 - p_known) * G


def bkt_update(p_known, correct, learn=T):
    if correct:
        post = p_known * (1 - S) / (p_known * (1 - S) + (1 - p_known) * G)
    else:
        post = p_known * S / (p_known * S + (1 - p_known) * (1 - G))
    return post + (1 - post) * learn


# Part 1: trace one student's answers (1 = correct, 0 = wrong).
answers = [0, 1, 0, 1, 1, 1, 1]
p = L0
print("step answer P(correct) P(known) after")
for i, a in enumerate(answers, 1):
    pc = p_correct(p)
    p = bkt_update(p, a)
    flag = "  <- mastery" if p >= MASTERY else ""
    print(f"{i:4d} {a:6d} {pc:11.3f} {p:15.3f}{flag}")


# Part 2: simulated students, fixed practice vs a mastery rule.
def simulate(policy, learn_true, rng, learn_model=None, cap=40):
    n = len(learn_true)
    if learn_model is None:
        learn_model = np.full(n, T)
    known = rng.random(n) < L0
    p_est = np.full(n, L0)
    used = np.zeros(n, dtype=int)
    active = np.ones(n, dtype=bool)
    for step in range(cap):
        if policy == "mastery":
            active &= p_est < MASTERY
        else:
            active &= step < policy
        if not active.any():
            break
        prob = np.where(known, 1 - S, G)
        correct = rng.random(n) < prob
        for j in np.flatnonzero(active):
            p_est[j] = bkt_update(p_est[j], correct[j], learn_model[j])
        learns = (~known) & (rng.random(n) < learn_true) & active
        known = known | learns
        used += active
    post_test = np.where(known, 1 - S, G)
    return used, known, post_test, p_est


n = 4000
learn_true = np.where(np.arange(n) % 2 == 0, 0.30, 0.05)  # fast, slow
fast = learn_true == 0.30
print()
print("policy      items  mastered  post-test  | slow: items mastered")
for policy in [5, 10, "mastery"]:
    rng = np.random.default_rng(7)
    used, known, post, _ = simulate(policy, learn_true, rng)
    name = f"fixed {policy}" if policy != "mastery" else "P>=0.95"
    print(f"{name:10s} {used.mean():6.2f} {known.mean():9.3f} {post.mean():10.3f}"
          f"  | {used[~fast].mean():11.2f} {known[~fast].mean():8.3f}")

rng = np.random.default_rng(7)
used, known, post, p_est = simulate("mastery", learn_true, rng)
print()
print(f"mastery rule, fast learners: items {used[fast].mean():.2f}, "
      f"truly mastered {known[fast].mean():.3f}")
print(f"mastery rule, slow learners: items {used[~fast].mean():.2f}, "
      f"truly mastered {known[~fast].mean():.3f}")
declared = p_est >= MASTERY
for label, grp in [("fast", fast), ("slow", ~fast)]:
    st = declared & grp
    print(f"{label}: declared mastered {st.sum()}, of whom not known "
          f"{(st & ~known).sum()} ({(st & ~known).sum() / st.sum():.3f}); "
          f"not mastered by the 40-item cap {(grp & ~declared).sum()}")

rng = np.random.default_rng(7)
used, known, post, _ = simulate("mastery", learn_true, rng, learn_model=learn_true)
print()
print(f"mastery rule with each student's true learn rate: items "
      f"{used.mean():.2f}, mastered {known.mean():.3f}, "
      f"slow items {used[~fast].mean():.2f}, slow mastered {known[~fast].mean():.3f}")
