# AI and work: task-based exposure versus employment change.
# Everything here is synthetic and illustrative: invented occupations, tasks,
# labels, costs and demand elasticities. No real data, no forecast.
import numpy as np

# Part 1. Occupation exposure depends on how tasks are weighted.
# Labels follow the idea of a three-level rubric: E0 = no exposure,
# E1 = a language model alone could halve task time, E2 = only with extra tools.
# Each task: (core task?, share of working time, label)
OCCUPATIONS = {
    "claims clerk": [(True, 0.35, "E1"), (True, 0.20, "E0"), (True, 0.20, "E0"),
                     (False, 0.15, "E1"), (False, 0.10, "E2")],
    "electrician": [(True, 0.45, "E0"), (True, 0.25, "E0"), (True, 0.15, "E2"),
                    (False, 0.10, "E1"), (False, 0.05, "E0")],
    "translator": [(True, 0.60, "E1"), (True, 0.15, "E2"), (False, 0.15, "E0"),
                   (False, 0.10, "E1")],
}
EMPLOYMENT = {"claims clerk": 300, "electrician": 500, "translator": 200}
SCORE = {"alpha": {"E0": 0, "E1": 1, "E2": 0},
         "beta": {"E0": 0, "E1": 1, "E2": 0.5},
         "zeta": {"E0": 0, "E1": 1, "E2": 1}}


def weights(tasks, scheme):
    if scheme == "equal":
        w = np.ones(len(tasks))
    elif scheme == "core x2":
        w = np.array([2.0 if core else 1.0 for core, _, _ in tasks])
    else:
        w = np.array([share for _, share, _ in tasks])
    return w / w.sum()


def exposure(tasks, measure, scheme):
    s = np.array([SCORE[measure][label] for _, _, label in tasks])
    return float(weights(tasks, scheme) @ s)


print("Part 1: occupation exposure (share of tasks exposed)")
print("  %-13s %-9s %6s %6s %6s" % ("occupation", "weights", "alpha", "beta", "zeta"))
for name, tasks in OCCUPATIONS.items():
    for scheme in ["equal", "core x2", "time"]:
        print("  %-13s %-9s %6.3f %6.3f %6.3f" % (name, scheme, exposure(tasks, "alpha", scheme),
              exposure(tasks, "beta", scheme), exposure(tasks, "zeta", scheme)))
total = sum(EMPLOYMENT.values())
for scheme in ["equal", "core x2", "time"]:
    high = sum(EMPLOYMENT[n] for n, t in OCCUPATIONS.items() if exposure(t, "beta", scheme) >= 0.5)
    print("  workers in occupations with beta >= 0.5 (%s weights): %d of %d = %.0f%%"
          % (scheme, high, total, 100 * high / total))

# Part 2. The same exposure can raise or lower labour demand.
# A toy occupation: share x of its labour time is exposed.
# Augmentation: exposed tasks take half the time; the worker still does them.
# Automation: exposed tasks move to a machine costing c per unit of replaced labour cost.
# Price follows unit cost; demand for the output has elasticity eps.
def labour_change(x, mode, eps, c=0.3):
    if mode == "augment":
        hours = 1 - 0.5 * x
        cost = hours
    else:
        hours = 1 - x
        cost = hours + c * x
    return hours * cost ** (-eps) - 1


print()
print("Part 2: change in labour demand when 40% of working time is exposed")
for mode, c in [("augment", None), ("automate", 0.3), ("automate", 0.9)]:
    label = mode if c is None else "%s, machine cost %.1f" % (mode, c)
    row = []
    for eps in [0.5, 1.0, 1.5, 3.0]:
        row.append("%+6.1f%%" % (100 * labour_change(0.4, mode, eps, c if c is not None else 0.3)))
    print("  %-29s eps 0.5: %s  1.0: %s  1.5: %s  3.0: %s" % (label, *row))

# Part 3. A synthetic economy: exposure is a weak guide to who loses work.
rng = np.random.default_rng(2023)
n_occ, n_tasks = 400, 12
propensity = rng.beta(2, 3, size=n_occ)
labels = np.where(rng.random((n_occ, n_tasks)) < propensity[:, None],
                  np.where(rng.random((n_occ, n_tasks)) < 0.5, 1.0, 0.5), 0.0)
beta = labels.mean(axis=1)
eps = rng.uniform(0.2, 2.5, size=n_occ)
automates = rng.random(n_occ) < 0.5
machine_cost = rng.uniform(0.1, 0.9, size=n_occ)
change = np.array([labour_change(beta[i], "automate" if automates[i] else "augment",
                                 eps[i], machine_cost[i]) for i in range(n_occ)])
top = beta >= np.quantile(beta, 0.8)
print()
print("Part 3: 400 synthetic occupations, seed 2023 (not tuned)")
print("  mean beta exposure: %.3f; occupations with beta >= 0.5: %d" % (beta.mean(), int((beta >= 0.5).sum())))
print("  correlation(beta, labour change): %.3f" % np.corrcoef(beta, change)[0, 1])
print("  top exposure quintile: %d occupations, %d gain labour, %d lose labour"
      % (top.sum(), int((change[top] > 0).sum()), int((change[top] < 0).sum())))
print("  among them, automation cases that lose: %d of %d; augmentation cases that lose: %d of %d"
      % (int((change[top & automates] < 0).sum()), int((top & automates).sum()),
         int((change[top & ~automates] < 0).sum()), int((top & ~automates).sum())))
print("  correlation(beta, change) within automation: %.3f; within augmentation: %.3f"
      % (np.corrcoef(beta[automates], change[automates])[0, 1],
         np.corrcoef(beta[~automates], change[~automates])[0, 1]))
