import numpy as np

# Synthetic teaching model of a GPU kernel. Nothing here runs on a GPU:
# we count memory traffic and resources the way the CUDA guides describe them.

# Part 1: tiled matrix multiply with simulated shared-memory tiles.
rng = np.random.default_rng(0)
M = N = K = 64
A = rng.integers(-3, 4, size=(M, K)).astype(np.float32)
B = rng.integers(-3, 4, size=(K, N)).astype(np.float32)
reference = A @ B


def naive_matmul(A, B):
    # One thread per output element; each thread reads a row of A and a
    # column of B straight from global memory.
    C = np.zeros((A.shape[0], B.shape[1]), dtype=np.float32)
    loads = 0
    for i in range(A.shape[0]):
        for j in range(B.shape[1]):
            C[i, j] = A[i, :] @ B[:, j]
            loads += 2 * A.shape[1]
    return C, loads


def tiled_matmul(A, B, T):
    # One thread block per T x T output tile. For each step along K the block
    # copies one T x T tile of A and one of B into shared memory (one element
    # per thread), then every thread reuses them T times from shared memory.
    C = np.zeros((A.shape[0], B.shape[1]), dtype=np.float32)
    loads = 0
    for bi in range(A.shape[0] // T):
        for bj in range(B.shape[1] // T):
            acc = np.zeros((T, T), dtype=np.float32)
            for kt in range(A.shape[1] // T):
                a_tile = A[bi * T:(bi + 1) * T, kt * T:(kt + 1) * T].copy()
                b_tile = B[kt * T:(kt + 1) * T, bj * T:(bj + 1) * T].copy()
                loads += a_tile.size + b_tile.size
                acc += a_tile @ b_tile
            C[bi * T:(bi + 1) * T, bj * T:(bj + 1) * T] = acc
    return C, loads


print(f"1) Matrix multiply C = A B with M = N = K = {M} (float32, small integers)")
C, naive_loads = naive_matmul(A, B)
flops = 2 * M * N * K
print(f"   naive: global loads {naive_loads:7d}, exact match {np.array_equal(C, reference)}, "
      f"FLOPs per load {flops / naive_loads:.0f}")
for T in [8, 16, 32]:
    C, loads = tiled_matmul(A, B, T)
    print(f"   tile {T:2d}: global loads {loads:7d}, exact match {np.array_equal(C, reference)}, "
          f"FLOPs per load {flops / loads:.0f}, {T * T:4d} threads/block, "
          f"shared memory {2 * T * T * 4:5d} bytes/block")
print(f"   tile 64 would need {64 * 64} threads per block: over the 1024-thread limit")

# Part 2: coalescing. A warp of 32 threads each loads one 4-byte word; the
# hardware fetches every 32-byte segment that any thread touches.


def segments(word_index):
    return len(set((4 * word_index) // 32))


print("\n2) One warp loading 4-byte words: 32-byte segments fetched")
lanes = np.arange(32)
patterns = [("adjacent words, aligned", lanes),
            ("adjacent words, shifted by 1", lanes + 1),
            ("stride 2", 2 * lanes),
            ("stride 32", 32 * lanes),
            ("all threads same word", np.zeros(32, dtype=int))]
for name, idx in patterns:
    s = segments(idx)
    useful = 4 * len(set(idx))
    print(f"   {name:29s} {s:2d} segments, {useful:3d} useful of {32 * s:4d} bytes "
          f"({100 * useful / (32 * s):5.1f}%)")

# Part 3: occupancy from per-block resources against per-SM limits.
# Register use is rounded up to 256 registers per warp. Other allocation
# rules of the official calculator are left out of this simple model.
LIMITS = {
    "6.0": dict(warps=64, blocks=32, regs=65536, smem=65536),
    "7.0": dict(warps=64, blocks=32, regs=65536, smem=98304),
    "8.0": dict(warps=64, blocks=32, regs=65536, smem=167936),
}


def occupancy(cc, threads, regs_per_thread, smem_per_block):
    lim = LIMITS[cc]
    warps = -(-threads // 32)
    regs_per_warp = -(-regs_per_thread * 32 // 256) * 256
    by = {"warps": lim["warps"] // warps,
          "blocks": lim["blocks"],
          "registers": lim["regs"] // (warps * regs_per_warp)}
    if smem_per_block:
        by["shared memory"] = lim["smem"] // smem_per_block
    blocks = min(by.values())
    binding = [k for k, v in by.items() if v == blocks]
    return blocks, blocks * warps, blocks * warps / lim["warps"], binding


print("\n3) Occupancy (resident warps / maximum warps per SM)")
cases = [("6.0", 512, 64, 0), ("6.0", 512, 65, 0),
         ("7.0", 128, 37, 0), ("7.0", 320, 37, 0),
         ("8.0", 256, 32, 2048), ("8.0", 256, 64, 2048),
         ("8.0", 256, 32, 49152), ("8.0", 1024, 32, 8192)]
print("   cc   threads regs smem(B)  blocks warps occupancy  limited by")
for cc, threads, regs, smem in cases:
    blocks, warps, occ, binding = occupancy(cc, threads, regs, smem)
    print(f"   {cc:4s} {threads:7d} {regs:4d} {smem:7d} {blocks:7d} {warps:5d} "
          f"{100 * occ:8.1f}%  {', '.join(binding)}")
