# gpu-memory — fact sheet (batch 017)

## Scope

**This article answers:** what the levels of GPU memory are (registers, shared memory / L1, L2, device memory in HBM) and how they differ in size, scope and speed, with capacities quoted from one named product (NVIDIA A100) and the CUDA programming guide; what fills GPU memory during training (weights, gradients, optimizer state, activations, temporary buffers, fragmentation) and during inference (weights, KV cache); what mixed precision changes (activations halve, model states do not shrink under Adam); what activation checkpointing trades (one extra forward pass for far fewer stored activations); and the usual causes of out-of-memory errors.

**Neighbouring topics (catalogue IDs):**
- `memory-bandwidth` (sibling 017, written in the same pair): the speed side — roofline, arithmetic intensity, memory-bound vs compute-bound. This article only mentions bandwidth where it explains the hierarchy.
- Published and linkable: `gpu-computing` (tiles, workgroups, barriers in WebGPU), `kv-cache`, `flash-attention`, `mixed-precision`, `activation-checkpointing`, `adam`, `floating-point`, `backpropagation`, `transformer`, `data-parallelism`, `distributed-training`, `grouped-query-attention`, `multiquery-attention`.
- Unpublished (inline code): `zero-optimization` (sibling 017, sharding model states across GPUs), `fsdp`, `gpu-kernels`, `operator-fusion`, `model-serving`, `batch-inference`, `dynamic-batching`, `quantization`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `nvidia-cuda-programming-guide-12-4-scoped-017` | CUDA C++ Programming Guide, archived release 12.4.0 HTML (docs.nvidia.com/cuda/archive/12.4.0/), fetched with curl and converted to text. Read §1.1, §2.2 (thread-block limit paragraph), §2.3 Memory Hierarchy, §2.4 Heterogeneous Programming, §3.2.2 opening, §3.2.3 opening and §3.2.3.1, §3.2.4 opening and the prose around the two matrix-multiplication samples (code skimmed), §5.1, §5.2.3 (register and latency paragraphs), §5.3, §5.3.1, §5.3.2 (global, local, shared, constant, texture memory), §16.7.1–16.7.3 (compute capability 8.x), §16.8.1–16.8.3 (9.0), and Table 21 rows on registers and shared memory. Figures were not seen (HTML text only). |
| `nvidia-a100-whitepaper-2020-scoped-017` | NVIDIA A100 Tensor Core GPU Architecture whitepaper V1.0 (© 2020), 82 pp., pdftotext. Read the table of contents, pp. 14–17 (key features: SM, "40 GB HBM2 and 40 MB L2 Cache", Table 1 performance specs), p. 33 (combined L1/shared memory), pp. 34–37 (HBM2 DRAM subsystem, ECC, L2 cache, Table 4 comparison of P100/V100/A100). Not read: MIG, NVLink, sparsity, CUDA sections, appendix. Only the 40 GB SXM4 A100 described in this document is quoted. |
| `rajbhandari-zero-2020-scoped-017` | (row copied unchanged from the sibling `zero-optimization` folder.) For this article I re-downloaded arXiv:1910.02054v3 and read §3 (pp. 7–8: model states, mixed-precision Adam, residual memory) and footnote 3 on p. 8 (activation formula). |
| `training-sublinear-memory-2016-v1` | (existing row in sources.ts, reused unchanged.) arXiv:1604.06174v1 read via pdftotext: abstract, §1, §2, §3 (in-place operation, memory sharing, liveness heuristic), §4.1 (Alg. 1, Alg. 2), §4.2, §4.3 (Eq. 1 and the √n argument), opening of §4.4. Not read: §5 experiments and the supplementary material; the 48G→7G and 30% figures are from the abstract. |
| `mixed-precision-training-2018-v3` | (existing row, reused unchanged.) arXiv:1710.03740v3: abstract, §1, §2, §3.1 (FP32 master copy and the memory paragraph), opening of §3.2. Not read: rest of §3.2–3.3, §4 experiments. |
| `context-pagedattention-v1` | (existing row, reused unchanged.) arXiv:2309.06180v1 read via pdftotext: abstract, Fig. 1 and Fig. 2 captions and labels, §1, §2.1–2.3, §3 and §3.1, the start of §4.1. Not read: the rest of §4, §5–§9. |

Not read: H100 whitepaper (the H100 shared-memory size quoted comes from the CUDA guide §16.8, not from a whitepaper), PyTorch caching-allocator documentation, CUDA Best Practices Guide (used only in `memory-bandwidth`).

## Key claims

1. A GPU devotes more transistors to data processing than to caching and flow control, and hides memory latency with computation across many threads instead of relying on large caches. [cuda-pg §1.1]
2. CUDA exposes several memory spaces: each thread has private local memory; each thread block has shared memory visible to its threads with the block's lifetime; all threads share global memory; constant and texture memory are read-only spaces; global, constant and texture memory persist across kernel launches. [cuda-pg §2.3]
3. Host and device keep separate DRAM memories (host memory, device memory); the program allocates device memory and copies data between them through the runtime. [cuda-pg §2.4, §3.2.2]
4. Shared memory is on-chip and has much higher bandwidth and much lower latency than local or global memory; it acts as a user-managed cache (scratchpad). [cuda-pg §3.2.4, §5.3, §5.3.2]
5. In the guide's tiled matrix multiplication, staging tiles in shared memory means A is read only B.width/block_size times from global memory instead of B.width times. [cuda-pg §3.2.4]
6. On compute capability 7.x, 8.x and 9.0, L1 cache and shared memory are the same on-chip memory, split per kernel; for 8.0 the unified size is 192 KB per SM with shared memory settable up to 164 KB (163 KB per block); for 9.0 (H100) it is 256 KB with up to 228 KB shared (227 KB per block). [cuda-pg §5.3, §16.7.1, §16.7.3, §16.8.1, §16.8.3]
7. The register file holds 64 K 32-bit registers per SM, at most 255 per thread; registers are a shared budget, so using 65 instead of 64 registers per thread can halve the number of resident 512-thread blocks (the guide's compute-capability 6.x example). [cuda-pg Table 21, §5.2.3]
8. Local memory lives in device memory, so register spills and large per-thread arrays get global-memory latency and bandwidth (cached in L2 from 5.x on). [cuda-pg §5.3.2 Local Memory]
9. Off-chip operands cost typically hundreds of clock cycles of latency; arithmetic latency is typically about 4 cycles on 7.x. [cuda-pg §5.2.3]
10. Global memory is accessed in naturally aligned 32-, 64- or 128-byte transactions; the more scattered a warp's addresses, the lower the throughput, e.g. a 32-byte transaction per 4-byte access divides throughput by 8. [cuda-pg §5.3.2 Global Memory]
11. The A100 (SXM4) has 108 SMs; 40 GB of HBM2 in five active stacks at 1555 GB/s; a 40 MB L2 cache (6.7× V100) shared by all SMs; 192 KB of combined L1/shared memory per SM; a 256 KB register file per SM, 27,648 KB per GPU. [a100 pp. 15–16, 33, 34–37 incl. Table 4]
12. In the A100, global and local memory reside in HBM2 (device memory); the L2 caches reads and writes to HBM2; HBM2, L2, L1 and register files are ECC-protected. [a100 pp. 34–35]
13. ZeRO splits training memory into model states (optimizer states, gradients, parameters) and residual states (activations, temporary buffers, fragmented memory). [zero §3]
14. Mixed-precision training with Adam keeps fp16 parameters (2Ψ bytes) and gradients (2Ψ) plus fp32 parameter copy, momentum and variance (4Ψ each): 16Ψ bytes; a 1.5B-parameter GPT-2 needs at least 24 GB for this versus 3 GB for its fp16 weights alone. [zero §3.1]
15. Derived (simple arithmetic on the same accounting, not stated in a source): pure fp32 Adam stores 4Ψ weights, 4Ψ gradients and 8Ψ moments, also 16Ψ; so under Adam, mixed precision does not shrink model states. Consistent with Micikevicius et al., who note the extra FP32 copy increases weight memory by 50% versus single precision. [mp §3.1; arithmetic in example.py]
16. Micikevicius et al. store weights, activations and gradients in FP16; since training memory is dominated by activations, which are stored in half precision, overall memory is roughly halved. [mp abstract, §3.1]
17. GPT-2 1.5B at sequence length 1K and batch 32 needs about 60 GB of activations; total activations are about 12 × hidden × batch × sequence × layers (values; ×2 bytes in fp16). Activation checkpointing cuts this to about 8 GB at about 33% recomputation. [zero §3.2, footnote 3]
18. Temporary buffers: fusing gradients into one flattened fp32 buffer for 1.5B parameters needs 6 GB. [zero §3.2]
19. Fragmentation: a request fails if no contiguous region is large enough even when total free memory suffices; ZeRO's authors saw out-of-memory with over 30% of memory still free in extreme cases. [zero §3.2]
20. Chen et al. reduce memory with in-place operations and memory sharing between results whose lifetimes do not overlap, found by a liveness analysis of the computation graph. [chen §3]
21. Gradient (activation) checkpointing: keep only segment outputs, drop intermediate results, recompute each segment during backpropagation; with n layers in k segments memory is O(n/k) + O(k), minimized at k = √n for O(√n), at the cost of one extra forward pass; backward costs nearly twice the forward, so the slowdown is small. [chen §4.1, §4.3]
22. Chen et al. report a 1,000-layer residual network going from 48 GB to 7 GB with 30% more running time; in the extreme, O(log n) memory with O(n log n) extra forward computation. [chen abstract]
23. LLM inference: weights persist for the whole serving run; KV cache memory is allocated per request; activations are small and ephemeral. For a 13B model on an A100 40GB, parameters take 26 GB (65%) and the KV cache over 30%. [paged Fig. 1 caption and labels, §1]
24. KV cache per token for OPT-13B: 2 (key and value) × 5120 (hidden) × 40 (layers) × 2 bytes = 800 KB; up to 2048 tokens per request gives up to 1.6 GB per request. [paged §3]
25. Existing serving systems that pre-allocate each request's maximum length waste memory in three ways: reserved slots, internal fragmentation, external fragmentation; only 20.4%–38.2% of KV cache memory held actual token states in their profiling. PagedAttention stores the cache in fixed-size blocks allocated on demand. [paged §1, §3.1, Fig. 2]
26. From A100 to H100 the FLOPS grew more than 2× while GPU memory stayed at 80 GB maximum, which the PagedAttention authors read as memory becoming a growing bottleneck. [paged §3]
27. History: CUDA was introduced by NVIDIA in November 2006; Chen et al.'s checkpointing paper is from April 2016; Micikevicius et al. is ICLR 2018; ZeRO arXiv v1 is from October 2019; the A100 whitepaper is from 2020; PagedAttention (SOSP 2023) from September 2023. [cuda-pg §1.2; arXiv headers; a100 copyright line; paged p. 1]

## Equations

$$M_{\text{states}}=(2+2+12)\,\Psi=16\,\Psi\ \text{bytes}$$
Ψ parameters; 2 bytes fp16 weights, 2 bytes fp16 gradients, 12 bytes fp32 copy + Adam momentum + variance (ZeRO's accounting).

$$A\approx 12\,h\,b\,s\,L\ \text{values}$$
h hidden width, b batch, s sequence length, L layers; multiply by bytes per value (2 for fp16). ZeRO footnote 3.

$$A_{\text{ckpt}}\approx (L+12)\,h\,b\,s\ \text{values}$$
Our simple layer-checkpointing model: keep each layer's input (h·b·s values per layer) and rebuild one layer's internals (12·h·b·s) at a time. This is the article's own model, not a source formula; ZeRO reports about 8 GB for its own setup.

$$\text{cost}(k)=O\!\left(\frac{n}{k}\right)+O(k),\qquad k=\sqrt{n}\Rightarrow O(\sqrt{n})$$
Chen et al. Eq. 1.

$$\text{KV bytes per token}=2\cdot L\cdot h\cdot \text{bytes}$$
PagedAttention §3 (full multi-head attention; models with fewer KV heads store less, see `grouped-query-attention`).

## Worked example (example.py, numpy only, about 0.1 s)

Prints (all synthetic or calculated):
- 1.5B GPT-2-like model (48 layers, width 1600, batch 32 × 1024), Adam:
  - fp32: weights 6.0, grads 6.0, optimizer 12.0 → model states 24.0 GB; activations 120.8 GB, with layer checkpointing 12.58 GB.
  - mixed fp16/fp32: weights 3.0, grads 3.0, optimizer 18.0 → 24.0 GB; activations 60.4 GB (paper: about 60 GB), with layer checkpointing 6.29 GB (paper: about 8 GB with its own scheme).
  - fp16 weights alone 3.0 GB; fused fp32 gradient buffer 6.0 GB.
  - checkpointing overhead: 33% more work per step (one extra forward, backward = 2× forward).
- Fragmentation toy: 40 of 100 units free, a 20-unit request fails (False).
- KV cache: 819200 bytes = 800 KiB per token; 1.68 GB for 2048 tokens (the paper rounds to 1.6 GB); 13B weights 26 GB of 40 GB (65%), 14 GB left, 8 full-length requests fit.
- Synthetic lengths [513, 389, 316, 176, 198, 43, 63, 29]: reserving 2048 slots each → 10.5% of reserved slots used; 16-token blocks → 97.2%.
- A100 totals: register file 27648 KB, L1/shared 20736 KB, L2 40 MB, HBM2 40 GB (1929× the L1/shared total).

Limits: memory formulas ignore framework overheads, allocator caching, CUDA context, attention-score memory and the exact layer structure; the fragmentation and paging parts are toys and do not reproduce the 20.4%–38.2% measurements.

## Exercises (with answers)

1. **Understanding.** Why does a kernel that spills registers get slower? — Spilled values go to local memory, which lives in device memory, so each access pays global-memory latency (hundreds of cycles) and bandwidth instead of register speed (cuda-pg §5.3.2, §5.2.3).
2. **Hand calculation.** A 7B model trained with mixed-precision Adam: model states? And fp16 inference weights? — 16 × 7 = 112 GB of model states; 2 × 7 = 14 GB of weights. Training needs 8× the memory of inference weights before any activations.
3. **Hand calculation (KV).** A model with 32 layers, width 4096, full multi-head attention, fp16: KV cache per token and for 4096 tokens × 8 sequences? — 2·32·4096·2 = 524,288 bytes = 512 KiB per token; × 4096 × 8 = 17.18 GB (16 GiB).
4. **Boundary/counterexample.** A colleague switches from fp32 to mixed precision to fit a larger model and expects the Adam model states to halve. — They do not: 2+2+12 = 16 bytes per parameter versus 4+4+8 = 16. The saving is in activations (and speed). To shrink model states, shard them (`zero-optimization`) or offload them.
5. **Transfer/method choice.** Training OOMs at batch 32; nvidia tools show 25% free memory at the failure. Which explanations fit, and what would you try? — Fragmentation (no contiguous block large enough) or a transient peak (temporary fused buffer, activation spike) that free memory at failure time does not show. Try a smaller micro-batch with `gradient accumulation`, activation checkpointing, freeing or reusing buffers, and allocator settings that reduce fragmentation; check whether the peak is activations (scales with batch × sequence) or model states (does not).

## Chinese terminology

| English | 中文 |
|---|---|
| GPU memory (device memory) | 显存（设备内存） |
| memory hierarchy | 存储层次 |
| register / register file | 寄存器 / 寄存器文件 |
| register spilling | 寄存器溢出 |
| shared memory | 共享内存 |
| L1 cache / L2 cache | L1 缓存 / L2 缓存 |
| streaming multiprocessor (SM) | 流式多处理器（SM） |
| global memory / local memory | 全局内存 / 局部内存 |
| high-bandwidth memory (HBM) | 高带宽内存（HBM） |
| thread block / warp | 线程块 / 线程束（warp） |
| coalescing | 合并访问 |
| model states | 模型状态 |
| optimizer state | 优化器状态 |
| activations | 激活值 |
| temporary buffer | 临时缓冲区 |
| memory fragmentation | 内存碎片 |
| out of memory (OOM) | 显存不足（OOM） |
| mixed precision | 混合精度 |
| FP32 master weights | FP32 主权重 |
| activation checkpointing | 激活检查点 |
| recomputation | 重计算 |
| KV cache | KV 缓存 |
| prefill / decode | 预填充 / 解码 |
| paging, block | 分页、块 |

## Pitfalls for the writer

- The 16Ψ figure is ZeRO's accounting for mixed-precision Adam; other optimizers and precisions differ. Do not say mixed precision halves all memory.
- The A100 numbers are for the 40 GB SXM4 A100 in the 2020 whitepaper. FlashAttention cites "40–80 GB" and "1.5–2.0 TB/s" for A100 variants; do not mix.
- "About 8 GB" with checkpointing is ZeRO's number; the example's 6.29 GB is our simplified model.
- Chen's √n result assumes equal-cost layers; Chen says in general it uses a greedy budgeted plan.
- 800 KB per token is for OPT-13B with full multi-head attention.
- Do not claim specific latency in nanoseconds for shared memory or registers: the sources give only "hundreds of cycles" for off-chip and ~4 cycles for arithmetic on 7.x.
