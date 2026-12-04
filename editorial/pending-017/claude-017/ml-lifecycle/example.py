# A toy deployed classifier under drift: monitoring, retraining and their costs.
# Everything is synthetic; the numbers illustrate trade-offs, not any real system.
import numpy as np

WEEKS, N = 52, 1000  # 52 weeks of traffic, 1000 labelled predictions per week


def world(week, n, rng):
    # covariate drift (the input mean moves) plus concept drift (the boundary rotates)
    angle = 0.02 * week
    x = rng.normal(0, 1, (n, 2)) + np.array([0.03 * week, 0.0])
    score = 3 * (np.cos(angle) * x[:, 0] + np.sin(angle) * x[:, 1] - 0.5)
    y = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-score))).astype(float)
    return x, y


def fit(x, y, steps=25, lam=1e-3):
    X = np.c_[np.ones(len(x)), x]
    w = np.zeros(3)
    for _ in range(steps):  # Newton steps for logistic regression
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) / len(y) + lam * w
        H = X.T @ ((p * (1 - p))[:, None] * X) / len(y) + lam * np.eye(3)
        w -= np.linalg.solve(H, g)
    return w


def accuracy(w, x, y):
    return np.mean(((np.c_[np.ones(len(x)), x] @ w) > 0) == (y == 1))


def run(policy, every=0, drop=0.03):
    rng = np.random.default_rng(1503)  # same weekly traffic for every policy
    check = np.random.default_rng(7)  # separate stream for held-out checks
    x0, y0 = world(-1, 2 * N, rng)
    w = fit(x0, y0)
    ref_mean, ref_sd = x0[:, 0].mean(), x0[:, 0].std()
    baseline = accuracy(w, *world(-1, N, check))  # held-out accuracy at launch
    hist, accs, retrains, alarms = [(x0[N:], y0[N:])], [], 0, []
    for week in range(WEEKS):
        x, y = world(week, N, rng)
        acc = accuracy(w, x, y)  # labels arrive at the end of the week
        accs.append(acc)
        hist.append((x, y))
        shift = abs(x[:, 0].mean() - ref_mean) / ref_sd  # input-drift statistic
        due = (policy == "schedule" and (week + 1) % every == 0) or \
              (policy == "trigger" and acc < baseline - drop)
        due = due and week < WEEKS - 1  # a retrain after the last week would never serve
        if due:
            xr = np.vstack([h[0] for h in hist[-2:]])  # retrain on the last two weeks
            yr = np.concatenate([h[1] for h in hist[-2:]])
            w = fit(xr, yr)
            ref_mean, ref_sd = xr[:, 0].mean(), xr[:, 0].std()
            baseline = accuracy(w, *world(week, N, check))
            retrains += 1
            alarms.append(week)
        if policy == "never" and week in (0, 12, 25, 38, 51):
            print("  never retrained, week %2d: accuracy %.3f, input shift %.2f sd" % (week, acc, shift))
    errors = int(round(sum((1 - a) * N for a in accs)))
    return np.array(accs), retrains, errors, alarms


print("Launch: model trained on 2000 labelled examples from week -1")
results = {}
for name, policy, every, drop in [("never", "never", 0, 0), ("every 13 weeks", "schedule", 13, 0),
                                  ("every 4 weeks", "schedule", 4, 0), ("every week", "schedule", 1, 0),
                                  ("alarm at -1pt", "trigger", 0, 0.01), ("alarm at -3pt", "trigger", 0, 0.03),
                                  ("alarm at -5pt", "trigger", 0, 0.05)]:
    accs, retrains, errors, alarms = run(policy, every, drop)
    results[name] = (retrains, errors)
    print("%-14s retrains %2d  mean accuracy %.3f  worst week %.3f  errors %5d"
          % (name, retrains, accs.mean(), accs.min(), errors))
    if policy == "trigger":
        print("  alarm weeks:", alarms)

print()
print("Total cost = errors + C x retrains (C = cost of one retrain, in error units)")
for C in [50, 300, 1500]:
    costs = {k: e + C * r for k, (r, e) in results.items()}
    best = min(costs, key=costs.get)
    print("C = %4d: " % C + ", ".join("%s %d" % (k, v) for k, v in costs.items()))
    print("          cheapest: %s" % best)
