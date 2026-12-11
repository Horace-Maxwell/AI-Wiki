import numpy as np

# Synthetic 2-D boids: constant speed, each agent sees only neighbours within R.
N, STEPS, SEEDS = 40, 300, 10
R, R_SEP = 3.0, 1.0          # perception radius, separation radius
SPEED, MAX_TURN, NOISE = 0.1, 0.3, 0.05
W_SEP, W_ALI, W_COH = 1.5, 1.0, 0.5


def step(pos, head, rng, w_sep, w_ali, w_coh):
    diff = pos[None, :, :] - pos[:, None, :]          # diff[i, j] = pos[j] - pos[i]
    dist = np.linalg.norm(diff, axis=2)
    np.fill_diagonal(dist, np.inf)
    near = dist < R
    close = dist < R_SEP
    vel = np.stack([np.cos(head), np.sin(head)], axis=1)
    steer = vel.copy()
    cnt = near.sum(axis=1)
    has = cnt > 0
    if w_ali:
        mean_vel = (near[:, :, None] * vel[None, :, :]).sum(axis=1)
        steer[has] += w_ali * mean_vel[has] / cnt[has, None]
    if w_coh:
        centre = (near[:, :, None] * diff).sum(axis=1)
        steer[has] += w_coh * centre[has] / cnt[has, None]
    if w_sep:
        away = -(close[:, :, None] * diff / np.maximum(dist, 1e-9)[:, :, None] ** 2).sum(axis=1)
        steer += w_sep * away
    want = np.arctan2(steer[:, 1], steer[:, 0])
    turn = np.clip((want - head + np.pi) % (2 * np.pi) - np.pi, -MAX_TURN, MAX_TURN)
    head = head + turn + NOISE * rng.normal(size=N)
    pos = pos + SPEED * np.stack([np.cos(head), np.sin(head)], axis=1)
    return pos, head


def measures(pos, head):
    order = np.hypot(np.cos(head).mean(), np.sin(head).mean())
    spread = np.linalg.norm(pos - pos.mean(axis=0), axis=1).mean()
    d = np.linalg.norm(pos[None] - pos[:, None], axis=2)
    np.fill_diagonal(d, np.inf)
    seen, groups = np.zeros(N, bool), 0
    for i in range(N):
        if not seen[i]:
            groups += 1
            stack = [i]
            seen[i] = True
            while stack:
                j = stack.pop()
                for k in np.flatnonzero((d[j] < R) & ~seen):
                    seen[k] = True
                    stack.append(k)
    return order, spread, d.min(), groups


def run(w_sep, w_ali, w_coh, checkpoints=(0, 50, 100, 300)):
    table = {t: [] for t in checkpoints}
    for s in range(SEEDS):
        rng = np.random.default_rng(100 + s)
        pos = rng.uniform(0.0, 6.0, (N, 2))
        head = rng.uniform(-np.pi, np.pi, N)
        for t in range(STEPS + 1):
            if t in table:
                table[t].append(measures(pos, head))
            if t < STEPS:
                pos, head = step(pos, head, rng, w_sep, w_ali, w_coh)
    return {t: np.mean(v, axis=0) for t, v in table.items()}


cases = [("all three rules", W_SEP, W_ALI, W_COH),
         ("no alignment", W_SEP, 0.0, W_COH),
         ("no cohesion", W_SEP, W_ALI, 0.0),
         ("no separation", 0.0, W_ALI, W_COH)]
print(f"{N} agents, {SEEDS} seeds, means over seeds")
print("order = |mean heading vector| (1 = all aligned); spread = mean distance to centroid;")
print("min gap = smallest pairwise distance; groups = clusters linked by distance < R")
for name, ws, wa, wc in cases:
    res = run(ws, wa, wc)
    print(f"\n{name}")
    for t, (o, sp, g, k) in res.items():
        print(f"  t={t:3d}  order {o:.3f}  spread {sp:6.2f}  min gap {g:.3f}  groups {k:.1f}")
