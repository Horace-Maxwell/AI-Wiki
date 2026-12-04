# TCAV on a tiny hand-built network with a planted concept (synthetic data only).
import math
import numpy as np

rng = np.random.default_rng(1711)
D = 12  # inputs: 0-2 "striped" features, 3-5 "dotted" features, 6-11 other

# layer l: a = relu(W1 x), 8 hidden units
W1 = np.zeros((8, D))
W1[0, 0:3] = [1.0, 0.8, 0.6]     # units 0-1 respond to stripes
W1[1, 0:3] = [0.5, 0.9, 0.7]
W1[2, 3:6] = [1.0, 0.7, 0.9]     # units 2-3 respond to dots
W1[3, 3:6] = [0.8, 1.0, 0.6]
W1[4:, 6:] = rng.normal(0, 0.6, (4, 6))  # units 4-7 mix the other features

# head: logit h(a) = u . tanh(V a + c); the class reads stripes, dots cancel out
V = np.array([[0.3, 0.25, 0.0, 0.0, 0.2, 0.0, 0.0, 0.0],
              [0.0, 0.0, 0.0, 0.0, 0.5, -0.4, 0.6, 0.2],
              [0.0, 0.0, 0.7, -0.7, 0.0, 0.0, 0.0, 0.4]])
c = np.array([-0.8, 0.0, 0.0])
u = np.array([3.0, 1.0, 1.0])


def layer(x):
    return np.maximum(W1 @ x, 0.0)


def head(a):
    return u @ np.tanh(V @ a + c)


def head_grad(a):
    t = np.tanh(V @ a + c)
    return V.T @ (u * (1.0 - t ** 2))


def sample(n, stripes=0.0, dots=0.0):
    X = rng.normal(0, 1, (n, D))
    X[:, 0:3] += stripes
    X[:, 3:6] += dots
    return X


def acts(X):
    return np.array([layer(x) for x in X])


def fit_cav(A_pos, A_neg, lam=0.05, steps=1500, lr=0.2):
    # logistic regression, concept = 1, other = 0; the CAV is the unit weight vector
    A = np.vstack([A_pos, A_neg])
    y = np.r_[np.ones(len(A_pos)), np.zeros(len(A_neg))]
    mu = A.mean(0)
    Z = A - mu
    w, b = np.zeros(A.shape[1]), 0.0
    for _ in range(steps):
        p = 1.0 / (1.0 + np.exp(-(Z @ w + b)))
        w -= lr * (Z.T @ (p - y) / len(y) + lam * w)
        b -= lr * np.mean(p - y)
    return w / np.linalg.norm(w), (w, b, mu)


def cav_accuracy(model, A_pos, A_neg):
    w, b, mu = model
    s_pos = (A_pos - mu) @ w + b
    s_neg = (A_neg - mu) @ w + b
    return (np.sum(s_pos > 0) + np.sum(s_neg <= 0)) / (len(s_pos) + len(s_neg))


def tcav(v, A_class):
    S = np.array([head_grad(a) @ v for a in A_class])
    return np.mean(S > 0), S


def t_sf(t, df):
    # survival function of Student's t via the regularized incomplete beta function
    x = df / (df + t * t)
    a, b = df / 2.0, 0.5
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1 - x)) / a
    f, C, Dd = 1.0, 1.0, 0.0
    for i in range(400):
        m = i // 2
        if i == 0:
            num = 1.0
        elif i % 2 == 0:
            num = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        else:
            num = -((a + m) * (a + b + m) * x) / ((a + 2 * m) * (a + 2 * m + 1))
        Dd = 1.0 + num * Dd
        Dd = 1.0 / (Dd if abs(Dd) > 1e-30 else 1e-30)
        C = 1.0 + num / (C if abs(C) > 1e-30 else 1e-30)
        f *= C * Dd
        if abs(1.0 - C * Dd) < 1e-12:
            break
    half = 0.5 * front * (f - 1.0)
    return half if t > 0 else 1.0 - half


def ttest_ind(s1, s2):
    n1, n2 = len(s1), len(s2)
    sp = ((n1 - 1) * np.var(s1, ddof=1) + (n2 - 1) * np.var(s2, ddof=1)) / (n1 + n2 - 2)
    t = (np.mean(s1) - np.mean(s2)) / math.sqrt(sp * (1 / n1 + 1 / n2))
    return t, 2 * t_sf(abs(t), n1 + n2 - 2)


X_class = sample(200, stripes=1.0)  # inputs of the class being explained
A_class = acts(X_class)

print("Part 0: planted ground truth, mean logit change when a concept is added to the input")
for name, cols in [("striped", slice(0, 3)), ("dotted", slice(3, 6))]:
    Xp = X_class.copy()
    Xp[:, cols] += 0.5
    print("%-8s %+.4f" % (name, np.mean([head(layer(xp)) - head(layer(x)) for xp, x in zip(Xp, X_class)])))

print()
print("Part 1: one CAV per concept")
v_str, m_str = fit_cav(acts(sample(30, stripes=2.0)), acts(sample(30)))
v_dot, m_dot = fit_cav(acts(sample(30, dots=2.0)), acts(sample(30)))
v_rnd, m_rnd = fit_cav(acts(sample(30)), acts(sample(30)))
for name, m, kw in [("striped", m_str, dict(stripes=2.0)), ("dotted", m_dot, dict(dots=2.0)),
                    ("random", m_rnd, dict())]:
    acc = cav_accuracy(m, acts(sample(500, **kw)), acts(sample(500)))
    print("%-8s CAV held-out accuracy %.3f" % (name, acc))
print("striped CAV:", " ".join("%+.2f" % z for z in v_str))

a0 = A_class[0]
eps = 1e-5
fd = (head(a0 + eps * v_str) - head(a0)) / eps
print("directional derivative, gradient . v = %.4f, finite difference = %.4f" % (head_grad(a0) @ v_str, fd))

for name, v in [("striped", v_str), ("dotted", v_dot), ("random", v_rnd)]:
    score, S = tcav(v, A_class)
    print("%-8s TCAV score %.3f   mean S %+.4f   mean |S| %.4f" % (name, score, S.mean(), np.abs(S).mean()))

print()
print("Part 2: 40 CAVs per concept, each against a fresh random set")
R = 40
scores = {"striped": [], "dotted": [], "random": []}
for r in range(R):
    neg = acts(sample(30))
    scores["striped"].append(tcav(fit_cav(acts(sample(30, stripes=2.0)), neg)[0], A_class)[0])
    scores["dotted"].append(tcav(fit_cav(acts(sample(30, dots=2.0)), neg)[0], A_class)[0])
    scores["random"].append(tcav(fit_cav(acts(sample(30)), neg)[0], A_class)[0])
for name in scores:
    s = np.array(scores[name])
    print("%-8s mean %.3f  sd %.3f  min %.3f  max %.3f  runs above 0.5: %d of %d"
          % (name, s.mean(), s.std(ddof=1), s.min(), s.max(), np.sum(s > 0.5), R))
alpha = 0.05 / 2  # Bonferroni over the two concepts tested
for name in ["striped", "dotted"]:
    t, p = ttest_ind(scores[name], scores["random"])
    print("%-8s vs random: t = %.2f, p = %.2g, significant at %.3f: %s" % (name, t, p, alpha, p < alpha))
print("t_sf check: P(T > 2.0), df = 10 is %.4f" % t_sf(2.0, 10))
