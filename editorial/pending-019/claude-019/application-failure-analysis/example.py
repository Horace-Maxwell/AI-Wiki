# Why deployed AI applications fail: a feedback loop and a fault-attribution
# exercise. Everything here is synthetic and invented for illustration.
import numpy as np

# ---------- Part 1: a recommender whose decisions shape its own labels ----------
N_ITEMS, K_SHOWN, SESSIONS, ROUNDS, RUNS = 40, 8, 5000, 20, 20
EPSILON = 0.10   # share of sessions that see a random set (exploration)
DRIFT = 0.15     # per-round random walk of true click rates (logit scale)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def top_k(scores):
    return np.argsort(-scores, kind="stable")[:K_SHOWN]


def simulate(policy, rng):
    logit = rng.normal(-2.5, 0.6, N_ITEMS)
    p = sigmoid(logit)
    pilot = rng.binomial(200, p) / 200.0          # fair pilot: 200 views per item
    est = pilot.copy()
    share, ever_shown = [], set()
    for _ in range(ROUNDS + 1):
        shown = top_k(est)
        ever_shown.update(shown.tolist())
        best = np.sort(p)[-K_SHOWN:].sum()
        main = p[shown].sum() / best
        rand = p.mean() * K_SHOWN / best
        eps = EPSILON if policy == "explore" else 0.0
        share.append((1 - eps) * main + eps * rand)
        n_main = int(SESSIONS * (1 - eps))
        views = np.zeros(N_ITEMS)
        views[shown] += n_main
        n_rand = SESSIONS - n_main
        if n_rand:
            views += rng.binomial(n_rand, K_SHOWN / N_ITEMS, N_ITEMS)
        clicks = rng.binomial(views.astype(int), p)
        if policy == "naive":
            est = clicks / SESSIONS                   # unshown items get label 0
        else:
            seen = views > 0
            est = np.where(seen, (clicks + 50 * est) / (views + 50), est)
        logit = logit + rng.normal(0, DRIFT, N_ITEMS)  # the world keeps moving
        p = sigmoid(logit)
    return np.array(share), len(ever_shown)


rng = np.random.default_rng(2019)
print("Part 1: share of achievable clicks (mean of %d runs)" % RUNS)
results = {}
for policy in ["naive", "corrected", "explore"]:
    runs = [simulate(policy, rng) for _ in range(RUNS)]
    results[policy] = (np.mean([r[0] for r in runs], axis=0),
                       np.mean([r[1] for r in runs]))
print("round      " + "".join("%8d" % r for r in [0, 1, 2, 5, 10, 20]))
for policy, (share, n_seen) in results.items():
    cells = "".join("%8.3f" % share[r] for r in [0, 1, 2, 5, 10, 20])
    print("%-10s %s   items ever in top %d: %4.1f of %d" % (policy, cells, K_SHOWN, n_seen, N_ITEMS))

# expected value of the naive label: exposure times true quality
p_i, m_i = 0.10, 1000
print("naive label for an item with p=%.2f shown in %d of %d sessions: %.3f"
      % (p_i, m_i, SESSIONS, m_i / SESSIONS * p_i))
print("same item never shown: %.3f" % 0.0)

# ---------- Part 2: attributing logged failures to candidate causes ----------
causes = ["label/spec", "shift", "feedback", "integration", "interface", "organisation"]
symptoms = ["metric dropped", "sudden drop", "upstream change", "good metric, bad outcome",
            "one slice", "own outputs in training", "users override", "found late"]
# P(symptom present | cause), written down by the analyst (invented numbers)
P = np.array([
    [0.6, 0.1, 0.1, 0.8, 0.5, 0.1, 0.2, 0.5],   # label/spec
    [0.9, 0.2, 0.3, 0.2, 0.7, 0.1, 0.1, 0.4],   # shift
    [0.6, 0.1, 0.1, 0.5, 0.4, 0.9, 0.1, 0.6],   # feedback
    [0.9, 0.9, 0.8, 0.1, 0.3, 0.1, 0.1, 0.3],   # integration
    [0.3, 0.2, 0.1, 0.6, 0.3, 0.1, 0.8, 0.5],   # interface
    [0.5, 0.2, 0.2, 0.3, 0.2, 0.2, 0.2, 0.9],   # organisation
])
prior = np.array([0.20, 0.25, 0.10, 0.20, 0.10, 0.15])
severity_mean = np.array([2.2, 1.8, 2.4, 1.6, 2.0, 2.0])   # on a 1-3 scale

n_inc = 400
true_c = rng.choice(len(causes), size=n_inc, p=prior)
S = rng.random((n_inc, len(symptoms))) < P[true_c]
sev = np.clip(np.rint(rng.normal(severity_mean[true_c], 0.6)), 1, 3)


def attribute(S, cols):
    logpost = np.log(prior) + (S[:, cols, None] * np.log(P.T[cols]) +
                               (~S[:, cols, None]) * np.log(1 - P.T[cols])).sum(axis=1)
    return np.argmax(logpost, axis=1)


print("\nPart 2: %d logged failures, attribution accuracy by symptoms recorded" % n_inc)
for label, cols in [("1 symptom (metric dropped)", [0]),
                    ("3 symptoms (+sudden, +upstream)", [0, 1, 2]),
                    ("all 8 symptoms", list(range(8)))]:
    guess = attribute(S, cols)
    print("  %-34s %.3f" % (label, np.mean(guess == true_c)))

guess = attribute(S, list(range(8)))
conf = np.zeros((6, 6), int)
for t, g in zip(true_c, guess):
    conf[t, g] += 1
off = conf - np.diag(np.diag(conf))
t, g = np.unravel_index(np.argmax(off), off.shape)
print("  most common confusion: %s logged as %s (%d cases)" % (causes[t], causes[g], off[t, g]))

print("\nFMEA-style priority from attributed causes (likelihood x mean severity)")
print("  %-13s %6s %6s %9s %9s" % ("cause", "true", "found", "severity", "priority"))
rows = []
for c in range(6):
    mask = guess == c
    lik = mask.mean()
    s = sev[mask].mean() if mask.any() else 0.0
    rows.append((lik * s, c, (true_c == c).sum(), mask.sum(), s))
for pr, c, nt, nf, s in sorted(rows, reverse=True):
    print("  %-13s %6d %6d %9.2f %9.3f" % (causes[c], nt, nf, s, pr))
