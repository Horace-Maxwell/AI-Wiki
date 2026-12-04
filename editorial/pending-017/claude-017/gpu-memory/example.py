import numpy as np

GB = 1e9  # decimal gigabytes, as in the ZeRO paper and NVIDIA specs

# 1. Where training memory goes: a GPT-2-like model (1.5B parameters).
psi = 1.5e9                     # parameters
layers, hidden = 48, 1600       # transformer depth and width
seq, batch = 1024, 32           # tokens per sample, samples per step


def model_states(psi, mixed):
    # bytes per parameter: weights, gradients, Adam (copy, momentum, variance)
    if mixed:
        return {"weights": 2 * psi, "grads": 2 * psi, "optimizer": 12 * psi}
    return {"weights": 4 * psi, "grads": 4 * psi, "optimizer": 8 * psi}


def activations(bytes_per_value, checkpoint):
    per_layer = batch * seq * hidden          # values in one layer's input
    if not checkpoint:
        return 12 * per_layer * layers * bytes_per_value
    # keep every layer's input, rebuild one layer's internals at a time
    return (layers + 12) * per_layer * bytes_per_value


print("Training memory, 1.5B-parameter GPT-2-like model, Adam, batch 32 x 1024")
for name, mixed, width in [("fp32", False, 4), ("mixed fp16/fp32", True, 2)]:
    states = model_states(psi, mixed)
    act = activations(width, checkpoint=False)
    act_ckpt = activations(width, checkpoint=True)
    total = sum(states.values())
    print(f"  {name:16s} weights {states['weights']/GB:5.1f}  grads {states['grads']/GB:5.1f}"
          f"  optimizer {states['optimizer']/GB:5.1f}  -> model states {total/GB:5.1f} GB")
    print(f"  {'':16s} activations {act/GB:6.1f} GB, with layer checkpointing {act_ckpt/GB:5.2f} GB")
print(f"  fp16 weights alone: {2*psi/GB:.1f} GB; fused fp32 gradient buffer: {4*psi/GB:.1f} GB")
# recomputation: one extra forward pass, with backward taken as twice the forward
fwd, bwd = 1.0, 2.0
print(f"  checkpointing compute overhead: {fwd/(fwd+bwd):.0%} more work per step")

# 2. Fragmentation: total free memory is enough, but no single gap is.
heap = np.zeros(100, dtype=int)  # 100 equal memory units, 0 = free


def alloc(size, tag):
    run = 0
    for i in range(heap.size):
        run = run + 1 if heap[i] == 0 else 0
        if run == size:
            heap[i - size + 1:i + 1] = tag
            return True
    return False


for tag in range(1, 11):
    alloc(10, tag)              # ten blocks of 10 units fill the heap
for tag in (2, 4, 6, 8):
    heap[heap == tag] = 0       # free every other block
free = int((heap == 0).sum())
ok = alloc(20, 99)
print(f"\nFragmentation toy: {free} of 100 units free, request of 20 succeeds: {ok}")

# 3. Inference: KV cache size (OPT-13B shape, fp16).
kv_layers, kv_hidden, fp16 = 40, 5120, 2
per_token = 2 * kv_hidden * kv_layers * fp16
print(f"\nKV cache per token: {per_token} bytes = {per_token/1024:.0f} KiB")
print(f"KV cache for 2048 tokens: {per_token*2048/GB:.2f} GB")
weights13 = 13e9 * fp16
hbm = 40 * GB
left = hbm - weights13
print(f"13B weights in fp16: {weights13/GB:.0f} GB of 40 GB ({weights13/hbm:.0%}); "
      f"left for cache: {left/GB:.0f} GB")
print(f"full-length (2048-token) requests that fit: {int(left // (per_token*2048))}")

# 4. Reserving max length vs allocating 16-token blocks (synthetic lengths).
rng = np.random.default_rng(0)
lengths = rng.integers(20, 600, size=8)  # actual tokens per request
reserved = 2048 * lengths.size
blocks = int(np.ceil(lengths / 16).sum()) * 16
print(f"\nSynthetic requests, lengths {lengths.tolist()}")
print(f"  reserve 2048 slots each: {lengths.sum()/reserved:.1%} of reserved slots hold tokens")
print(f"  16-token blocks on demand: {lengths.sum()/blocks:.1%} of allocated slots hold tokens")

# 5. A100 hierarchy totals from the whitepaper's per-SM figures.
sms = 108
print(f"\nA100: register file {256*sms} KB, L1/shared {192*sms} KB, "
      f"L2 40 MB, HBM2 40 GB ({40e9/(192e3*sms):.0f}x the L1/shared total)")
