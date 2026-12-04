# Model inversion on synthetic records: recover a hidden yes/no attribute s
# of a person from a model that used s as an input. All data are synthetic.
import numpy as np

rng = np.random.default_rng(2014)


def people(n, effect):
    s = (rng.uniform(0, 1, n) < 0.3).astype(float)  # sensitive attribute, about 30% have it
    x = rng.normal(0, 1, (n, 3))  # three ordinary features
    x[:, 0] += 0.5 * s  # one of them is mildly linked to s
    logit = -1.0 + effect * s + 0.8 * x[:, 0] - 0.6 * x[:, 1] + 0.5 * x[:, 2]
    y = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-logit))).astype(float)
    return s, x, y


def fit(F, y, steps=30, lam=1e-3):
    F = np.column_stack([np.ones(len(F)), F])
    w = np.zeros(F.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-F @ w))
        H = F.T @ ((p * (1 - p))[:, None] * F) / len(y) + lam * np.eye(len(w))
        w -= np.linalg.solve(H, F.T @ (p - y) / len(y) + lam * w)
    return w


def predict(w, F):
    return 1 / (1 + np.exp(-(w[0] + F @ w[1:])))


def report(name, guess, truth):
    acc = np.mean(guess == truth)
    found = np.mean(guess[truth == 1] == 1)
    print(f"  {name:<36} accuracy {acc:.3f}   share of s=1 found {found:.3f}")


def run(effect):
    s_tr, x_tr, y_tr = people(4000, effect)
    s_te, x_te, y_te = people(4000, effect)  # targets: people who were not in training
    w = fit(np.column_stack([s_tr, x_tr]), y_tr)  # released model: inputs (s, x), output P(y = 1)
    prior = s_tr.mean()  # the attacker knows only how common s is

    def api(v, x, decimals=None):
        p = predict(w, np.column_stack([np.full(len(x), v), x]))
        return p if decimals is None else np.round(p, decimals)

    print(f"Effect of s on the log-odds of y: {effect}")
    print(f"  learned weights: bias {w[0]:.2f}, s {w[1]:.2f}, x {w[2]:.2f} {w[3]:.2f} {w[4]:.2f}")
    print(f"  share of targets with s=1: {s_te.mean():.3f}")
    print("  Attack 1: attacker knows x and the true outcome y")
    report("baseline: always guess s=0", np.zeros(len(s_te)), s_te)
    for decimals, label in [(None, "full confidences"), (1, "confidences to 1 decimal")]:
        score = [np.where(y_te == 1, api(v, x_te, decimals), 1 - api(v, x_te, decimals)) * pv
                 for v, pv in [(0.0, 1 - prior), (1.0, prior)]]
        report("inversion, " + label, (score[1] > score[0]).astype(float), s_te)
    ideal = fit(np.column_stack([x_tr, y_tr]), s_tr)  # a model trained on purpose to predict s
    report("ideal: model trained to predict s",
           (predict(ideal, np.column_stack([x_te, y_te])) > 0.5).astype(float), s_te)
    print("  Attack 2: attacker knows x and sees the score the model gave the target")
    seen = np.where(s_te == 1, api(1.0, x_te), api(0.0, x_te))
    for decimals, label in [(None, "full precision"), (2, "rounded to 2 decimals"), (1, "rounded to 1 decimal")]:
        shown = seen if decimals is None else np.round(seen, decimals)
        m0, m1 = api(0.0, x_te, decimals) == shown, api(1.0, x_te, decimals) == shown
        report("score " + label, np.where(m1 & ~m0, 1.0, 0.0), s_te)  # tie: fall back to s=0
        print(f"  {'':<36} both values of s give this score: {np.mean(m0 & m1):.3f}")
    l0, l1 = (api(0.0, x_te) > 0.5) == (seen > 0.5), (api(1.0, x_te) > 0.5) == (seen > 0.5)
    report("label only (score above 0.5?)", np.where(l1 & ~l0, 1.0, 0.0), s_te)
    print(f"  {'':<36} both values of s give this label: {np.mean(l0 & l1):.3f}")
    print()


run(2.0)  # s matters a lot for the outcome
run(0.3)  # s matters only a little
