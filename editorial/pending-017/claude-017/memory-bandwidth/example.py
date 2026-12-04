import math

# Peak figures printed in NVIDIA's A100 whitepaper (dense, no sparsity).
PEAK_FP16_TC = 312e12     # FLOP/s, FP16 Tensor Core
PEAK_FP32 = 19.5e12       # FLOP/s, FP32 without Tensor Cores
BW = 1555e9               # bytes/s, HBM2


def attainable(intensity, peak, bw=BW):
    return min(peak, bw * intensity)


# 1. Theoretical bandwidth from clock, bus width and double data rate.
print(f"A100 HBM2: 1215 MHz x 5120 bits / 8 x 2 = {1215e6*5120/8*2/1e9:.1f} GB/s")
print(f"Ridge point, FP16 Tensor Core: {PEAK_FP16_TC/BW:.1f} FLOP/byte")
print(f"Ridge point, FP32:             {PEAK_FP32/BW:.1f} FLOP/byte")

# 2. Arithmetic intensity of common operations in fp16 (2 bytes per value).
b = 2


def matmul(m, k, n):
    return 2 * m * k * n, b * (m * k + k * n + m * n)


ops = {
    "add two vectors": (1, 3 * b),                 # per element: 2 reads, 1 write
    "ReLU": (1, 2 * b),
    "matrix-vector 4096": matmul(4096, 4096, 1),
    "matmul 64^3": matmul(64, 64, 64),
    "matmul 512^3": matmul(512, 512, 512),
    "matmul 4096^3": matmul(4096, 4096, 4096),
}
print("\noperation             FLOP/byte  attainable TFLOP/s  bound")
for name, (flops, nbytes) in ops.items():
    i = flops / nbytes
    perf = attainable(i, PEAK_FP16_TC)
    bound = "compute" if i >= PEAK_FP16_TC / BW else "memory"
    print(f"{name:20s} {i:10.2f} {perf/1e12:12.1f}        {bound}")

# 3. Fusing three elementwise ops: one HBM round trip instead of three.
n = 2 ** 28                       # elements
unfused = 3 * 2 * n * b           # each op reads and writes the whole tensor
fused = 2 * n * b
print(f"\n3 elementwise ops on {n} fp16 values: unfused {unfused/BW*1e3:.2f} ms, "
      f"fused {fused/BW*1e3:.2f} ms (bandwidth bound)")

# 4. Attention for one head, forward pass, values moved to/from HBM.
N, d = 1024, 64
flops_attn = 4 * N * N * d
std = 4 * N * d + 4 * N * N       # Algorithm 0: Q,K,V,O plus S and P written and read
M = 49152                         # on-chip values available (about 96 KB in fp16)
Bc = M // (4 * d)
Tc = math.ceil(N / Bc)
flash = 2 * N * d + Tc * 3 * N * d  # K,V once; Q read, O read and written per K/V block
print(f"\nattention N={N}, d={d}: standard {std*b/1e6:.2f} MB, "
      f"FLOP/byte {flops_attn/(std*b):.1f}")
print(f"tiled (block {Bc}, {Tc} passes): {flash*b/1e6:.2f} MB, "
      f"FLOP/byte {flops_attn/(flash*b):.1f}, {std/flash:.1f}x less traffic")

# 5. LLM decoding vs prefill (OPT-13B shape: 40 layers, width 5120, fp16).
psi, L, h = 13e9, 40, 5120
kv_token = 2 * L * h * b          # bytes of keys and values per cached token
ctx = 1024                        # tokens already in each sequence's cache
print("\ndecode step, context 1024")
print("batch  FLOP/byte  time bound (ms)  limited by")
for B in (1, 8, 64, 256):
    flops = B * (2 * psi + 4 * L * h * ctx)
    nbytes = b * psi + B * kv_token * ctx
    t_mem, t_cmp = nbytes / BW, flops / PEAK_FP16_TC
    print(f"{B:5d} {flops/nbytes:10.1f} {max(t_mem, t_cmp)*1e3:12.2f}      "
          f"{'memory' if t_mem > t_cmp else 'compute'}")
print(f"cap as batch grows: {(2*psi + 4*L*h*ctx)/(kv_token*ctx):.1f} FLOP/byte")
print(f"batch 1: at most {BW/(b*psi):.0f} tokens/s from weight reads alone")
T = 1024
flops = 2 * psi * T
nbytes = b * psi + kv_token * T
print(f"prefill of {T} tokens: {flops/nbytes:.0f} FLOP/byte -> "
      f"{'compute' if flops/nbytes > PEAK_FP16_TC/BW else 'memory'} bound")
