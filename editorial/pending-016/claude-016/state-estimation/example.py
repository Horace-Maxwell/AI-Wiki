import numpy as np

# Synthetic discrete Bayes (grid) filter: a robot on a ring corridor of N cells
# with door/wall landmarks. Motion and sensor models are invented toy numbers.

N = 10
MOVE = {0: 0.1, 1: 0.8, 2: 0.1}
P_HIT, P_FALSE = 0.8, 0.1


def predict(belief, move=MOVE):
    out = np.zeros_like(belief)
    for step, p in move.items():
        out += p * np.roll(belief, step)
    return out


def likelihood(z, doors, p_hit=P_HIT, p_false=P_FALSE):
    is_door = np.isin(np.arange(N), doors)
    if z == 1:
        return np.where(is_door, p_hit, p_false)
    return np.where(is_door, 1 - p_hit, 1 - p_false)


def update(prior, z, doors, **kw):
    unnorm = likelihood(z, doors, **kw) * prior
    Z = unnorm.sum()
    return unnorm / Z, Z


def entropy_bits(b):
    nz = b[b > 0]
    return float(-(nz * np.log2(nz)).sum())


def run(doors, true_x, zs, **kw):
    b = np.full(N, 1.0 / N)
    rows = []
    for k in range(1, len(true_x)):
        b = predict(b)
        b, Z = update(b, zs[k - 1], doors, **kw)
        rows.append((k, true_x[k], zs[k - 1], int(b.argmax()), b.max(), b[true_x[k]],
                     entropy_bits(b), Z, b.copy()))
    return rows


DOORS = [0, 3, 4]
TRUE_X = [2, 3, 4, 5, 6, 8, 9, 9, 0]
ZS = [1 if x in DOORS else 0 for x in TRUE_X[1:]]
ZS[3] = 1

print("1) First step by hand: uniform prior, prediction, then z=door")
b0 = np.full(N, 1.0 / N)
bp = predict(b0)
post, Z1 = update(bp, 1, DOORS)
print("   predicted belief stays uniform:", np.allclose(bp, 0.1))
print("   normalizer Z = %.4f, door cell %.4f, wall cell %.4f" % (Z1, post[0], post[1]))

print("\n2) Filtering run (doors at %s, false 'door' reading at k=4)" % DOORS)
print("   k  true  z  argmax  P(argmax)  P(true)  H(bits)")
rows = run(DOORS, TRUE_X, ZS)
for k, xt, z, am, pm, pt, h, Z, b in rows:
    print("   %d  %4d  %d  %6d  %9.4f  %7.4f  %7.4f" % (k, xt, z, am, pm, pt, h))

print("\n3) Recursive filter vs brute-force batch posterior (first 4 steps)")
T = 4
A = np.zeros((N, N))
for i in range(N):
    for step, p in MOVE.items():
        A[i, (i + step) % N] += p
joint = np.full(N, 1.0 / N)
for k in range(1, T + 1):
    lk = likelihood(ZS[k - 1], DOORS)
    joint = joint[..., None] * A.reshape((1,) * (k - 1) + (N, N)) * lk
count = joint.size
batch = joint.reshape(-1, N).sum(axis=0)
batch /= batch.sum()
rec = rows[T - 1][8]
print("   trajectories enumerated: %d, max |batch - recursive| < 1e-12: %s"
      % (count, np.abs(batch - rec).max() < 1e-12))
print("   batch p(x_4 | y_1:4) =", np.round(batch, 4))

print("\n4) Observability: periodic map, doors at [0, 5]")
pdoors = [0, 5]
zs_p = [1 if x in pdoors else 0 for x in TRUE_X[1:]]
rows_p = run(pdoors, TRUE_X, zs_p)
gap = max(np.abs(r[8] - np.roll(r[8], 5)).max() for r in rows_p)
last = rows_p[-1][8]
print("   max |p(x) - p(x+5)| over all steps = %.1e" % gap)
print("   final belief: p(0) = %.4f, p(5) = %.4f, true cell %d" % (last[0], last[5], TRUE_X[-1]))

print("\n5) Overconfident sensor model: filter assumes P(door | wall) = 0")
rows_o = run(DOORS, TRUE_X[:5], ZS[:4], p_false=0.0)
for k, xt, z, am, pm, pt, h, Z, b in rows_o:
    print("   k=%d true=%d z=%d argmax=%d P(argmax)=%.4f P(true)=%.4f exactly zero: %s"
          % (k, xt, z, am, pm, pt, pt == 0.0))
