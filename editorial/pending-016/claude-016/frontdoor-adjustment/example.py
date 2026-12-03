# Front-door adjustment on synthetic models with a hidden confounder (original toy, not real data).
import itertools

import numpy as np


def model(u_to_m=0.0, x_to_y=0.0):
    # U hidden; X treatment; M mediator; Y outcome (all binary)
    def p(v, s):
        if v == "U":
            return 0.5
        if v == "X":
            return 0.2 + 0.6 * s["U"]
        if v == "M":
            return 0.1 + 0.7 * s["X"] + u_to_m * s["U"]
        if v == "Y":
            return 0.1 + 0.5 * s["M"] + 0.3 * s["U"] + x_to_y * s["X"]
    return p


ORDER = ["U", "X", "M", "Y"]


def joint(p, do_x=None):
    tab = []
    for bits in itertools.product((0, 1), repeat=4):
        s = dict(zip(ORDER, bits))
        pr = 1.0
        for v in ORDER:
            if v == "X" and do_x is not None:
                pr *= 1.0 if s["X"] == do_x else 0.0
            else:
                q = p(v, s)
                pr *= q if s[v] == 1 else 1 - q
        tab.append((s, pr))
    return tab


def P(tab, **c):
    return sum(pr for s, pr in tab if all(s[k] == v for k, v in c.items()))


def cond(tab, y, **c):
    return P(tab, Y=y, **c) / P(tab, **c)


def front_door(tab, x):
    # sum_m P(m|x) sum_x' P(Y=1|m,x') P(x')  -- uses only X, M, Y
    tot = 0.0
    for m in (0, 1):
        pm = P(tab, M=m, X=x) / P(tab, X=x)
        inner = sum(cond(tab, 1, M=m, X=xp) * P(tab, X=xp) for xp in (0, 1))
        tot += pm * inner
    return tot


def report(label, p):
    obs = joint(p)
    true = P(joint(p, 1), Y=1) - P(joint(p, 0), Y=1)
    naive = cond(obs, 1, X=1) - cond(obs, 1, X=0)
    fd = front_door(obs, 1) - front_door(obs, 0)
    adj_m = sum((cond(obs, 1, X=1, M=m) - cond(obs, 1, X=0, M=m)) * P(obs, M=m) for m in (0, 1))
    print(f"  {label}")
    print(f"    true effect {true:+.4f} | naive {naive:+.4f} | front-door {fd:+.4f} | "
          f"'adjust for M' {adj_m:+.4f}")
    return obs


print("Part A. Front-door conditions hold: U -> X, U -> Y, X -> M -> Y, U hidden")
print("  P(U=1)=0.5; P(X=1|U)=0.2+0.6U; P(M=1|X)=0.1+0.7X; P(Y=1|M,U)=0.1+0.5M+0.3U")
obs = report("exact, on the joint distribution:", model())
print("  pieces of the formula (exact):")
print(f"    P(X=1) = {P(obs, X=1):.4f}")
for x in (0, 1):
    print(f"    P(M=1|X={x}) = {P(obs, M=1, X=x) / P(obs, X=x):.4f}")
for m in (0, 1):
    vals = [cond(obs, 1, M=m, X=xp) for xp in (0, 1)]
    inner = sum(v * P(obs, X=xp) for xp, v in zip((0, 1), vals))
    print(f"    P(Y=1|M={m},X=0) = {vals[0]:.4f}, P(Y=1|M={m},X=1) = {vals[1]:.4f}, "
          f"averaged over P(x') = {inner:.4f}")
print(f"    P(Y=1|do(X=1)) via front door = {front_door(obs, 1):.4f}; via do = {P(joint(model(), 1), Y=1):.4f}")
print(f"    P(Y=1|do(X=0)) via front door = {front_door(obs, 0):.4f}; via do = {P(joint(model(), 0), Y=1):.4f}")

print("\n  finite sample, n = 200000 draws from the same model (U discarded):")
rng = np.random.default_rng(1995)
n = 200_000
U = (rng.random(n) < 0.5).astype(int)
X = (rng.random(n) < 0.2 + 0.6 * U).astype(int)
M = (rng.random(n) < 0.1 + 0.7 * X).astype(int)
Y = (rng.random(n) < 0.1 + 0.5 * M + 0.3 * U).astype(int)
px1 = X.mean()


def fd_hat(x):
    tot = 0.0
    for m in (0, 1):
        pm = np.mean(M[X == x] == m)
        inner = sum(Y[(M == m) & (X == xp)].mean() * (px1 if xp else 1 - px1) for xp in (0, 1))
        tot += pm * inner
    return tot


print(f"    naive {Y[X == 1].mean() - Y[X == 0].mean():+.4f} | front-door {fd_hat(1) - fd_hat(0):+.4f}")

print("\nPart B. What breaks it (exact)")
report("hidden U also affects M: P(M=1|X,U) = 0.1+0.7X+0.15U", model(u_to_m=0.15))
report("X also affects Y directly: P(Y=1|X,M,U) = 0.1+0.5M+0.3U+0.15X", model(x_to_y=0.15))

print("\nPart C. Linear version: effect = (slope of M on X) * (slope of Y on M given X)")
print("  U ~ N(0,1); X := U + e; M := 0.8 X + e; Y := 1.5 M + 1.0 U + e;  true effect 0.8 * 1.5 = 1.2")
U = rng.standard_normal(n)
X = U + rng.standard_normal(n)
M = 0.8 * X + rng.standard_normal(n)
Y = 1.5 * M + 1.0 * U + rng.standard_normal(n)


def ols(y, *cols):
    Z = np.column_stack([np.ones_like(y)] + list(cols))
    return np.linalg.lstsq(Z, y, rcond=None)[0][1:]


a = ols(M, X)[0]
b = ols(Y, M, X)[0]
print(f"  slope of Y on X (naive) = {ols(Y, X)[0]:.4f}  (exact 1.7000)")
print(f"  a = {a:.4f} (exact 0.8000), b = {b:.4f} (exact 1.5000), a*b = {a * b:.4f}  (exact 1.2000)")
