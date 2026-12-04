# fsdp — fact sheet (batch 017)

## Scope

**This article answers:** what PyTorch Fully Sharded Data Parallel (FSDP) is (data parallelism in which parameters, gradients and optimizer states are sharded across ranks, and each unit's parameters are gathered on demand); how a model is split into FSDP units and how each unit's parameters are flattened, concatenated, padded and chunked into a FlatParameter (FSDP1) or sharded per parameter on dim 0 (FSDP2, `fully_shard`); the per-unit schedule: all-gather before forward, free after forward, all-gather again before backward, reduce-scatter of gradients after backward, sharded optimizer step; why the result equals ordinary data parallelism; the memory formula (sharded model plus the largest unsharded unit) and the memory/collectives trade-off set by wrapping granularity; communication cost (1.5× DDP for full sharding); backward and forward prefetching, the separate CUDA stream for all-gathers, and the rate limiter; sharding strategies FULL_SHARD, SHARD_GRAD_OP, NO_SHARD, HYBRID_SHARD (and the reshard_after_forward knob); native mixed precision; the limits the paper and docs state (optimizer math on flat shards, shared parameters, gradient clipping needs FSDP's own method, no_sync memory).

**Neighbouring topics (catalogue IDs):**
- `zero-optimization` (sibling, written in the same pair; unpublished, inline code): ZeRO's analysis of model-state memory and the three stages. FSDP is "inspired by" ZeRO stage 3; this article does not repeat ZeRO's memory derivation beyond one line.
- Sibling 017 articles, published on branch batch-017 while this pair was written and therefore linked: `distributed-training`, `data-parallelism` (DDP, bucketing, overlap), `tensor-parallelism` (2D FSDP + TP), `pipeline-parallelism`.
- Later 017 topics (unpublished, inline code): `all-reduce`, `checkpoint-recovery` (sharded state dicts).
- Published and linkable: `adam`, `mixed-precision`, `activation-checkpointing`, `gradient-accumulation`, `gradient-clipping`, `gpu-computing`, `parallel-computing`, `backpropagation`, `transformer`, `multilayer-perceptron`.

## Kind and level

`engineering`, level `advanced`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `zhao-pytorch-fsdp-2023-scoped-017` | Y. Zhao, A. Gu, R. Varma, L. Luo, C.-C. Huang, M. Xu, L. Wright, H. Shojanazeri, M. Ott, S. Shleifer, A. Desmaison, C. Balioglu, P. Damania, B. Nguyen, G. Chauhan, Y. Hao, A. Mathews, S. Li, "PyTorch FSDP: Experiences on Scaling Fully Sharded Data Parallel", PVLDB 16(12): 3848–3860, 2023; arXiv:2304.11277v2 (12 Sep 2023), pdftotext plus page renders of p. 5–6 to check two garbled formulas. Read the whole body: abstract, §1, §2 (2.1 model replication, 2.2 model partitioning, 2.3 model sharding), §3 (3.1 initialization, 3.2.1 full sharding incl. FlatParameter and the peak-memory formula, 3.2.2 hybrid sharding incl. Eq. 1, 3.2.3 autograd, 3.3.1–3.3.4 overlap, backward/forward prefetching, gradient accumulation, 3.4.1–3.4.2 caching allocator and rate limiter), §4 (4.1–4.4 initialization, flat parameters, runtime hooks, native mixed precision), §5 (5.1–5.4 evaluation), §6 related work, §7 (7.1 interoperability, 7.2 limitations), §8. References spot-checked; figure plots read only through captions and text. |
| `pytorch-fsdp-2-8-scoped-017` | PyTorch 2.8 documentation page "FullyShardedDataParallel" (docs.pytorch.org/docs/2.8/fsdp.html; page states "Last Updated On: Jun 11, 2025"), fetched as HTML and read as extracted text. Read: class signature and defaults; introductory notes (inspired by ZeRO stage 3; initialize the optimizer after wrapping; rate limiter note; HYBRID_SHARD note); Limitations list; parameter descriptions for process_group, sharding_strategy, cpu_offload, auto_wrap_policy, backward_prefetch, mixed_precision, forward_prefetch, limit_all_gathers, use_orig_params, device_mesh; methods clip_grad_norm_ and no_sync; classes BackwardPrefetch, ShardingStrategy, MixedPrecision (fields), CPUOffload. Not read: state-dict APIs in detail, optim_state_dict, the FSDP Notes page, tutorials. |
| `pytorch-fully-shard-2-8-scoped-017` | PyTorch 2.8 documentation page "torch.distributed.fsdp.fully_shard" (FSDP2; docs.pytorch.org/docs/2.8/distributed.fsdp.fully_shard.html; "Last Updated On: Jun 16, 2025"), fetched as HTML and read as extracted text: user contract, comparison with FSDP1, the fully_shard signature and the descriptions of mesh, reshard_after_forward, shard_placement_fn, mp_policy, offload_policy, ignored_params. Not read: FSDPModule methods in detail, MixedPrecisionPolicy/OffloadPolicy class pages, the RFC and tutorials. |
| `rajbhandari-zero-2020-scoped-017` (row shared with `zero-optimization`) | Read in full for the sibling article (see that fact sheet). Used here only for: ZeRO stages and the 1.5× communication of parameter partitioning (§5, §7.2.2). |

Not read: Xu et al. (cross-replica sharding / automatic cross-replica sharding of weight update), MiCS, FairScale FSDP, the DDP paper (the row `li-pytorch-ddp-2020-scoped-017` exists in the sibling `data-parallelism` folder but was not read by me and is not cited), PyTorch source code.

## Key claims

1. FSDP shards a model's parameters across data-parallel ranks; it is motivated by DeepSpeed's ZeRO but redesigned to align with PyTorch's components. [zhao §1 p. 1–2; docs-fsdp intro "inspired by ... ZeRO Stage 3"]
2. FSDP breaks a model into units, flattens and shards the parameters of each unit, gathers them on demand before computation and discards them right after, so only one unit needs to be fully materialized at a time. [zhao §1 p. 2, §3 p. 3]
3. DDP keeps a full replica per device and all-reduces gradients, so all parameters, gradients and optimizer states must fit on one GPU; the paper gives models over one billion parameters on a 40 GB GPU as an example where DDP will likely run out of memory. [zhao §2.1 p. 2]
4. FSDP belongs to the approach that communicates parameters on demand and performs the same computation as local training (unlike tensor parallelism, which computes on shards and communicates activations); this requires each unit to fit fully on a GPU. [zhao §2.3 p. 3; §1 p. 1 for tensor parallelism]
5. Workflow (Fig. 1): before a unit's forward, gather the unsharded parameters from peers, compute, then free peer shards; before backward, gather again; after the unit's backward, free peer shards and launch a reduce-scatter so each rank keeps a shard of the gradients. Optimizer states stay sharded throughout. [zhao §3 p. 3–4, Fig. 1]
6. Memory requirement is proportional to the sharded model size plus the size of the largest fully materialized unit; formally the peak parameter memory is O(Σψ_i/F + max ψ_i) for FlatParameters of sizes ψ_i and sharding factor F, while the number of collectives per iteration is O(N). Finer units lower peak memory but may lower throughput. [zhao §3 p. 3, §3.2.1 p. 5]
7. Sharding factor F: F = 1 is full replication (vanilla DP with all-reduce); F = W (world size) is full sharding, each device holding 1/W of the model; 1 < F < W is hybrid sharding. [zhao §3.2 p. 4]
8. Full sharding has the lowest memory but the most communication: 1.5× DDP's communication volume with bandwidth-optimal ring collectives. [zhao §3.2.1 p. 4] (Consistent with ZeRO's 3Ψ vs 2Ψ. [rajbhandari §7.2.2])
9. NCCL all-gather and reduce-scatter are most efficient with even input sizes and large inputs: with about 1B fp32 elements in total, communication time rose rapidly once each all-gather fell below 33M elements. [zhao §3.2.1 p. 4–5, Fig. 2]
10. FlatParameter: a 1D tensor concatenating a unit's flattened parameters, right-padded to be divisible by F, then cut into F equal chunks, one per rank; padding is at most F − 1; e.g. a 4×3 Linear layer (12 weights + 3 biases) on 16 GPUs gives one element per GPU with the last rank holding padding. This layout matches what all-gather and reduce-scatter expect, so no extra copies are needed. [zhao §3.2.1 p. 5, Fig. 3]
11. Hybrid sharding shards within groups and replicates across complementary groups; the gradient reduce-scatter becomes a reduce-scatter within each sharding group followed by an all-reduce within each replication group, which is exact because the global sum can be grouped (Eq. 1). It can keep all-gathers and reduce-scatters inside a host and reduce cross-host traffic, and suits medium-sized models. [zhao §3.2.2 p. 5–6]
12. Autograd integration: original parameters become views into the unsharded FlatParameter; a hook on each FlatParameter's AccumulateGrad launches the reduce-scatter as soon as its gradient is ready; a hook on the forward output inserts the pre-backward all-gather; a queue_callback at the end of backward waits for pending communication. [zhao §3.2.3 p. 6, §4.3 p. 8–9]
13. Overlap: FSDP issues all-gathers on a separate CUDA stream so that they do not wait on preceding computation in the default stream; the outermost unit's parameters are kept after forward to avoid freeing and immediately re-gathering. [zhao §3.3.1 p. 6, Fig. 5]
14. Backward prefetching issues the next all-gather before the current reduce-scatter, using the reverse of the recorded forward order (re-recorded each iteration); forward prefetching (for CPU-bound, static-graph workloads) issues the next forward all-gather before the current unit's forward. [zhao §3.3.2 p. 6, §3.3.3 p. 7]
15. Docs: BACKWARD_PRE (default) gives the most overlap and at peak holds the current parameters, the next parameters and the current gradients; BACKWARD_POST holds the next parameters and current gradients; None disables backward prefetching and "may degrade throughput significantly". [docs-fsdp BackwardPrefetch]
16. In the paper's GPT-175B experiments backward prefetching gave about 18% speedup across cluster sizes. [zhao §5.2 p. 9]
17. Rate limiter: because the caching allocator cannot reuse blocks across streams while the CPU runs ahead, FSDP allows at most two in-flight all-gathers (limit_all_gathers=True by default); in experiments it gave up to 5× speedup for T5 but none for RegNet and about 5% overhead for DeepViT. [zhao §3.4 p. 7, §5.3 p. 9–10; docs-fsdp limit_all_gathers]
18. Gradient accumulation: with communication (reduce each microstep, keep sharded gradients) or without (no_sync; each rank keeps unsharded gradients, more memory, less communication). [zhao §3.3.4 p. 7; docs-fsdp no_sync note]
19. ShardingStrategy in PyTorch 2.8: FULL_SHARD (default; shard parameters, gradients and optimizer states; unshard before forward, reshard after forward, unshard before backward, reshard after backward; reduce-scatter gradients), SHARD_GRAD_OP (gradients and optimizer states sharded; parameters unsharded before forward and not resharded until after backward), NO_SHARD (replicate, all-reduce, like DDP), HYBRID_SHARD (FULL_SHARD within a node, replicate across nodes), _HYBRID_SHARD_ZERO2. [docs-fsdp ShardingStrategy]
20. Reshard after forward (RAF) vs no reshard (NRAF): in the DHEN experiments full sharding with RAF had the smallest memory and lowest QPS; hybrid sharding with NRAF the opposite. [zhao §5.4 p. 10–11]
21. Native mixed precision keeps sharded full-precision parameters and gathers low-precision ones, so the peak parameter memory term becomes K_full Σψ_i/F + K_low max ψ_i instead of adding a full low-precision copy; collectives can run in low precision; FP16 needs FSDP's sharded gradient scaler. [zhao §4.4 p. 9; docs-fsdp MixedPrecision param_dtype, reduce_dtype]
22. Results: FSDP matched DDP on T5-611M and T5-2.28B, DDP ran out of memory beyond 2.28B, FSDP trained T5-11B; GPT-175B reached more than 173 and 186 TFLOPS per GPU (about 55% and 60% of A100 BF16 peak) at batch 1 and 2 with linear TFLOPS scaling from 128 to 512 GPUs; T5-11B showed a 7% per-GPU TFLOPS regression from 8 to 512 GPUs. [zhao §5.2 p. 9, §5.4 p. 10]
23. Limitation (math equivalence): the optimizer steps on flat shards that ignore parameter boundaries, so optimizer computations that need an original parameter's unsharded value (e.g. a norm), its tensor structure, or global state are invalid without extra work. [zhao §7.2.1 p. 12]
24. Docs: if any FSDP instance shards gradients, use FSDP's clip_grad_norm_ rather than torch.nn.utils.clip_grad_norm_, because gradients are sharded across ranks. [docs-fsdp clip_grad_norm_]
25. Limitation (shared parameters): shared parameters must belong to the lowest-common-ancestor unit or errors can occur when one unit has already resharded them. [zhao §7.2.2 p. 12; docs-fsdp Limitations]
26. Docs usage contract: wrap the model first and create the optimizer afterwards (FSDP changes the parameter variables); auto_wrap_policy decides units and "is needed for communication and computation overlap". [docs-fsdp intro, auto_wrap_policy]
27. FSDP2 (fully_shard): shards each parameter on dim 0 as a DTensor instead of FSDP1's flat-parameter sharding; apply bottom-up (each layer, then the root); a 2D mesh gives HSDP (replicate on dim 0, shard on dim 1); reshard_after_forward defaults to True for non-root and False for root modules and may be an int to reshard to a smaller world size; FSDP2 avoids the CPU-blocking rate limiter through a different memory management approach. [docs-fully-shard]
28. Combining with other parallelism: FSDP wraps pipeline stages (with strategies that keep parameters unsharded across micro-batches); with tensor parallelism on a 2D device mesh, tensor-parallel communication is kept intra-node and FSDP communication inter-node. [zhao §7.1 p. 12]

## Equations

Symbols: W ranks; F sharding factor (F = W full sharding); N FSDP units with FlatParameter numels ψ_1…ψ_N, Σψ_i = Ψ; g_r the local gradient on rank r; S_1…S_{W/F} sharding groups.

$$M_{\text{param}}^{\text{peak}}\approx\sum_{i=1}^{N}\frac{\psi_i}{F}+\max_{i}\psi_i$$

$$\sum_{r=1}^{W}g_r=\sum_{i=1}^{W/F}\sum_{r\in S_i}g_r$$

$$V_{\text{FSDP}}=\underbrace{\Psi+\Psi}_{\text{all-gather, fwd and bwd}}+\underbrace{\Psi}_{\text{reduce-scatter}}=3\Psi\;=\;1.5\times V_{\text{DDP}}$$

The first is the paper's peak parameter-memory bound (§3.2.1), the second its Eq. 1 (§3.2.2), the third the ring accounting behind "1.5×" (ZeRO §7; FSDP §3.2.1). In the example each collective of n elements over g ranks sends (g − 1)/g · n per rank.

## Worked example (example.py, numpy only, about 0.25 s)

Synthetic: W = 8 simulated ranks, 8 examples each, an MLP 10 → 64 (×7 tanh layers) → 3 with 8 linear layers, Ψ = 25859 parameters (per-layer numels 704, 4160 × 6, 195), MSE loss, Adam lr 1e-3, 5 steps, float64 everywhere (4 states × 8 bytes per parameter). Memory counts model states (parameters, gradients, two Adam moments) and temporary unsharded parameters/gradients; activations are excluded. Communication counts ring-style elements sent per rank.

1. FlatParameter layout: 4×3 weight + 3 bias on F = 16: 15 elements, padding 1, 1 element per rank (paper's Fig. 3). MLP units at F = 8: padding [0, 0, 0, 0, 0, 0, 0, 5].
2. DDP baseline: peak 827488 bytes per rank; all-reduce sends 1.750 × Ψ per rank per step; 8 collectives (one per layer here).
3. Strategies (max |p − p_DDP| after 5 steps; peak bytes; vs DDP; sent/Ψ; vs DDP; collectives per step):
   - FULL_SHARD, per-layer, BACKWARD_PRE: 0.0e+00; 203296; 0.246; 2.626; 1.50; 24.
   - FULL_SHARD, per-layer, BACKWARD_POST: 0.0e+00; 170016; 0.205; 2.626; 1.50; 24.
   - FULL_SHARD, per-layer, no prefetch: 0.0e+00; 170016; 0.205; 2.626; 1.50; 24.
   - FULL_SHARD, one unit for the whole model: 0.0e+00; 517280; 0.625; 2.626; 1.50; 3.
   - SHARD_GRAD_OP, per-layer, BACKWARD_PRE: 0.0e+00; 342048; 0.413; 1.750; 1.00; 16.
   - HYBRID_SHARD F = 4, per-layer, BACKWARD_PRE: 6.0e-17; 306720; 0.371; 2.500; 1.43; 32. Of that, 0.250 × Ψ crosses replication groups (all-reduce of gradient shards).
   Readings: identical parameters to DDP (bitwise for full sharding because the reduce-scatter adds rank gradients in the same order as the DDP sum; 6.0e-17 for hybrid because the two-level sum adds in a different order). BACKWARD_PRE costs one extra unit of parameters at peak (3 × 4160 vs 2 × 4160 unsharded elements); POST and no-prefetch have the same peak here because neighbouring layers are equal in size. The simulation has no clock, so it shows prefetching's memory cost but not its speed benefit. One big unit cuts collectives from 24 to 3 but raises the peak to 0.625 of DDP. SHARD_GRAD_OP saves the backward all-gather (DDP's volume) at higher memory. Sent/Ψ is 2.626 rather than 2.625 because of the 5 padding elements.
4. Forward parameter peak (per-layer FULL_SHARD): 7393 elements = Σψ_i/F + max ψ_i = 3233 + 4160; unsharded model 25859.
5. Gradient clipping: full-gradient norm 1.8223, max_norm 0.9111 (half). Norm computed from summed shard squares (an all-reduce of one number): max |diff| vs DDP clipping 9.7e-17. Clipping each shard by its own norm: max |diff| 6.2e-02, resulting norm 1.7367 instead of 0.9111.

## Exercises (with answers)

1. **Understanding.** Why does FSDP gather a unit's parameters twice per step under FULL_SHARD? — It frees peer shards after the unit's forward to keep memory low (only one unit unsharded at a time), so the backward pass must gather them again before computing that unit's gradients. SHARD_GRAD_OP (or reshard_after_forward=False) keeps them from forward to backward and saves that all-gather at the cost of memory.
2. **Hand calculation.** A model has four units of 1, 4, 4 and 1 million parameters, F = 8, fp32 parameters. Peak parameter memory under FULL_SHARD with one unit unsharded at a time? With a single unit for the whole model? — Per-unit: Σψ_i/F + max ψ_i = 10M/8 + 4M = 1.25M + 4M = 5.25M elements = 21 MB. One unit: 10M/8 + 10M = 11.25M elements = 45 MB. Collectives per step drop from 12 (3 per unit) to 3.
3. **Boundary/counterexample.** A user clips gradients with torch.nn.utils.clip_grad_norm_ on each rank of a FULL_SHARD model. What goes wrong? — Each rank sees only its gradient shard, so its "total norm" is the norm of a shard; ranks clip by different factors and the update is no longer the clipped DDP update. In the example per-shard clipping left a norm of 1.7367 instead of 0.9111. Use FSDP's clip_grad_norm_, which reduces the squared norms across ranks (docs; paper §7.2.1 on global-state optimizer computations).
4. **Transfer/method choice.** 64 GPUs in 8 hosts of 8, fast links inside hosts and a slower network between hosts; the model just fails to fit with DDP. FULL_SHARD or HYBRID_SHARD? — HYBRID_SHARD with sharding inside each host (F = 8) and replication across hosts: memory drops by sharding across 8 GPUs, which is enough for a model that only just fails under DDP, and all-gathers/reduce-scatters stay on fast intra-host links; only an all-reduce of gradient shards crosses hosts. FULL_SHARD saves more memory but sends every collective across all 64 GPUs. (Paper §3.2.2; docs HYBRID_SHARD.)
5. **Evidence judgment.** A report says "FSDP is 1.5× slower than DDP because it communicates 1.5× more". Is that right? — Not necessarily. 1.5× is volume. With overlap and prefetching much of it hides behind computation; the paper reports DDP-like performance on small T5 models and near-linear TFLOPS scaling for GPT-175B, while T5-11B lost 7% per-GPU TFLOPS from 8 to 512 GPUs. Time depends on bandwidth, unit sizes, overlap and whether the CPU runs ahead.

## Chinese terminology

| English | 中文 |
|---|---|
| Fully Sharded Data Parallel (FSDP) | 完全分片数据并行（FSDP） |
| rank | 进程（rank） |
| shard / sharding / unshard / reshard | 分片 / 分片 / 还原（取消分片）/ 重新分片 |
| sharding factor F | 分片因子 F |
| FSDP unit | FSDP 单元 |
| FlatParameter | 扁平参数（FlatParameter） |
| padding | 填充 |
| wrapping policy (auto_wrap_policy) | 包装策略（auto_wrap_policy） |
| all-gather / reduce-scatter / all-reduce | 全收集（all-gather）/ 归约散射（reduce-scatter）/ 全归约（all-reduce） |
| full sharding / hybrid sharding / full replication | 完全分片 / 混合分片 / 完全复制 |
| sharding group / replication group | 分片组 / 复制组 |
| backward / forward prefetching | 反向预取 / 前向预取 |
| overlap of communication and computation | 通信与计算重叠 |
| CUDA stream | CUDA 流 |
| caching allocator | 缓存分配器 |
| rate limiter | 限速器 |
| deferred initialization | 延迟初始化 |
| native mixed precision | 原生混合精度 |
| gradient scaler | 梯度缩放器 |
| gradient clipping | 梯度裁剪 |
| shared parameters | 共享参数 |
| device mesh | 设备网格 |
| reshard after forward | 前向后重新分片 |

## Pitfalls for the writer

- FSDP's exact equality with DDP holds for elementwise optimizers and identical reduction order; collective libraries may add in another order (rounding-level differences, as in the hybrid run). Optimizer computations that need whole-parameter or global quantities need extra work (§7.2.1).
- "1.5× communication" is volume with ring collectives; do not equate it with time.
- The peak-memory formula covers parameters; gradients of the current unit, prefetched units, activations and optimizer state add to it. The example counts model states plus unsharded buffers, not activations.
- The paper describes FSDP as of PyTorch 2.0 (beta then); the docs are pinned at 2.8, where FSDP2 (`fully_shard`) exists alongside FSDP1. Keep the two APIs apart: FlatParameter belongs to FSDP1; FSDP2 shards per parameter on dim 0.
- Hybrid sharding: the paper's text sets the sharding factor as W/G for hosts of G accelerators and gives a cross-host traffic formula; with hosts of G GPUs one would shard within a host (F = G), and the paper's notation here looks inconsistent. Do not quote that formula; describe the idea (keep all-gathers inside a host) and the docs' HYBRID_SHARD definition (FULL_SHARD within a node, replicate across nodes).
- The rate limiter's effect is mixed (5× for T5, none for RegNet, 5% slower for DeepViT). Do not present it as always helpful.
- The 18% prefetching speedup is one GPT-175B setup.
- The example has no clock: it cannot show that prefetching saves time, only its memory cost.
