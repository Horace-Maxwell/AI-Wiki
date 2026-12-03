import numpy as np

# Synthetic lane-keeping toy for DAgger versus behaviour cloning (no real vehicle or data).
# Same environment, expert and table learner as the behaviour-cloning article's example.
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


def rollout(table, n_ep, T, seed, beta=0.0):
    # table=None runs the expert. beta = per-step probability of executing the expert's
    # action instead of the table's (DAgger's mixture). The stored label is always the
    # expert's action at the visited state, whichever action was executed.
    rng = np.random.default_rng(seed)
    coin = np.random.default_rng(seed + 777)
    y, v = rng.normal(0.0, 0.1, n_ep), np.zeros(n_ep)
    crashed = np.zeros(n_ep, dtype=bool)
    cost = np.zeros(n_ep)
    cells, labels, mistakes, steps = [], [], 0, 0
    for t in range(T):
        a = expert(y, v) if table is None else table[cell(y, v)]
        if beta > 0.0:
            a = np.where(coin.random(n_ep) < beta, expert(y, v), a)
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


T, M, N = 100, 5, 8  # horizon, trajectories per iteration, iterations


def run(method, data_seed, n_test, eval_iters=range(1, N + 1), n_val=0):
    # method: "bc" (more expert trajectories each iteration), "dagger-I" (beta_i = I(i=1))
    # or "dagger-0.5" (beta_i = 0.5^(i-1)). Iteration 1 is expert data for every method.
    rows = []
    C_all, L_all = np.zeros(0, dtype=int), np.zeros(0, dtype=int)
    table = None
    for i in range(1, N + 1):
        if method == "bc" or i == 1:
            policy, beta = None, 1.0
        else:
            policy = table
            beta = 0.0 if method == "dagger-I" else 0.5 ** (i - 1)
        _, C, L, _ = rollout(policy, M, T, 100 * data_seed + i, beta=beta if policy is not None else 0.0)
        C_all, L_all = np.concatenate([C_all, C]), np.concatenate([L_all, L])
        table, seen = fit_table(C_all, L_all)
        if i in eval_iters:
            j_test, _, _, eps_own = rollout(table, n_test, T, 200)
            j_val = rollout(table, n_val, T, 5000)[0] if n_val else float("nan")
            rows.append((i, beta, C_all.size, int(seen.sum()), j_val, j_test, eps_own))
    return rows


print(f"T = {T}; each iteration collects {M} trajectories and labels every visited state "
      f"with the expert; {N} iterations. J = expected crash-steps per episode.")
print("1) Data seed 0; J_test on 2000 test episodes (seed 200), J_val on 500 validation episodes")
for method in ("bc", "dagger-I", "dagger-0.5"):
    rows = run(method, 0, 2000, n_val=500)
    print(f"   {method}")
    print("      iter  beta    labels  cells  J_val   J_test  eps_own")
    for i, beta, n, nc, jv, jt, eo in rows:
        print(f"      {i:<4d}  {beta:.4f}  {n:6d}  {nc:5d}  {jv:6.3f}  {jt:6.3f}  {eo:.4f}")
    best = min(rows, key=lambda r: (r[4], r[0]))
    print(f"      picked on validation: iteration {best[0]} (J_test {best[5]:.3f}); "
          f"last iteration J_test {rows[-1][5]:.3f}")

print("2) Five data seeds, 1000 test episodes: mean J_test at equal label budgets (min-max)")
its = (1, 2, 4, 8)
res = {m: np.array([[r[5] for r in run(m, s, 1000, eval_iters=its)] for s in range(5)])
       for m in ("bc", "dagger-I", "dagger-0.5")}
for k, i in enumerate(its):
    cells = [f"{m} {res[m][:, k].mean():.3f} ({res[m][:, k].min():.3f}-{res[m][:, k].max():.3f})"
             for m in res]
    print(f"   iteration {i} (~{M * T * i} labels): " + "; ".join(cells))
for k, i in enumerate(its[1:], start=1):
    wins = int(np.sum(res["dagger-I"][:, k] < res["bc"][:, k]))
    print(f"   iteration {i}: dagger-I lower than bc on {wins} of 5 seeds")

print("3) Lemma 4.1 term 2*T*beta_i with beta_i = 0.5^(i-1), T = 100 (informative only below 2)")
print("   " + ", ".join(f"i={i}: {2 * T * 0.5 ** (i - 1):g}" for i in range(1, 10)))
