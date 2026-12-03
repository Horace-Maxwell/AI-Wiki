# Synthetic 2-D reaching task: a toy observer model scores predictability and legibility.
import numpy as np

S = np.array([0.0, 0.0])
TARGET = np.array([0.15, 1.0])
OTHER = np.array([-0.15, 1.0])
BETA = 20.0
T = 60


def path(bend, goal):
    t = np.linspace(0.0, 1.0, T + 1)[:, None]
    mid = 0.5 * (S + goal) + np.array([bend, 0.0])
    return (1 - t) ** 2 * S + 2 * (1 - t) * t * mid + t ** 2 * goal


def length(xi):
    return float(np.sum(np.linalg.norm(np.diff(xi, axis=0), axis=1)))


def goal_probs(xi, goals):
    probs = []
    for k in range(1, len(xi)):
        q = xi[k]
        done = length(xi[: k + 1])
        scores = np.array([np.exp(-BETA * (done + np.linalg.norm(g - q)) + BETA * np.linalg.norm(g - S))
                           for g in goals])
        probs.append(scores / scores.sum())
    return np.array(probs)


def legibility(xi, goals, true_idx=0):
    p = goal_probs(xi, goals)[:, true_idx]
    f = T - np.arange(1, T + 1)
    return float(np.sum(p * f) / np.sum(f)), p


def predictability(xi, goal):
    return float(np.exp(-BETA * (length(xi) - np.linalg.norm(goal - S))))


goals = [TARGET, OTHER]
direct = path(0.0, TARGET)
bent = path(0.35, TARGET)
print("Goals: target (0.15, 1.0), other (-0.15, 1.0); start (0, 0); cost C = 20 x path length")
for name, xi in [("direct", direct), ("bent right", bent)]:
    leg, p = legibility(xi, goals)
    first = next((k + 1 for k, v in enumerate(p) if v >= 0.8), None)
    print(f"  {name:10s}: length {length(xi):.3f} m, predictability {predictability(xi, TARGET):.3f}, "
          f"legibility {leg:.3f}, P(target) at 10%/25%/50% of motion = "
          f"{p[5]:.3f}/{p[14]:.3f}/{p[29]:.3f}, first step with P >= 0.8: {first} of {T}")

print("\nTrade-off L = legibility - lam * C over bends 0.0..0.6")
bends = np.round(np.arange(0.0, 0.61, 0.05), 2)
table = [(b, legibility(path(b, TARGET), goals)[0], BETA * length(path(b, TARGET))) for b in bends]
for b, leg, c in table:
    print(f"  bend {b:.2f}: legibility {leg:.3f}, C {c:.3f}")
for lam in [0.0, 0.01, 0.05, 0.2]:
    best = max(table, key=lambda r: r[1] - lam * r[2])
    print(f"  lam = {lam:4.2f}: best bend {best[0]:.2f}")

print("\nUnambiguous scene: other goal moved to (-1.0, 1.0)")
far_goals = [TARGET, np.array([-1.0, 1.0])]
for name, xi in [("direct", direct), ("bent right", bent)]:
    leg, p = legibility(xi, far_goals)
    first = next((k + 1 for k, v in enumerate(p) if v >= 0.8), None)
    print(f"  {name:10s}: legibility {leg:.3f}, first step with P >= 0.8: {first} of {T}")
