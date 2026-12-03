import numpy as np

# Synthetic lane-keeping toy for behaviour cloning (no real vehicle, images or data).
# State: lateral offset y (m) and lateral velocity v (m/step).
#   y[t+1] = y[t] + v[t],   v[t+1] = v[t] + u[t] + w[t],   w ~ N(0, 0.02^2)
# Actions u: 5 steering values. |y| > 1 is a crash: absorbing, cost 1 on that step and on
# every later step, so the per-step cost lies in [0, 1].
# The state is cut into a 20 x 20 grid of cells (0.1 m in y, 0.05 m/step in v).
# Expert: the action closest to -(0.3*y_c + 0.8*v_c) at the centre (y_c, v_c) of the cell,
# so it is constant on each cell and a table can copy it exactly.
# Learner: lookup table over cells, fitted by majority vote; unseen cells default to u = 0.
ACTIONS = np.array([-0.1, -0.05, 0.0, 0.05, 0.1])
Y_EDGES = np.linspace(-1.0, 1.0, 21)
V_EDGES = np.linspace(-0.5, 0.5, 21)
NB = 20


def index(y, v):
    iy = np.clip(np.digitize(y, Y_EDGES) - 1, 0, NB - 1)
    iv = np.clip(np.digitize(v, V_EDGES) - 1, 0, NB - 1)
    return iy, iv


def cell(y, v):
    iy, iv = index(y, v)
    return iy * NB + iv


def expert(y, v):
    iy, iv = index(y, v)
    yc, vc = Y_EDGES[iy] + 0.05, V_EDGES[iv] + 0.025
    return np.argmin(np.abs(ACTIONS[None, :] + (0.3 * yc + 0.8 * vc)[:, None]), axis=1)


def fit_table(cells, labels):
    counts = np.zeros((NB * NB, ACTIONS.size))
    np.add.at(counts, (cells, labels), 1)
    table = np.full(NB * NB, 2)
    seen = counts.sum(axis=1) > 0
    table[seen] = np.argmax(counts[seen], axis=1)
    return table, seen


def rollout(table, n_ep, T, seed, wide=False):
    # table=None runs the expert. Returns mean cost, visited cells, expert labels and the
    # learner's error rate on the states it visited itself.
    rng = np.random.default_rng(seed)
    if wide:
        y, v = rng.uniform(-0.8, 0.8, n_ep), rng.uniform(-0.2, 0.2, n_ep)
    else:
        y, v = rng.normal(0.0, 0.1, n_ep), np.zeros(n_ep)
    crashed = np.zeros(n_ep, dtype=bool)
    cost = np.zeros(n_ep)
    cells, labels, mistakes, steps = [], [], 0, 0
    for t in range(T):
        a = expert(y, v) if table is None else table[cell(y, v)]
        live = ~crashed
        cells.append(cell(y[live], v[live]))
        labels.append(expert(y[live], v[live]))
        mistakes += np.sum(a[live] != labels[-1])
        steps += live.sum()
        y_next = y + v
        v_next = v + ACTIONS[a] + rng.normal(0.0, 0.02, n_ep)
        y = np.where(crashed, y, y_next)
        v = np.where(crashed, v, v_next)
        crashed |= np.abs(y) > 1.0
        cost += crashed
    return cost.mean(), np.concatenate(cells), np.concatenate(labels), mistakes / max(steps, 1)


# 1) Behaviour cloning from 5 expert demonstrations of 100 steps
_, C, L, _ = rollout(None, 5, 100, 1)
table, seen = fit_table(C, L)
print("1) BC from 5 expert episodes x 100 steps")
print(f"   labels = {C.size}, cells seen = {seen.sum()} of {NB * NB}, "
      f"training error = {np.mean(table[C] != L):.4f}")

# 2) Cost versus horizon, and the bound J(pi) <= J(pi*) + T^2 * eps (Ross and Bagnell 2010)
print("2) Expected crash-steps J versus horizon T (2000 test episodes each)")
print("   T     J(expert)  J(BC)     J(BC)/T  eps_E    J*+T^2*eps_E  eps_own(BC)")
for T in (25, 50, 100, 200, 400):
    j_exp, C_exp, L_exp, _ = rollout(None, 2000, T, 100 + T)
    eps_e = np.mean(table[C_exp] != L_exp)
    j_bc, _, _, eps_own = rollout(table, 2000, T, 100 + T)
    print(f"   {T:<5d} {j_exp:9.3f}  {j_bc:8.3f}  {j_bc / T:7.4f}  {eps_e:.4f}  {j_exp + T * T * eps_e:12.2f}  {eps_own:.4f}")

# 3) Same label budget, demonstrations started away from the lane centre (recovery data)
_, C2, L2, _ = rollout(None, 5, 100, 1, wide=True)
table2, seen2 = fit_table(C2, L2)
print("3) BC from 5 expert episodes started at y ~ U(-0.8, 0.8), v ~ U(-0.2, 0.2) (500 labels)")
print(f"   cells seen = {seen2.sum()} of {NB * NB}")
for T in (100, 400):
    j1 = rollout(table, 2000, T, 100 + T)[0]
    j2 = rollout(table2, 2000, T, 100 + T)[0]
    print(f"   T = {T}: J(BC, centred demos) = {j1:.3f}, J(BC, spread demos) = {j2:.3f}")

# 4) Two demonstrators pass an obstacle on opposite sides: squared loss averages them
demo = np.array([+1.0] * 50 + [-1.0] * 50)
print("4) Bimodal demonstrations (+1 = pass left, -1 = pass right), 50 each")
print(f"   least-squares constant prediction = {demo.mean():.2f} (steers straight at the obstacle)")
