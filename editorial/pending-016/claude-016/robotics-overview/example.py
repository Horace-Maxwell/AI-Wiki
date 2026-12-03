# Synthetic, deterministic toy: a 1-D sliding block as a "task family".
# It illustrates three themes of the robot learning problem: variation across
# tasks (context), under-modelling, and sensing delay. No real robot or data.
import math

DT, T_END, GOAL = 0.01, 3.0, 1.0
N = int(round(T_END / DT))


def nominal_open_loop():
    # Bang-bang force plan computed for the designer's model: mass 1 kg, no friction.
    a = GOAL / (T_END / 2) ** 2
    return [a if k < N // 2 else -a for k in range(N)]


PLAN = nominal_open_loop()


def rollout(mass, friction, policy, delay_steps=0):
    x, v = 0.0, 0.0
    history = [(x, v)] * (delay_steps + 1)
    for k in range(N):
        xs, vs = history[0]                      # the controller sees stale state
        f = policy(k, xs, vs)
        v += DT * (f - friction * v) / mass
        x += DT * v
        history = history[1:] + [(x, v)]
    ok = abs(x - GOAL) < 0.02 and abs(v) < 0.05
    return x, v, ok


open_loop = lambda k, x, v: PLAN[k]
pd = lambda k, x, v: 6.0 * (GOAL - x) - 5.0 * v


def pd_with_context(mass):
    # Gains scaled by the task's known mass (a context variable).
    return lambda k, x, v: mass * (6.0 * (GOAL - x) - 5.0 * v)

tasks = [(0.5, 0.0), (1.0, 0.0), (2.0, 0.0), (1.0, 0.3)]
print("1) Same goal, four tasks (mass kg, viscous friction N s/m)")
policies = (("open-loop plan", lambda mass: open_loop),
            ("PD fixed gains", lambda mass: pd),
            ("PD x context  ", pd_with_context))
for name, make in policies:
    cells = []
    for mass, fr in tasks:
        x, v, ok = rollout(mass, fr, make(mass))
        cells.append(f"m={mass},c={fr}: x={x:+.3f}{' ok' if ok else ' FAIL'}")
    print(f"   {name} | " + " | ".join(cells))

print("2) PD feedback on m=1, c=0 with sensing/actuation delay")
for d in (0, 10, 15, 20, 30):
    x, v, ok = rollout(1.0, 0.0, pd, delay_steps=d)
    print(f"   delay {d * DT * 1000:4.0f} ms: final x={x:+.3f}, v={v:+.3f}, {'ok' if ok else 'FAIL'}")

print("3) Grid size if each state dimension gets 10 cells")
for n in (1, 3, 6, 20):
    print(f"   {n:2d} dims -> 10^{n} = {10 ** n:,} cells")
