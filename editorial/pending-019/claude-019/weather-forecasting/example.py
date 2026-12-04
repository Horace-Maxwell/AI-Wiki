# Toy medium-range forecasting on the Lorenz-96 ring (synthetic data only).
# One model time unit is read as 5 days, so a 0.05 step is 6 hours.
import numpy as np

rng = np.random.default_rng(2019)
K, F, DT, SUB = 40, 8.0, 0.01, 5   # five RK4 substeps of 0.01 make one 6-hour step


def tend(x):
    return (np.roll(x, -1, -1) - np.roll(x, 2, -1)) * np.roll(x, 1, -1) - x + F


def physics(x):
    for _ in range(SUB):
        k1 = tend(x)
        k2 = tend(x + DT / 2 * k1)
        k3 = tend(x + DT / 2 * k2)
        k4 = tend(x + DT * k3)
        x = x + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return x


def roll_out(model, x, steps):
    out = [x]
    for _ in range(steps):
        x = model(x)
        out.append(x)
    return np.stack(out, 1)  # (case, step, site)


def attractor_states(n):
    x = F + rng.normal(0, 1, (n, K))
    for _ in range(400):
        x = physics(x)
    return x


# "Reanalysis" for training: 24 trajectories of 75 days, every 6 hours
reanalysis = roll_out(physics, attractor_states(24), 300)
clim, sd = reanalysis.mean(), reanalysis.std()
q99 = np.quantile(reanalysis, 0.99)


def features(x):
    # 1, the 5 neighbours (scaled), and all their products of degree 2 and 3
    nb = [np.roll(x, s, -1) / sd for s in (2, 1, 0, -1, -2)]
    deg2 = {(i, j): nb[i] * nb[j] for i in range(5) for j in range(i, 5)}
    deg3 = [deg2[i, j] * nb[k] for (i, j) in deg2 for k in range(j, 5)]
    return np.stack([np.ones(x.shape)] + nb + list(deg2.values()) + deg3, -1)


PHI = features(reanalysis)  # features of every training state, computed once


def fit(lead, targets):
    A = PHI[:, :-lead].reshape(-1, PHI.shape[-1])
    return np.linalg.solve(A.T @ A, A.T @ targets.reshape(-1))  # least squares


# Learned emulator: one shared cubic map of 5 neighbours, predicting the 6-hour change
w_step = fit(1, reanalysis[:, 1:] - reanalysis[:, :-1])


def emulator(x):
    return x + features(x) @ w_step


# Test: 200 new cases, 10 days ahead, started from analyses with error 0.3
L, SIG = 40, 0.3
truth = roll_out(physics, attractor_states(200), L)
analysis = truth[:, 0] + rng.normal(0, SIG, truth[:, 0].shape)
runs = {
    "persistence": np.repeat(analysis[:, None], L + 1, 1),
    "physics": roll_out(physics, analysis, L),
    "emulator": roll_out(emulator, analysis, L),
}


def rmse(f, t):
    return np.sqrt(((f - t) ** 2).mean(axis=(0, 2)))


def acc(f, t):
    fa, ta = f - clim, t - clim
    return (fa * ta).sum(axis=(0, 2)) / np.sqrt((fa ** 2).sum(axis=(0, 2)) * (ta ** 2).sum(axis=(0, 2)))


print(f"climatology: mean {clim:.2f}, standard deviation {sd:.2f}, 99th percentile {q99:.2f}")
print(f"emulator: {len(w_step)} coefficients fitted on {reanalysis[:, 1:].size} site-steps")
print("lead(d)  RMSE: persist physics emulator   ACC: persist physics emulator")
for lead in (2, 4, 8, 12, 20, 28, 40):
    r = [rmse(runs[k], truth)[lead] for k in runs]
    a = [acc(runs[k], truth)[lead] for k in runs]
    print(f"{lead / 4:5.1f}   " + "".join(f"{v:8.2f}" for v in r) + "      " + "".join(f"{v:8.2f}" for v in a))

print(f"climatology forecast (always {clim:.2f}): RMSE {np.sqrt(((truth - clim) ** 2).mean()):.2f} (all leads pooled)")

print("\nemulator RMSE at day 3 by analysis error:")
for s in (0.0, 0.3, 0.6):
    start = truth[:, 0] + rng.normal(0, s, truth[:, 0].shape)
    print(f"  analysis error {s:.1f}: {rmse(roll_out(emulator, start, 12), truth[:, :13])[12]:.2f}")

print("\nsharp roll-out vs a direct MSE regression for each lead:")
print("lead(d)  RMSE: roll-out direct   activity: roll-out direct   extremes caught: roll-out direct  (n)")
for lead in (4, 12, 20, 28, 40):
    w_lead = fit(lead, reanalysis[:, lead:])
    direct = features(analysis) @ w_lead
    roll = runs["emulator"][:, lead]
    t = truth[:, lead]
    act = [np.std(f - clim) / np.std(t - clim) for f in (roll, direct)]
    hit = [np.mean(f[t > q99] > q99) for f in (roll, direct)]
    err = [np.sqrt(((f - t) ** 2).mean()) for f in (roll, direct)]
    print(f"{lead / 4:5.1f}   {err[0]:13.2f}{err[1]:7.2f}{act[0]:16.2f}{act[1]:7.2f}{hit[0]:22.2f}{hit[1]:7.2f}  ({np.sum(t > q99)})")


def crps(members, t):
    m = members.shape[1]
    skill = np.abs(members - t[:, None]).mean(axis=1)
    spread = np.abs(members[:, :, None] - members[:, None, :]).sum(axis=(1, 2)) / (2 * m * m)
    return (skill - spread).mean()


M, N = 20, 100
print(f"\nensembles of {M} emulator runs from perturbed analyses ({N} cases):")
print("perturbation lead(d)  CRPS  ens-mean RMSE  spread/skill   (single run: CRPS=MAE, RMSE)")
t_ens = truth[:N]
for pert in (0.3, 0.05):
    start = analysis[:N, None] + rng.normal(0, pert, (N, M, K))
    ens = roll_out(emulator, start.reshape(N * M, K), L).reshape(N, M, L + 1, K)
    for lead in (4, 12, 20, 28):
        e, t = ens[:, :, lead], t_ens[:, lead]
        mean = e.mean(1)
        skill = np.sqrt(((mean - t) ** 2).mean())
        spread = np.sqrt(e.var(1, ddof=1).mean())
        ssr = np.sqrt((M + 1) / M) * spread / skill
        single = runs["emulator"][:N, lead]
        print(f"{pert:8.2f} {lead / 4:8.1f} {crps(e, t):7.2f}{skill:11.2f}{ssr:13.2f}"
              f"      {np.abs(single - t).mean():5.2f} {np.sqrt(((single - t) ** 2).mean()):5.2f}")
