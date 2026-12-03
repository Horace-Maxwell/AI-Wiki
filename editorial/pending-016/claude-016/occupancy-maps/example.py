import numpy as np

# Synthetic log-odds occupancy grid mapping with known poses (original toy, not real data).

RES = 0.25
N = 40
P_HIT, P_MISS = 0.7, 0.3
L_OCC = np.log(P_HIT / (1 - P_HIT))
L_FREE = np.log(P_MISS / (1 - P_MISS))
MAX_RANGE = 8.0


def prob(l):
    return 1.0 - 1.0 / (1.0 + np.exp(l))


print("== 1. one cell, four readings (prior 0.5, so the prior term is zero) ==")
print(f"inverse model: p(occ | hit) = {P_HIT}, p(occ | pass-through) = {P_MISS}")
print(f"log-odds increments: hit {L_OCC:+.4f}, pass-through {L_FREE:+.4f}")
seq = ["hit", "hit", "miss", "hit"]
l = 0.0
odds_p = 0.5
for r in seq:
    l += L_OCC if r == "hit" else L_FREE
    like = P_HIT if r == "hit" else P_MISS
    odds_p = like * odds_p / (like * odds_p + (1 - like) * (1 - odds_p))
    print(f"  after {r:4s}: log-odds {l:+.4f}  p = {prob(l):.4f}  (direct Bayes: {odds_p:.4f})")

truth = np.zeros((N, N), dtype=bool)
truth[0, :] = truth[-1, :] = truth[:, 0] = truth[:, -1] = True
truth[16:24, 24:32] = True
truth[28:36, 12:14] = True


def cell_of(x, y):
    return int(np.floor(y / RES)), int(np.floor(x / RES))


def true_range(x, y, ang):
    s = np.arange(0.0, MAX_RANGE, 0.01)
    px, py = x + s * np.cos(ang), y + s * np.sin(ang)
    rows = np.clip(np.floor(py / RES).astype(int), 0, N - 1)
    cols = np.clip(np.floor(px / RES).astype(int), 0, N - 1)
    hit = np.nonzero(truth[rows, cols])[0]
    return s[hit[0]] if len(hit) else MAX_RANGE


def beam_cells(x, y, ang, r):
    s = np.arange(0.0, r, RES / 5)
    seen = []
    for d in s:
        c = cell_of(x + d * np.cos(ang), y + d * np.sin(ang))
        if not seen or seen[-1] != c:
            seen.append(c)
    end = cell_of(x + r * np.cos(ang), y + r * np.sin(ang))
    return [c for c in seen if c != end], end


rng = np.random.default_rng(16)
poses = [(2.0, 2.0), (2.0, 5.0), (2.0, 8.0), (5.0, 8.0), (5.0, 5.0), (5.0, 2.0), (8.0, 2.0), (8.5, 8.0)]
angles = np.deg2rad(np.arange(0, 360, 5))
L = np.zeros((N, N))
hits = np.zeros((N, N), dtype=int)
for x, y in poses:
    assert not truth[cell_of(x, y)]
    for a in angles:
        r_true = true_range(x, y, a)
        r = min(r_true + rng.normal(0.0, 0.05), MAX_RANGE)
        free, end = beam_cells(x, y, a, r)
        for c in free:
            L[c] += L_FREE
        if r < MAX_RANGE:
            L[end] += L_OCC
            hits[end] += 1

P = prob(L)
occ = P > 0.65
free = P < 0.35
unk = ~(occ | free)
print("\n== 2. map from 8 known poses x 72 beams (5 deg), range noise sigma 0.05 m ==")
print(f"grid {N} x {N} cells of {RES} m; truly occupied cells: {truth.sum()}, truly free: {(~truth).sum()}")
print(f"classified occupied (p > 0.65): {occ.sum()}, free (p < 0.35): {free.sum()}, unknown: {unk.sum()}")
print(f"  truly occupied -> occupied {np.sum(occ & truth)}, free {np.sum(free & truth)}, unknown {np.sum(unk & truth)}")
print(f"  truly free     -> occupied {np.sum(occ & ~truth)}, free {np.sum(free & ~truth)}, unknown {np.sum(unk & ~truth)}")
obs = ~unk
acc = np.mean(occ[obs] == truth[obs])
print(f"accuracy on classified cells: {acc:.4f}")
inside_box = np.zeros((N, N), dtype=bool)
inside_box[17:23, 25:31] = True
print(f"interior cells of the box (never reached by a beam): {inside_box.sum()}, "
      f"all unknown: {bool(np.all(unk[inside_box]))}")
row = 20
print(f"row {row} (y = {row * RES + RES / 2} m), p rounded, columns 18..33:")
print("  " + " ".join(f"{v:.2f}" for v in P[row, 18:34]))

print("\n== 3. the independence assumption: one beam repeated by a robot that does not move ==")
for n_scans in (1, 5, 20, 50):
    lv = n_scans * L_OCC
    print(f"  {n_scans:2d} identical hits -> log-odds {lv:6.2f}, p = {prob(lv):.4f}, "
          f"1 - p = {1.0 / (1.0 + np.exp(lv)):.1e}")

print("\n== 4. a dynamic object: occupied for 10 scans, then empty ==")
for clamp in (None, 2.0):
    lv = 0.0
    trace = []
    for k in range(40):
        lv += L_OCC if k < 10 else L_FREE
        if clamp is not None:
            lv = float(np.clip(lv, -clamp, clamp))
        if k + 1 in (10, 15, 20, 30, 40):
            trace.append(f"k={k + 1}: p={prob(lv):.3f}")
    label = "no clamping" if clamp is None else f"clamp log-odds to +/-{clamp}"
    print(f"  {label}: " + ", ".join(trace))
