import numpy as np

# N simulated workers in one process. Each algorithm is a list of rounds;
# a round is a list of messages (src, dst, lo, hi, add) over element range
# [lo, hi). All messages in a round use the buffers as they were before it.
# Alpha-beta model: a message of b bytes costs ALPHA + b / BW, a round costs
# its slowest message, and local addition time is ignored.
ALPHA, BW = 10e-6, 12.5e9  # 10 microseconds, 12.5 GB/s (invented)


def run(bufs, rounds):
    n, length = bufs.shape
    sent = np.zeros(n)
    for msgs in rounds:
        old = bufs.copy()
        for src, dst, lo, hi, add in msgs:
            if add:
                bufs[dst, lo:hi] += old[src, lo:hi]
            else:
                bufs[dst, lo:hi] = old[src, lo:hi]
            sent[src] += (hi - lo) / length
    return sent


def sim_time(rounds, length, size, link=lambda s, d: (ALPHA, BW)):
    total = 0.0
    for msgs in rounds:
        total += max(link(s, d)[0] + (hi - lo) / length * size / link(s, d)[1]
                     for s, d, lo, hi, _ in msgs)
    return total


def naive(n, length):
    gather = [[(r, 0, 0, length, True)] for r in range(1, n)]
    bcast = [[(0, r, 0, length, False)] for r in range(1, n)]
    return gather + bcast


def tree(n, length):
    up, down, d = [], [], 1
    while d < n:
        up.append([(r, r - d, 0, length, True) for r in range(d, n, 2 * d)])
        down.insert(0, [(r - d, r, 0, length, False) for r in range(d, n, 2 * d)])
        d *= 2
    return up + down


def halving_doubling(n, length):
    own = [(0, length)] * n
    rs, history, d = [], [], 1
    while d < n:
        msgs, new = [], []
        for r in range(n):
            lo, hi = own[r]
            mid = (lo + hi) // 2
            keep, give = ((lo, mid), (mid, hi)) if r & d == 0 else ((mid, hi), (lo, mid))
            msgs.append((r, r ^ d, *give, True))
            new.append(keep)
        rs.append(msgs)
        history.append((d, own))
        own = new
        d *= 2
    ag = []
    for d, before in reversed(history):
        ag.append([(r, r ^ d, *own[r], False) for r in range(n)])
        own = before
    return rs + ag


def ring(ranks, lo, hi):
    n, c = len(ranks), (hi - lo) // len(ranks)
    seg = lambda k: (lo + (k % n) * c, lo + (k % n + 1) * c)
    rs = [[(ranks[i], ranks[(i + 1) % n], *seg(i - j), True) for i in range(n)]
          for j in range(1, n)]
    ag = [[(ranks[i], ranks[(i + 1) % n], *seg(i - j + 1), False) for i in range(n)]
          for j in range(1, n)]
    return rs, ag


ALGOS = {
    "naive": naive,
    "tree": tree,
    "halving-doubling": halving_doubling,
    "ring": lambda n, length: sum(ring(list(range(n)), 0, length), []),
}
rng = np.random.default_rng(0)

print("1) Every algorithm gives every worker the exact sum (integer-valued data)")
for n in (4, 16, 64, 256):
    length = 4 * n
    data = rng.integers(-1000, 1000, size=(n, length)).astype(float)
    truth = data.sum(axis=0)
    line = []
    for name, algo in ALGOS.items():
        bufs = data.copy()
        run(bufs, algo(n, length))
        line.append(f"{name} {int(np.abs(bufs - truth).max())}")
    print(f"N={n:3d}: max |error| " + ", ".join(line))

print()
print("2) With real-valued data the ring adds in a different order")
n, length = 16, 64
data = rng.normal(size=(n, length))
bufs = data.copy()
run(bufs, ALGOS["ring"](n, length))
print(f"ring vs numpy sum: max |diff| = {np.abs(bufs - data.sum(axis=0)).max():.1e}")
print(f"all 16 workers hold bit-identical results: {bool((bufs == bufs[0]).all())}")

print()
print("3) Data each worker sends, as a multiple of the message size S (N = 64)")
n, length = 64, 256
for name, algo in ALGOS.items():
    rounds = algo(n, length)
    sent = run(rng.normal(size=(n, length)), rounds)
    print(f"{name:17s} rounds {len(rounds):4d}   max per worker {sent.max():6.3f}   "
          f"min per worker {sent.min():6.3f}")
print(f"ring formula 2(N-1)/N = {2 * 63 / 64:.3f}")

print()
print("4) Simulated time under the alpha-beta model (alpha 10 us, 12.5 GB/s)")
sizes = [("4 KB", 4e3), ("1 MB", 1e6), ("256 MB", 256e6)]
print("   N  size     " + "".join(f"{name:>18s}" for name in ALGOS))
for n in (8, 64, 256):
    length = 4 * n
    plans = {name: algo(n, length) for name, algo in ALGOS.items()}
    for label, size in sizes:
        cells = "".join(f"{sim_time(p, length, size) * 1e3:15.3f} ms" for p in plans.values())
        print(f"{n:4d}  {label:7s}{cells}")


def ring_formula(n, size):
    return 2 * (n - 1) * ALPHA + 2 * (n - 1) / n * size / BW


def tree_formula(n, size):
    return 2 * np.log2(n) * (ALPHA + size / BW)


n = 64
print(f"check N=64, S=256 MB: ring formula {ring_formula(n, 256e6) * 1e3:.3f} ms, "
      f"tree formula {tree_formula(n, 256e6) * 1e3:.3f} ms")
cross = (2 * (n - 1) - 2 * np.log2(n)) * ALPHA * BW / (2 * np.log2(n) - 2 * (n - 1) / n)
print(f"ring beats the binomial tree at N=64 once S > {cross / 1e3:.0f} KB")
t = ring_formula(n, 256e6)
algbw = 256e6 / t
print(f"ring, N=64, S=256 MB: algbw {algbw / 1e9:.2f} GB/s, "
      f"busbw = algbw x 2(N-1)/N = {algbw * 2 * 63 / 64 / 1e9:.2f} GB/s (link 12.5)")

print()
print("5) Two-level (hierarchical) all-reduce: 4 nodes x 8 GPUs")
G, M = 4, 8
n, length, size = G * M, 4 * G * M, 256e6
FAST, SLOW = (2e-6, 150e9), (10e-6, 12.5e9)
link = lambda s, d: FAST if s // M == d // M else SLOW
flat = ALGOS["ring"](n, length)
c = length // M
intra = [ring(list(range(g * M, g * M + M)), 0, length) for g in range(G)]
inter = [sum(ring([g * M + m for g in range(G)], m * c, m * c + c), []) for m in range(M)]
phase1 = [sum((intra[g][0][j] for g in range(G)), []) for j in range(M - 1)]
phase2 = [sum((inter[m][j] for m in range(M)), []) for j in range(2 * (G - 1))]
phase3 = [sum((intra[g][1][j] for g in range(G)), []) for j in range(M - 1)]
twolevel = phase1 + phase2 + phase3
data = rng.integers(-1000, 1000, size=(n, length)).astype(float)
two_formula = (2 * (M - 1) * FAST[0] + 2 * (M - 1) / M * size / FAST[1]
               + 2 * (G - 1) * SLOW[0] + 2 * (G - 1) / G * size / M / SLOW[1])
for name, plan in (("flat ring", flat), ("two-level", twolevel)):
    bufs = data.copy()
    run(bufs, plan)
    err = int(np.abs(bufs - data.sum(axis=0)).max())
    slow = sum(any(s // M != d // M for s, d, *_ in r) for r in plan)
    print(f"{name:9s}: rounds {len(plan):3d}, max |error| {err}, time "
          f"{sim_time(plan, length, size, link) * 1e3:7.2f} ms, "
          f"rounds on slow links {slow}")
print(f"two-level formula: {two_formula * 1e3:.2f} ms")
