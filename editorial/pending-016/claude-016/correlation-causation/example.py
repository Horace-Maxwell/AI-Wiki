# Original synthetic models: association versus causation (no real data).
import numpy as np

rng = np.random.default_rng(2026)
N = 400_000

print("Part A. Three mechanisms, one correlation")


def simulate(kind, do_x=None):
    e1, e2, e3 = rng.standard_normal((3, N))
    if kind == "X->Y":
        x = e1 if do_x is None else np.full(N, do_x)
        y = 0.6 * x + 0.8 * e2
    elif kind == "Y->X":
        y = e2
        x = 0.6 * y + 0.8 * e1 if do_x is None else np.full(N, do_x)
    else:  # X <- Z -> Y, no arrow between X and Y
        z = e3
        x = np.sqrt(0.6) * z + np.sqrt(0.4) * e1 if do_x is None else np.full(N, do_x)
        y = np.sqrt(0.6) * z + np.sqrt(0.4) * e2
    return x, y


for kind in ("X->Y", "Y->X", "X<-Z->Y"):
    x, y = simulate(kind)
    r = np.corrcoef(x, y)[0, 1]
    slope = np.cov(x, y)[0, 1] / np.var(x, ddof=1)
    _, y1 = simulate(kind, do_x=1.0)
    _, y0 = simulate(kind, do_x=0.0)
    print(f"  {kind:8s} corr = {r:.3f}  slope of Y on X = {slope:.3f}  "
          f"E[Y|do(X=1)] - E[Y|do(X=0)] = {y1.mean() - y0.mean():+.3f}")

print("\nPart B. A Simpson reversal generated from a known model")
# Z = severe case, X = treated, Y = recovered. Expected counts for 2000 patients.
n_z = {1: 1000, 0: 1000}
p_x_given_z = {1: 0.8, 0: 0.2}


def p_y(x, z):
    return 0.7 + 0.1 * x - 0.5 * z


table = {}
for z in (1, 0):
    for x in (1, 0):
        n = round(n_z[z] * (p_x_given_z[z] if x else 1 - p_x_given_z[z]))
        table[(z, x)] = (n, round(n * p_y(x, z)))
for z, name in ((1, "severe"), (0, "mild  ")):
    (n1, r1), (n0, r0) = table[(z, 1)], table[(z, 0)]
    print(f"  {name}: treated {r1}/{n1} = {r1 / n1:.2f}   untreated {r0}/{n0} = {r0 / n0:.2f}"
          f"   difference {r1 / n1 - r0 / n0:+.2f}")
N1 = sum(table[(z, 1)][0] for z in (0, 1)); R1 = sum(table[(z, 1)][1] for z in (0, 1))
N0 = sum(table[(z, 0)][0] for z in (0, 1)); R0 = sum(table[(z, 0)][1] for z in (0, 1))
print(f"  all   : treated {R1}/{N1} = {R1 / N1:.2f}   untreated {R0}/{N0} = {R0 / N0:.2f}"
      f"   difference {R1 / N1 - R0 / N0:+.2f}")

# Story 1: severity Z causes both treatment and recovery (Z -> X, Z -> Y, X -> Y).
# Story 2: treatment X changes Z (X -> Z -> Y, X -> Y); same joint table.
def trial(story, x_set):
    x = np.full(N, x_set)
    if story == 1:
        z = (rng.random(N) < 0.5).astype(int)
    else:
        z = (rng.random(N) < np.where(x == 1, 0.8, 0.2)).astype(int)
    return (rng.random(N) < p_y(x, z)).mean()


def story2_joint():
    p = {}
    for x in (1, 0):
        for z in (1, 0):
            pz = 0.8 if x else 0.2
            p[(z, x)] = 0.5 * (pz if z else 1 - pz)
    return p


j2 = story2_joint()
same = all(abs(j2[k] - table[k][0] / 2000) < 1e-12 for k in table)
print(f"  story 2 gives the same P(Z, X) cells as the table: {same} (P(Y|X,Z) is shared)")
for story in (1, 2):
    eff = trial(story, 1) - trial(story, 0)
    print(f"  story {story}: simulated randomized trial, effect of treatment = {eff:+.3f}")
print("  exact: story 1 = +0.10 (trust the per-group rows); story 2 = -0.20 (trust the 'all' row)")
