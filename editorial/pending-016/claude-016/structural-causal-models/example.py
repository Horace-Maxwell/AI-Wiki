# Original synthetic SCMs: seeing, doing and imagining (no real data).
import itertools
import numpy as np

rng = np.random.default_rng(16)
N = 500_000
BETA, GAMMA, ALPHA = 1.5, 1.2, 0.8

print("Part A. Linear SCM with a hidden common cause U")
print("  U := N_U,  X := 0.8 U + N_X,  Y := 1.5 X + 1.2 U + N_Y  (all noises N(0,1))")
u, nx, ny = rng.standard_normal((3, N))
x = ALPHA * u + nx
y = BETA * x + GAMMA * u + ny
slope = np.cov(x, y)[0, 1] / np.var(x, ddof=1)
exact_slope = BETA + GAMMA * ALPHA / (ALPHA ** 2 + 1)
print(f"  rung 1, regression slope of Y on X: {slope:.4f} (exact {exact_slope:.4f})")


def y_under_do(x_value):
    # mutilated model: X's equation replaced by the constant x_value, same noises
    return BETA * x_value + GAMMA * u + ny


eff = y_under_do(1.0).mean() - y_under_do(0.0).mean()
print(f"  rung 2, E[Y|do(X=1)] - E[Y|do(X=0)]: {eff:.4f} (exact {BETA:.4f})")
near1 = np.abs(x - 1.0) < 0.05
print(f"  seeing X near 1: E[Y | X~1] = {y[near1].mean():.4f} (exact {exact_slope:.4f});"
      f"  doing X = 1: E[Y|do(X=1)] = {y_under_do(1.0).mean():.4f} (exact 1.5000)")

x_obs, y_obs = 1.0, 3.0
w = y_obs - BETA * x_obs                      # step 1: infer this unit's background term 1.2 U + N_Y
y_cf = BETA * 0.0 + w                         # steps 2-3: set X to 0, keep the background term, solve for Y
print(f"  rung 3, unit with X=1, Y=3: background term 1.2U+N_Y = {w:.2f}; Y had X been 0 = {y_cf:.2f}")

print("\nPart B. Two binary SCMs that agree on rungs 1 and 2 but not on rung 3")
print("  M1: X := U_X, Y := X xor U_Y      M2: X := U_X, Y := U_Y   (U_X, U_Y ~ Bernoulli(0.5))")


def model(name, ux, uy, do_x=None):
    xv = ux if do_x is None else do_x
    yv = (xv ^ uy) if name == "M1" else uy
    return xv, yv


for name in ("M1", "M2"):
    obs = {}
    for ux, uy in itertools.product((0, 1), repeat=2):
        key = model(name, ux, uy)
        obs[key] = obs.get(key, 0) + 0.25
    p_y_x1 = obs.get((1, 1), 0) / (obs.get((1, 0), 0) + obs.get((1, 1), 0))
    p_do = [sum(0.25 * model(name, ux, uy, do_x=v)[1]
                for ux, uy in itertools.product((0, 1), repeat=2)) for v in (0, 1)]
    # counterfactual: among units with X=1, Y=1, would Y have been 1 had X been 0?
    num = den = 0.0
    for ux, uy in itertools.product((0, 1), repeat=2):
        if model(name, ux, uy) == (1, 1):
            den += 0.25
            num += 0.25 * model(name, ux, uy, do_x=0)[1]
    print(f"  {name}: P(X,Y) cells = {[obs.get(k, 0) for k in [(0,0),(0,1),(1,0),(1,1)]]}, "
          f"P(Y=1|X=1) = {p_y_x1:.2f}, P(Y=1|do(X=0)) = {p_do[0]:.2f}, "
          f"P(Y=1|do(X=1)) = {p_do[1]:.2f}, P(Y_(X=0)=1 | X=1,Y=1) = {num / den:.2f}")
