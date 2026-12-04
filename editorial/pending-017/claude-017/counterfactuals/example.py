# Counterfactuals and probabilities of causation on a synthetic binary model (original toy model, not real data).
import numpy as np

# A hidden risk factor U (P(U=1) = 0.4) affects exposure X and outcome Y.
# Each unit has a response type fixing both potential outcomes (Y0, Y1):
#   doomed (1, 1), causal (0, 1), preventive (1, 0), immune (0, 0).
TYPES = {"doomed": (1, 1), "causal": (0, 1), "preventive": (1, 0), "immune": (0, 0)}
P_U1 = 0.4
P_X1 = {0: 0.2, 1: 0.8}  # P(X=1 | U=u)
WORLDS = {  # P(type | U=u); A has no preventive units (monotone), B has some
    "A": {0: {"doomed": 0.1, "causal": 0.2, "preventive": 0.0, "immune": 0.7},
          1: {"doomed": 0.5, "causal": 0.3, "preventive": 0.0, "immune": 0.2}},
    "B": {0: {"doomed": 0.0, "causal": 0.3, "preventive": 0.1, "immune": 0.6},
          1: {"doomed": 0.3, "causal": 0.5, "preventive": 0.2, "immune": 0.0}},
}


def cells(world):
    # exact joint of (U, X, type) as a list of (probability, u, x, type)
    out = []
    for u, pu in ((0, 1 - P_U1), (1, P_U1)):
        for x, px in ((0, 1 - P_X1[u]), (1, P_X1[u])):
            for t, pt in WORLDS[world][u].items():
                out.append((pu * px * pt, u, x, t))
    return out


def pr(world, cond):
    return sum(p for p, u, x, t in cells(world) if cond(u, x, t))


def y_obs(x, t):
    return TYPES[t][x]  # consistency: Y = Y_x when X = x


results = {}
for w in ("A", "B"):
    r = {}
    r["P(y1)"] = pr(w, lambda u, x, t: TYPES[t][1] == 1)
    r["P(y0)"] = pr(w, lambda u, x, t: TYPES[t][0] == 1)
    r["P(x,y)"] = pr(w, lambda u, x, t: x == 1 and y_obs(x, t) == 1)
    r["P(x',y)"] = pr(w, lambda u, x, t: x == 0 and y_obs(x, t) == 1)
    r["P(x,y')"] = pr(w, lambda u, x, t: x == 1 and y_obs(x, t) == 0)
    r["P(x',y')"] = pr(w, lambda u, x, t: x == 0 and y_obs(x, t) == 0)
    r["PN"] = pr(w, lambda u, x, t: x == 1 and t == "causal") / r["P(x,y)"]
    r["PS"] = pr(w, lambda u, x, t: x == 0 and t == "causal") / r["P(x',y')"]
    r["PNS"] = pr(w, lambda u, x, t: t == "causal")
    r["ETT"] = pr(w, lambda u, x, t: x == 1 and TYPES[t][1] - TYPES[t][0] == 1) / (r["P(x,y)"] + r["P(x,y')"]) \
        - pr(w, lambda u, x, t: x == 1 and TYPES[t][1] - TYPES[t][0] == -1) / (r["P(x,y)"] + r["P(x,y')"])
    results[w] = r

print("Data that any study could collect (identical in worlds A and B)")
for k in ("P(y1)", "P(y0)", "P(x,y)", "P(x',y)", "P(x,y')", "P(x',y')"):
    print(f"  {k:9s} A {results['A'][k]:.4f}   B {results['B'][k]:.4f}")

d = results["A"]
px = d["P(x,y)"] + d["P(x,y')"]
py_x = d["P(x,y)"] / px
py_nx = d["P(x',y)"] / (1 - px)
py = d["P(x,y)"] + d["P(x',y)"]
print("\nQuantities computed from those data")
print(f"  experiment: P(y1) - P(y0) = {d['P(y1)'] - d['P(y0)']:+.4f}")
print(f"  observational: P(y|x) = {py_x:.4f}, P(y|x') = {py_nx:.4f}, difference = {py_x - py_nx:+.4f}")
err = 1 - py_nx / py_x
cerr = (py - d["P(y0)"]) / d["P(x,y)"]
upper = (1 - d["P(y0)"] - d["P(x',y')"]) / d["P(x,y)"]
print(f"  excess risk ratio 1 - P(y|x')/P(y|x)      = {err:.4f}")
print(f"  corrected ratio (P(y) - P(y0)) / P(x,y)   = {cerr:.4f}")
print(f"  bounds on PN from combined data: [{max(0.0, cerr):.4f}, {min(1.0, upper):.4f}]")
print(f"  bounds on PNS from the experiment alone: [{max(0.0, d['P(y1)'] - d['P(y0)']):.4f}, "
      f"{min(d['P(y1)'], 1 - d['P(y0)']):.4f}]")
ett = py_x - (d["P(y0)"] - d["P(x',y)"]) / px
print(f"  effect on the treated, P(y|x) - (P(y0) - P(x',y)) / P(x) = {ett:+.4f}")

print("\nCounterfactual quantities (need the full model)")
for w in ("A", "B"):
    r = results[w]
    check = r["P(x,y)"] * r["PN"] + r["P(x',y')"] * r["PS"]
    print(f"  world {w}: PN {r['PN']:.4f}  PS {r['PS']:.4f}  PNS {r['PNS']:.4f}  "
          f"P(x,y)PN + P(x',y')PS = {check:.4f}  ETT {r['ETT']:+.4f}")

print("\nOne exposed unit that fell ill (X=1, Y=1), world A, three steps")
post = {}
for p, u, x, t in cells("A"):
    if x == 1 and y_obs(x, t) == 1:
        post[(u, t)] = post.get((u, t), 0.0) + p / d["P(x,y)"]
for (u, t), q in sorted(post.items()):
    print(f"  abduction: P(U={u}, type={t:7s} | X=1, Y=1) = {q:.4f}")
p_y0_zero = sum(q for (u, t), q in post.items() if TYPES[t][0] == 0)
print(f"  action do(X=0), prediction: P(Y0=0 | X=1, Y=1) = {p_y0_zero:.4f}")

print("\nSimulated units (n = 200000 per world); only the simulation sees both Y0 and Y1")
rng = np.random.default_rng(1989)
names = list(TYPES)
for w in ("A", "B"):
    n = 200000
    u = (rng.random(n) < P_U1).astype(int)
    x = (rng.random(n) < np.where(u == 1, P_X1[1], P_X1[0])).astype(int)
    probs = np.array([[WORLDS[w][k][t] for t in names] for k in (0, 1)])
    cum = probs.cumsum(axis=1)[u]
    t_idx = (rng.random(n)[:, None] > cum).sum(axis=1)
    y0 = np.array([TYPES[t][0] for t in names])[t_idx]
    y1 = np.array([TYPES[t][1] for t in names])[t_idx]
    y = np.where(x == 1, y1, y0)
    sel = (x == 1) & (y == 1)
    print(f"  world {w}: observed P(x,y) {sel.mean():.4f}, P(y|x') {y[x == 0].mean():.4f}; "
          f"P(y1) {y1.mean():.4f}, P(y0) {y0.mean():.4f}; share with Y0=0 among X=1,Y=1: {(y0[sel] == 0).mean():.4f}")
