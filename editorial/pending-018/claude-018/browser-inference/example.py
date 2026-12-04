import math
import numpy as np

# All sizes, speeds and models below are invented for illustration.
MB = 1e6
SHARD = 4 * MB          # weight files split into 4 MB pieces
BANDWIDTH = 2.5 * MB    # 20 Mbit/s network, bytes per second
RTT = 0.05              # seconds per request round trip
PARALLEL = 6            # requests in flight at once
CACHE_READ = 500 * MB   # bytes per second from the browser cache
INIT = 0.3              # seconds to compile the runtime and build the session

print("1) Download size and load time (synthetic models, invented network)")
print(f"{'model':<10}{'params':>8}{'dtype':>6}{'MB':>9}{'shards':>7}{'first s':>9}{'repeat s':>9}")
for name, params in (("small", 3.5e6), ("medium", 25e6), ("large", 350e6)):
    for dtype, bits in (("fp32", 32), ("fp16", 16), ("int8", 8)):
        size = params * bits / 8
        shards = math.ceil(size / SHARD)
        first = size / BANDWIDTH + math.ceil(shards / PARALLEL) * RTT + INIT
        repeat = size / CACHE_READ + INIT
        print(f"{name:<10}{params / 1e6:>7.1f}M{dtype:>6}{size / MB:>9.1f}{shards:>7d}{first:>9.2f}{repeat:>9.2f}")

print()
print("2) Hard limits quoted in the sources")
ARRAYBUFFER_CHROME = 0x7FE00000
PROTOBUF = 2 * 1024**3
WASM32 = 2**32
STORAGE_BINDING = 134217728
MAX_BUFFER = 268435456
params = 1.1e9
for dtype, bits in (("fp32", 32), ("fp16", 16), ("int8", 8)):
    size = params * bits / 8
    print(f"1.1B params {dtype}: {size / 1e9:.2f} GB  "
          f"under 4 GiB wasm32: {size < WASM32}  "
          f"single protobuf ok: {size < PROTOBUF}  "
          f"one ArrayBuffer in Chrome: {size < ARRAYBUFFER_CHROME}")
emb = 32000 * 2048 * 4
print(f"fp32 embedding 32000x2048: {emb / 2**20:.1f} MiB; "
      f"fits default maxBufferSize (256 MiB): {emb <= MAX_BUFFER}; "
      f"fits default maxStorageBufferBindingSize (128 MiB): {emb <= STORAGE_BINDING}")

print()
print("3) float32 vs float16 numerics")
eps = 1e-8
print(f"eps=1e-8 stored as float16: {float(np.float16(eps))}")
with np.errstate(divide="ignore"):
    print(f"log(0 + eps): float32 {np.log(np.float32(0) + np.float32(eps)):.3f}, "
          f"float16 {np.log(np.float16(0) + np.float16(eps))}")
acc16 = np.float16(0)
for _ in range(4096):
    acc16 = np.float16(acc16 + np.float16(1))
print(f"adding 1.0 4096 times: float16 total {float(acc16):.0f}, float32 total {float(np.float32(4096)):.0f}")
logits = np.array([12.0, 3.0, -1.0])
with np.errstate(over="ignore", invalid="ignore"):
    e16 = np.exp(logits.astype(np.float16))
    naive = e16 / e16.sum()
    shifted = np.exp((logits - logits.max()).astype(np.float16))
    stable = shifted / shifted.sum()
print(f"float16 max = {float(np.finfo(np.float16).max):.0f}; exp(12) = {math.exp(12):.0f}")
print("naive float16 softmax:", ", ".join(f"{float(v):.6f}" for v in naive))
print("max-subtracted float16 softmax:", ", ".join(f"{float(v):.6f}" for v in stable))

rng = np.random.default_rng(0)
d_in, d_hidden, d_out, n = 256, 256, 10, 2000
W1 = rng.normal(0, 1 / math.sqrt(d_in), (d_in, d_hidden))
W2 = rng.normal(0, 1 / math.sqrt(d_hidden), (d_hidden, d_out))
X = rng.normal(0, 1, (n, d_in))


def mlp_ref(x):
    return np.maximum(x @ W1, 0) @ W2


def matmul_fp16_accumulate(a, w):
    a16, w16 = a.astype(np.float16), w.astype(np.float16)
    acc = np.zeros((a.shape[0], w.shape[1]), dtype=np.float16)
    for k in range(a.shape[1]):
        acc = (acc + a16[:, k:k + 1] * w16[k:k + 1, :]).astype(np.float16)
    return acc.astype(np.float64)


def matmul_fp16_storage(a, w):
    a16 = a.astype(np.float16).astype(np.float32)
    w16 = w.astype(np.float16).astype(np.float32)
    return (a16 @ w16).astype(np.float64)


ref = mlp_ref(X)
for label, mm in (("fp16 storage, fp32 accumulate", matmul_fp16_storage),
                  ("fp16 storage, fp16 accumulate", matmul_fp16_accumulate)):
    out = mm(np.maximum(mm(X, W1), 0), W2)
    rel = np.linalg.norm(out - ref) / np.linalg.norm(ref)
    agree = np.mean(out.argmax(1) == ref.argmax(1))
    print(f"{label}: relative logit error {100 * rel:.3f}%, top-1 agreement {100 * agree:.2f}%")

print()
print("4) WebAssembly thread count rule (ONNX Runtime Web default)")
for cores in (2, 4, 8, 16):
    for isolated in (False, True):
        threads = min(cores // 2, 4) if isolated else 1
        print(f"hardwareConcurrency={cores:>2} crossOriginIsolated={str(isolated):<5} -> threads {threads}")
