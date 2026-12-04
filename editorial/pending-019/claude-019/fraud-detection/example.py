import numpy as np

rng = np.random.default_rng(19)
DAYS, PER_DAY, RATE, K, D = 100, 10000, 0.002, 20, 6
MOVING, STABLE, TURN = 4.0, 1.5, 0.6


def fraud_mean(day):
    angle = TURN * np.pi * day / DAYS
    mu = np.zeros(D)
    mu[0], mu[1], mu[2] = MOVING * np.cos(angle), MOVING * np.sin(angle), STABLE
    return mu


X_days, y_days = [], []
for day in range(DAYS):
    y = rng.random(PER_DAY) < RATE
    x = rng.normal(size=(PER_DAY, D))
    x[:, 3] += 0.5 * np.sin(2 * np.pi * day / 7)
    x[y] += fraud_mean(day)
    X_days.append(x)
    y_days.append(y)


def fit_logistic(X, y, l2=1e-3, steps=12):
    A = np.hstack([np.ones((len(X), 1)), X])
    w = np.zeros(A.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-A @ w))
        grad = A.T @ (p - y) + l2 * w
        H = (A * (p * (1 - p))[:, None]).T @ A + l2 * np.eye(len(w))
        w -= np.linalg.solve(H, grad)
    return w


def score(w, X):
    return w[0] + X @ w[1:]


def train_on_days(days, keep=0.05):
    X = np.vstack([X_days[d] for d in days])
    y = np.concatenate([y_days[d] for d in days])
    sub = y | (rng.random(len(y)) < keep)
    return fit_logistic(X[sub], y[sub].astype(float))


def precision_at_k(w, x, y, k):
    top = np.argsort(-score(w, x))[:k]
    return y[top].mean(), y[top].sum()


frauds = np.array([y.sum() for y in y_days])
print("transactions per day:", PER_DAY, " mean frauds per day: %.1f" % frauds.mean())
print("fraud share: %.4f  accuracy of 'never fraud': %.4f" % (frauds.sum() / (DAYS * PER_DAY), 1 - frauds.sum() / (DAYS * PER_DAY)))
print("daily alert budget k =", K, " random alerts would have precision about %.3f" % RATE)

print("\n1) three ways to estimate performance after training on days 0-69")
pool = range(0, 70)
Xp = np.vstack([X_days[d] for d in pool])
yp = np.concatenate([y_days[d] for d in pool])
dp = np.repeat(np.arange(70), PER_DAY)
test_mask = rng.random(len(yp)) < 0.3
sub = ~test_mask & (yp | (rng.random(len(yp)) < 0.05))
w_rand = fit_logistic(Xp[sub], yp[sub].astype(float))
k_small = int(round(0.3 * K))
prec = [precision_at_k(w_rand, Xp[test_mask & (dp == d)], yp[test_mask & (dp == d)], k_small)[0] for d in pool]
print("random 70/30 split of days 0-69, P@%d on 30%% of each day: %.3f" % (k_small, np.mean(prec)))
w_time = train_on_days(range(0, 49))
prec = [precision_at_k(w_time, X_days[d], y_days[d], K)[0] for d in range(56, 70)]
print("time split: train days 0-48, 7-day gap, validate days 56-69, P@%d: %.3f" % (K, np.mean(prec)))
w_live = train_on_days(range(0, 63))
prec = [precision_at_k(w_live, X_days[d], y_days[d], K)[0] for d in range(70, 100)]
print("what happens: model of days 0-62 used on days 70-99, P@%d: %.3f" % (K, np.mean(prec)))

print("\n2) retraining frequency (labels arrive 7 days late, 28-day window), days 40-99")
DELAY, WINDOW = 7, 28
for every in [None, 30, 7, 1]:
    w, prec, found = None, [], 0
    for day in range(40, 100):
        due = w is None or (every is not None and (day - 40) % every == 0)
        if due:
            last = day - DELAY - 1
            w = train_on_days(range(last - WINDOW + 1, last + 1))
        p, hits = precision_at_k(w, X_days[day], y_days[day], K)
        prec.append(p)
        found += hits
    name = "never" if every is None else "every %d days" % every
    print("retrain %-14s mean P@%d %.3f  frauds caught %d of %d" % (name, K, np.mean(prec), found, frauds[40:].sum()))

print("\n3) label delay with daily retraining, days 40-99")
for delay in [0, 7, 28]:
    prec = []
    for day in range(40, 100):
        last = day - delay - 1
        w = train_on_days(range(last - WINDOW + 1, last + 1))
        prec.append(precision_at_k(w, X_days[day], y_days[day], K)[0])
    print("delay %2d days: mean P@%d %.3f" % (delay, K, np.mean(prec)))
