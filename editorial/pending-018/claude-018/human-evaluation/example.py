# Designing a human evaluation: win-rate intervals, Likert versus pairwise
# judgments, and Bradley-Terry versus Elo on the same votes. All raters,
# systems and votes are simulated; no real people or models are involved.
import numpy as np

rng = np.random.default_rng(2018)
Z = 1.96  # two-sided 95% normal quantile

# 1. How many comparisons does a win rate need?
P_A, P_TIE = 0.44, 0.20  # A wins 44%, tie 20%, B wins 36%
print("1. win rate of A over B (true: 0.540 with ties as half, 0.550 with ties dropped)")
print("   n     95% half-width        studies whose interval excludes 0.5")
print("         ties half  dropped    ties half  dropped")
sd_half = np.sqrt(P_A + P_TIE / 4 - (P_A + P_TIE / 2) ** 2)
for n in (50, 100, 200, 400, 800, 1600):
    w_half = Z * sd_half / np.sqrt(n)
    w_drop = Z * np.sqrt(0.55 * 0.45 / ((1 - P_TIE) * n))
    hits = np.zeros(2)
    for _ in range(1000):
        v = rng.choice([1.0, 0.5, 0.0], size=n, p=[P_A, P_TIE, 1 - P_A - P_TIE])
        d = v[v != 0.5]
        hits += [v.mean() - Z * v.std(ddof=1) / np.sqrt(n) > 0.5,
                 d.mean() - Z * np.sqrt(d.mean() * (1 - d.mean()) / len(d)) > 0.5]
    print("  %5d    %.3f     %.3f        %.3f     %.3f" % (n, w_half, w_drop, hits[0] / 1000, hits[1] / 1000))
print("   decided votes needed for +/-0.03 at a 50%% win rate: %d" % int(np.ceil((Z / 0.03) ** 2 * 0.25)))
covered = 0
for _ in range(2000):
    v = rng.choice([1.0, 0.5, 0.0], size=100, p=[P_A, P_TIE, 1 - P_A - P_TIE])
    covered += abs(v.mean() - 0.54) <= Z * v.std(ddof=1) / 10
print("   n=100 intervals (ties as half) that cover 0.540 in 2000 repeated studies: %.3f" % (covered / 2000))

# 2. Likert ratings versus pairwise preferences for a small quality gap.
def study(n_prompts, gap, lenience_sd, same_rater):
    prompt = rng.normal(0, 0.5, n_prompts)  # some prompts are easier for both systems
    qa = prompt + gap + rng.normal(0, 0.3, n_prompts)
    qb = prompt + rng.normal(0, 0.3, n_prompts)
    lenience = rng.normal(0, lenience_sd, (2, n_prompts))  # each rater's private scale
    if same_rater:
        lenience[1] = lenience[0]
    seen = lambda q, c: q + c + rng.normal(0, 0.4, n_prompts)
    la = np.clip(np.rint(3 + seen(qa, lenience[0])), 1, 5)
    lb = np.clip(np.rint(3 + seen(qb, lenience[1])), 1, 5)
    diff = la - lb
    z_likert = diff.mean() / (diff.std(ddof=1) / np.sqrt(n_prompts))
    wins = (seen(qa, 0) > seen(qb, 0)).mean()  # one rater sees both side by side
    z_pair = (wins - 0.5) / np.sqrt(0.25 / n_prompts)
    return z_likert > Z, z_pair > Z, (diff == 0).mean()


print()
print("2. share of 2000 studies (100 prompts, true gap 0.15) that detect the better system")
for label, sd, same in [("raters share one scale", 0.0, False),
                        ("lenient and strict raters, different rater per output", 0.8, False),
                        ("lenient and strict raters, same rater for both outputs", 0.8, True)]:
    res = np.array([study(100, 0.15, sd, same) for _ in range(2000)])
    print("   %-55s Likert %.3f (tied ratings %.2f)  pairwise %.3f"
          % (label, res[:, 0].mean(), res[:, 2].mean(), res[:, 1].mean()))

# 3. From pairwise votes to a ranking: Bradley-Terry versus Elo.
names = ["A", "B", "C", "D", "E"]
true = np.array([1000.0, 1030.0, 1060.0, 1160.0, 1240.0])  # Elo-scale strengths
M, T = len(names), 2000
pairs = np.array([rng.choice(M, 2, replace=False) for _ in range(T)])
gap = true[pairs[:, 0]] - true[pairs[:, 1]]
first_wins = rng.uniform(0, 1, T) < 1 / (1 + 10 ** (-gap / 400))
winner = np.where(first_wins, pairs[:, 0], pairs[:, 1])
loser = np.where(first_wins, pairs[:, 1], pairs[:, 0])


def bradley_terry(winner, loser, iters=500):
    wins = np.bincount(winner, minlength=M).astype(float)
    games = np.zeros((M, M))
    np.add.at(games, (winner, loser), 1)
    games += games.T
    p = np.ones(M)
    for it in range(iters):
        new = wins / (games / (p[:, None] + p[None, :])).sum(axis=1)
        new /= np.exp(np.log(new).mean())
        if np.max(np.abs(new - p)) < 1e-10:
            break
        p = new
    return 1000 + 400 * np.log10(new), it + 1


def elo(winner, loser, k):
    r = np.full(M, 1000.0)
    for w, l in zip(winner, loser):
        e = 1 / (1 + 10 ** ((r[l] - r[w]) / 400))
        r[w] += k * (1 - e)
        r[l] -= k * (1 - e)
    return r


bt, n_iter = bradley_terry(winner, loser)
print()
print("3. %d simulated votes among 5 systems (true gaps A-B and B-C: 30 Elo points)" % T)
print("   true strength (centred): " + "  ".join("%s %.0f" % (s, x) for s, x in zip(names, true - true.mean() + 1000)))
print("   Bradley-Terry fit:       " + "  ".join("%s %.0f" % (s, x) for s, x in zip(names, bt)) + "  (%d iterations)" % n_iter)
order = rng.permutation(T)
bt2, _ = bradley_terry(winner[order], loser[order])
print("   Bradley-Terry after shuffling the vote order: largest change %.6f" % np.max(np.abs(bt2 - bt)))
for k in (4, 32):
    finals = []
    for _ in range(200):
        o = rng.permutation(T)
        finals.append(elo(winner[o], loser[o], k))
    finals = np.array(finals)
    wrong = np.mean([list(np.argsort(f)) != list(np.argsort(bt)) for f in finals])
    print("   Elo K=%-2d over 200 vote orders: mean " % k
          + "  ".join("%s %.0f" % (s, x) for s, x in zip(names, finals.mean(0)))
          + "; sd %.0f-%.0f; ranking differs from Bradley-Terry in %.2f of orders"
          % (finals.std(0).min(), finals.std(0).max(), wrong))
boot = []
for _ in range(200):
    idx = rng.integers(0, T, T)
    b, _ = bradley_terry(winner[idx], loser[idx])
    boot.append(b)
boot = np.array(boot)
for i, j in [(1, 0), (2, 1), (4, 3)]:
    lo, hi = np.percentile(boot[:, i] - boot[:, j], [2.5, 97.5])
    print("   bootstrap 95%% interval for %s minus %s: %.0f to %.0f" % (names[i], names[j], lo, hi))
