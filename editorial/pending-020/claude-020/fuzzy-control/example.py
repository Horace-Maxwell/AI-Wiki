import numpy as np

# Synthetic toy, not a real plant: a first-order heater
#   T[k+1] = T[k] + DT/TAU * (-(T[k] - T_AMB) + K*u[k]),  heater power u in [0, 1].
# Plant numbers, membership functions, rule table and gains are the example author's choices.
T_AMB, K, TAU, DT, SP, STEPS = 20.0, 60.0, 50.0, 1.0, 50.0, 600
E_SCALE, DE_SCALE, DU_MAX = 10.0, 0.5, 0.04
NAMES = ["N", "Z", "P"]
TERMS = {"N": (-1.0, -1.0, 0.0), "Z": (-1.0, 0.0, 1.0), "P": (0.0, 1.0, 1.0)}
CENTRE = {"N": -1.0, "Z": 0.0, "P": 1.0}
# Rule table: output term from the sum of the two input term indices (N=-1, Z=0, P=+1), clipped.
RULES = {(a, b): NAMES[min(max(i + j - 1, 0), 2)]
         for i, a in enumerate(NAMES) for j, b in enumerate(NAMES)}


def tri(x, a, b, c):
    left = 1.0 if b == a else (x - a) / (b - a)
    right = 1.0 if c == b else (c - x) / (c - b)
    return max(min(left, right), 0.0)


def grades(x):
    x = min(max(x, -1.0), 1.0)
    return {n: tri(x, *TERMS[n]) for n in NAMES}


W = np.round(np.linspace(-1.0, 1.0, 21), 10)
OUT = {n: np.array([tri(w, *TERMS[n]) for w in W]) for n in NAMES}


def fire(e, de):
    ge, gd = grades(e / E_SCALE), grades(de / DE_SCALE)
    return {(a, b): min(ge[a], gd[b]) for a in NAMES for b in NAMES}


def mamdani(e, de, how):
    agg = np.zeros_like(W)
    for rule, alpha in fire(e, de).items():
        agg = np.maximum(agg, np.minimum(alpha, OUT[RULES[rule]]))
    if agg.max() == 0.0:
        return 0.0
    if how == "COA":
        z = float((agg * W).sum() / agg.sum())
    else:
        z = float(W[np.isclose(agg, agg.max())].mean())
    return z * DU_MAX + 0.0


def sugeno(e, de):
    alphas = fire(e, de)
    den = sum(alphas.values())
    num = sum(alpha * CENTRE[RULES[rule]] for rule, alpha in alphas.items())
    return (num / den if den else 0.0) * DU_MAX


def linear(e, de):
    return DU_MAX * (e / E_SCALE + de / DE_SCALE)


print("1) Rule table (rows: error e, columns: change of error de; output: change of heater power)")
print("        " + "  ".join(f"de={b}" for b in NAMES))
for a in NAMES:
    print(f"  e={a}   " + "     ".join(RULES[(a, b)] for b in NAMES))

print()
print("2) One inference step at e = 6.0 C, de = -0.1 C/s")
e0, de0 = 6.0, -0.1
ge, gd = grades(e0 / E_SCALE), grades(de0 / DE_SCALE)
print("  e grades:  " + ", ".join(f"{n}={ge[n]:.2f}" for n in NAMES))
print("  de grades: " + ", ".join(f"{n}={gd[n]:.2f}" for n in NAMES))
for rule, alpha in fire(e0, de0).items():
    if alpha > 0:
        print(f"  IF e is {rule[0]} AND de is {rule[1]} THEN du is {RULES[rule]}: strength {alpha:.2f}")
print(f"  Mamdani + centre of area : du = {mamdani(e0, de0, 'COA'):.5f}")
print(f"  Mamdani + mean of maxima : du = {mamdani(e0, de0, 'MOM'):.5f}")
print(f"  Sugeno (constant outputs): du = {sugeno(e0, de0):.5f}")
print(f"  linear incremental rule  : du = {linear(e0, de0):.5f}")


def simulate(kind):
    T, u, e_prev = T_AMB, 0.0, SP - T_AMB
    ys = []
    for _ in range(STEPS):
        e = SP - T
        de = (e - e_prev) / DT
        e_prev = e
        if kind == "P (Kp=0.1)":
            u = 0.1 * e
        elif kind == "linear incremental":
            u = u + linear(e, de)
        elif kind == "Mamdani COA":
            u = u + mamdani(e, de, "COA")
        elif kind == "Mamdani MOM":
            u = u + mamdani(e, de, "MOM")
        else:
            u = u + sugeno(e, de)
        u = min(max(u, 0.0), 1.0)
        T = T + DT / TAU * (-(T - T_AMB) + K * u)
        ys.append(T)
    return np.array(ys)


print()
print(f"3) Step from {T_AMB:.0f} C to {SP:.0f} C, {STEPS} s, 2% settling band (+-0.6 C)")
print("  controller           settle_s  overshoot_%  final_error_C")
for kind in ["P (Kp=0.1)", "linear incremental", "Mamdani COA", "Mamdani MOM", "Sugeno"]:
    ys = simulate(kind)
    band = 0.02 * (SP - T_AMB)
    out = np.where(np.abs(ys - SP) > band)[0]
    if len(out) == 0:
        settle = "0"
    elif out[-1] == STEPS - 1:
        settle = "never"
    else:
        settle = f"{(out[-1] + 1) * DT:.0f}"
    over = max(0.0, (ys.max() - SP) / (SP - T_AMB) * 100)
    print(f"  {kind:20s} {settle:>8s}  {over:11.2f}  {SP - ys[-1]:13.3f}")
print(f"  P-control offset by formula (SP-T_AMB)/(1+K*Kp) = {(SP - T_AMB) / (1 + K * 0.1):.3f}")

print()
print("4) Why mean of maxima stalls: du at de = 0 for small errors")
for e in [-4.0, -2.4, 2.0, 4.0, 6.0]:
    print(f"  e = {e:5.1f} C: MOM du = {mamdani(e, 0.0, 'MOM'):.5f}, "
          f"COA du = {mamdani(e, 0.0, 'COA'):.5f}, Sugeno du = {sugeno(e, 0.0):.5f}")
