# zero-optimization — fact sheet (batch 017)

## Scope

**This article answers:** what ZeRO (Zero Redundancy Optimizer, Rajbhandari et al.) is; where the memory of mixed-precision Adam training goes (2Ψ fp16 parameters + 2Ψ fp16 gradients + 12Ψ fp32 optimizer state = 16Ψ bytes, the "model states"), and what else uses memory (activations, temporary buffers, fragmentation: the "residual states"); the three cumulative ZeRO-DP stages that partition optimizer states (P_os), gradients (P_os+g) and parameters (P_os+g+p) across the N_d data-parallel processes, with their per-device memory formulas and the paper's Table 1 numbers; why stages 1–2 keep the data-parallel communication volume (2Ψ) while stage 3 raises it to 3Ψ (1.5×); what ZeRO-R adds (partitioned activation checkpointing, constant-size buffers, defragmentation); what was actually implemented in the paper (ZeRO-100B = P_os+g plus ZeRO-R) and what it reported; and, only as far as read, the follow-ups ZeRO-Offload (offload gradients, optimizer states and the optimizer step to CPU, built on stage 2) and ZeRO-Infinity (stage 3 plus offload to CPU and NVMe).

**Neighbouring topics (catalogue IDs):**
- Sibling 017 articles, published on branch batch-017 while this pair was written (commits d8a722f7, 1ceede18) and therefore linked: `distributed-training` (the overview), `data-parallelism` (replicated DP, DDP, bucketing), `tensor-parallelism` and `pipeline-parallelism` (the model-parallel axes ZeRO is compared with).
- Later 017 topics (unpublished, inline code): `fsdp` (PyTorch's implementation of fully sharded data parallelism, inspired by ZeRO stage 3), `all-reduce` (ring algorithms, why reduce-scatter + all-gather = all-reduce), `checkpoint-recovery`.
- Published and linkable: `adam`, `mixed-precision`, `activation-checkpointing`, `gradient-accumulation`, `gpu-computing`, `parallel-computing`, `floating-point`, `sgd`, `backpropagation`, `transformer`, `gradient-clipping`, `adamw`.

## Kind and level

`engineering`, level `advanced` (topic-guides uses `beginner|intermediate|advanced`; ZeRO builds on data parallelism, Adam and mixed precision).

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `rajbhandari-zero-2020-scoped-017` | S. Rajbhandari, J. Rasley, O. Ruwase, Y. He, "ZeRO: Memory Optimizations Toward Training Trillion Parameter Models", arXiv:1910.02054v3 (13 May 2020), 24 pp., pdftotext, cited by section and PDF page. Read the whole body pp. 1–19: abstract, §1 extended introduction (incl. Fig. 1 caption), §2 related work, §3 memory analysis (3.1 model states and mixed-precision Adam, 3.2 residual memory), §4 insights (4.1 ZeRO-DP, 4.2 ZeRO-R), §5 ZeRO-DP (5.1–5.4, Table 1), §6 ZeRO-R (6.1–6.3, Table 2), §7 communication analysis of ZeRO-DP, §8 communication of ZeRO-R, §9 trillion-parameter discussion, §10 implementation and evaluation (10.1–10.6, Tables 3–4), §11 conclusion. References only spot-checked; figures only via captions and text (plots are images). |
| `ren-zero-offload-2021-scoped-017` | J. Ren, S. Rajbhandari, R. Y. Aminabadi, O. Ruwase, S. Yang, M. Zhang, D. Li, Y. He, "ZeRO-Offload: Democratizing Billion-Scale Model Training", arXiv:2101.06840v1 (18 Jan 2021), pdftotext. Read pp. 1–8: abstract, §1, §2 (memory consumption, ZeRO-1/2/3 description and ZeRO-2 schedule on p. 4), §3 (3.1–3.5 offload strategy as a data-flow graph cut; 4M minimum CPU–GPU traffic; 8× maximum saving), §4.1–4.2 (single-GPU and multi-GPU schedules), §5.1–5.2 opening (CPU Adam; one-step delayed parameter update). Not read: rest of §5.2 after its opening on p. 8, §6 evaluation, §7, references. Table 1's text layer is partly garbled; only the prose statement of the 8× result is used. |
| `rajbhandari-zero-infinity-2021-scoped-017` | S. Rajbhandari, O. Ruwase, J. Rasley, S. Smith, Y. He, "ZeRO-Infinity: Breaking the GPU Memory Wall for Extreme Scale Deep Learning", arXiv:2104.07857v1 (16 Apr 2021), pdftotext. Read pp. 1–6: abstract, §1, §2 (3D parallelism, ZeRO stages incl. ZeRO-3 broadcast/discard, ZeRO-Offload limits), §3 memory requirements (20 bytes per parameter accounting, model-state and activation working memory), §4 bandwidth requirements (4.1–4.2), §5.1 design for scale (infinity offload engine, CPU offload of activations, memory-centric tiling) and §5.2 opening through §5.2.1. Not read: §5.2.2 onward, §6–§9, evaluation, references. |

Not read: the DeepSpeed source or documentation, ZeRO++ and other later variants, MiCS, the SC20 proceedings version of the ZeRO paper (only arXiv v3 was read), Micikevicius et al. mixed precision (the existing row `mixed-precision-training-2018-v3` is not used here), Kingma & Ba.

## Key claims

1. Data parallelism (DP) replicates all model states on every device and therefore does not reduce memory per device; the ZeRO authors report basic DP running out of memory above about 1.4B parameters on 32 GB GPUs. [rajbhandari §1 p. 1]
2. ZeRO classifies training memory into model states (optimizer states, gradients, parameters) and residual states (activations, temporary buffers, unusable fragmented memory). [rajbhandari §1 p. 2, §3 p. 7]
3. In mixed-precision training, forward and backward use fp16 weights and activations, while the optimizer keeps fp32 copies of the parameters and of all other optimizer state. [rajbhandari §3.1 p. 7]
4. For Adam with Ψ parameters: fp16 parameters 2Ψ bytes, fp16 gradients 2Ψ bytes, and fp32 parameters, momentum and variance 4Ψ each; with K the optimizer-state multiplier (K = 12 for mixed-precision Adam), the total is 2Ψ + 2Ψ + KΨ = 16Ψ bytes. [rajbhandari §3.1 pp. 7–8]
5. Example: a 1.5B-parameter GPT-2 needs at least 24 GB for model states, versus 3 GB for its fp16 parameters alone, and cannot be trained on one 32 GB GPU with standard frameworks. [rajbhandari §3 p. 7, §3.1 p. 8]
6. Residual memory examples: GPT-2 1.5B with sequence length 1K and batch 32 needs about 60 GB of activations, about 8 GB with activation checkpointing (at about 33% recomputation); a fused fp32 buffer for 1.5B parameters needs 6 GB; fragmentation caused out-of-memory errors with over 30% of memory still free in extreme cases. [rajbhandari §3.2 p. 8]
7. ZeRO-DP's insight: DP has better compute/communication efficiency than model parallelism but is memory-inefficient; and not all model states are needed all the time (a layer's parameters are needed only during that layer's forward and backward). [rajbhandari §4.1 p. 9]
8. Stage 1, optimizer state partitioning (P_os): split optimizer states into N_d equal partitions; process i stores and updates only partition i, updating only 1/N_d of the parameters; an all-gather at the end of each step gives every process the full updated parameters. Memory: 4Ψ + KΨ/N_d. [rajbhandari §5.1 p. 10]
9. Stage 2, gradient partitioning (P_os+g): each process needs only the reduced gradients for its own partition, so gradients are reduced only to the responsible process (effectively a reduce-scatter, done in buckets) and released afterwards. Memory: 2Ψ + (K+2)Ψ/N_d = 2Ψ + 14Ψ/N_d for Adam. [rajbhandari §5.2 p. 10]
10. Stage 3, parameter partitioning (P_os+g+p): each process stores only its parameter partition and receives the others from their owners (the paper describes broadcast) when needed for forward and backward. Memory: 16Ψ/N_d, linear in N_d. [rajbhandari §5.3 p. 11]
11. Concrete numbers (Fig. 1 example, Ψ = 7.5B, N_d = 64, K = 12): 120 GB per device with standard DP, 31.4 GB with P_os, 16.6 GB with P_os+g, 1.9 GB with P_os+g+p. [rajbhandari §5.1–5.3 pp. 10–11, Fig. 1 caption p. 3]
12. For large N_d the reductions approach 4× (P_os) and 8× (P_os+g) and N_d (P_os+g+p). [rajbhandari §1 p. 2, §5.4 p. 11]
13. Table 1 gives per-device model-state memory for 7.5B, 128B and 1T models at DP degrees 1–1024, e.g. 1T at N_d = 1024: 4011 / 2013 / 15.6 GB for the three stages; without ZeRO the memory equals the N_d = 1 row regardless of DP degree. [rajbhandari Table 1 p. 11, §5.4 p. 11]
14. With N_d = 64 and 32 GB V100s, ZeRO can fit models of up to 7.5B (P_os), 14B (P_os+g) and 128B (P_os+g+p); Table 2's theoretical maxima for 64 GPUs without model parallelism are 2B (baseline), 7.6B, 14.4B and 128B. [rajbhandari §5.4 p. 11, Table 2 p. 13]
15. A trillion-parameter model with Adam in 16-bit precision needs about 16 TB for model states, which is about 16 GB per device on 1024 GPUs. [rajbhandari §1 pp. 2–3]
16. Standard DP all-reduce is implemented as reduce-scatter followed by all-gather, each moving Ψ elements per process (pipelined), so DP moves 2Ψ per step. [rajbhandari §7.1 p. 13]
17. With P_os+g: reduce-scatter of gradients (Ψ) plus all-gather of updated parameters (Ψ) = 2Ψ, exactly the same as baseline DP. [rajbhandari §7.2.1 p. 14]
18. With P_os+g+p: parameters are all-gathered (spread over the forward pass, then discarded) at Ψ, again in reverse order for the backward pass at Ψ, plus the gradient reduce-scatter at Ψ: 3Ψ total, 1.5× baseline. [rajbhandari §7.2.2 p. 14]
19. ZeRO-R: partitioned activation checkpointing (P_a) removes activation replication across model-parallel GPUs and re-gathers with all-gather when needed, optionally offloading to CPU (P_a+cpu); constant-size fused buffers (C_B); on-the-fly defragmentation into pre-allocated contiguous buffers (M_D). Example: a 100B model with MP 16 needs about 33 GB per GPU for activation checkpoints, about 2 GB with P_a. [rajbhandari §6.1–6.3 pp. 12–13]
20. ZeRO does not change the optimization method or affect convergence, unlike memory-efficient optimizers that keep coarser statistics. [rajbhandari §2.2.3 p. 7]
21. Implementation reported in the paper: ZeRO-100B = P_os+g plus ZeRO-R (stage 3 was not part of it); 400 V100 GPUs (25 DGX-2 nodes); models up to 170B with Megatron model parallelism; about 15 PFLOPS aggregate (over 30% of peak) for 8B–100B models; up to 10× over the Megatron baseline; up to 13B without model parallelism on 128 GPUs at over 40 TFLOPS per GPU, versus 1.4B for DP alone; super-linear speedup from 64 to 400 GPUs for a 60B model; Turing-NLG (17B) trained with it. [rajbhandari §1 pp. 4–5, §10 pp. 16–19]
22. ZeRO can be combined with model parallelism for a maximum theoretical reduction of N_d × N_m; very large batch sizes can hurt convergence, which is one reason to keep MP. [rajbhandari §1 p. 4, footnote 1]
23. ZeRO-Offload builds on stage 2 and puts the fp16 gradients, all fp32 optimizer state and the optimizer computation on the CPU, keeping fp16 parameters and forward/backward on the GPU; this cuts GPU model-state memory by up to 8× with the minimum CPU–GPU traffic of 4M bytes per step (M = parameters). [ren §3.2–3.5 pp. 4–5]
24. ZeRO-Offload reports training over 13B parameters on a single V100; for small batches it offers a one-step delayed parameter update, which delays the update by one step and so changes the update rule; the authors report no accuracy impact in their tests (that evaluation was not read). [ren abstract p. 1, §1 p. 2, §5.2 p. 8]
25. ZeRO-Infinity builds on ZeRO-3 and adds an offload engine that can place all partitioned model states in CPU or NVMe memory, CPU offload of activations, and memory-centric tiling of large operators; it counts 20 bytes per parameter (it includes fp32 gradients in the optimizer states), not ZeRO's 16. [rajbhandari-infinity §2 p. 3, §3 p. 3, §5.1 p. 6]
26. ZeRO-Infinity's analysis says the optimizer step cannot overlap with forward/backward and needs much higher bandwidth than parameters and gradients (about 1.5 TB/s for 90% efficiency at batch 2 per GPU on DGX-2, versus over 70 GB/s for parameters and gradients). [rajbhandari-infinity §4.2 p. 6, §5.2 p. 6]

27. History: the arXiv identifier 1910.02054 dates the first version to October 2019; v3 (read) is dated 13 May 2020. The authors share ZeRO as part of their open-source DeepSpeed library, and Turing-NLG (17B) was trained with ZeRO-100B. [rajbhandari p. 1 header, §1 p. 5, §10.6 p. 19]

## Equations

Symbols: Ψ number of parameters; N_d data-parallel degree (number of devices sharing the states); K bytes of optimizer state per parameter (K = 12 for mixed-precision Adam: fp32 parameter copy, momentum, variance); memory in bytes per device for model states only.

$$M_{\text{DP}}=(2+2+K)\,\Psi=16\,\Psi\quad(K=12)$$

$$M_{\text{os}}=4\Psi+\frac{K\Psi}{N_d},\qquad M_{\text{os+g}}=2\Psi+\frac{(2+K)\Psi}{N_d},\qquad M_{\text{os+g+p}}=\frac{(4+K)\Psi}{N_d}$$

Communication (paper's accounting, elements per process per step, each collective counted as Ψ):

$$V_{\text{DP}}=\underbrace{\Psi}_{\text{reduce-scatter}}+\underbrace{\Psi}_{\text{all-gather}}=2\Psi,\qquad V_{\text{os+g+p}}=\underbrace{\Psi+\Psi}_{\text{all-gather, fwd and bwd}}+\underbrace{\Psi}_{\text{reduce-scatter}}=3\Psi$$

Ring collectives send (N_d−1)/N_d · Ψ per device per collective; the example counts that exact amount (240 = 2 · 3/4 · 160 for N_d = 4, Ψ = 160), and the ratios 1.00 and 1.50 are unchanged.

## Worked example (example.py, numpy only, about 0.1 s)

1. **Memory calculator** reproduces Table 1 for 7.5B: baseline 120.00 GB at every N_d; N_d = 4: 52.50 / 41.25 / 30.000; N_d = 16: 35.62 / 21.56 / 7.500; N_d = 64: 31.41 / 16.64 / 1.875; N_d = 256: 30.35 / 15.41 / 0.469; N_d = 1024: 30.09 / 15.10 / 0.117 (paper: 31.4, 16.6, 1.88 etc., rounded). 128B on 64: 536.0 / 284.0 / 32.0. 1T ("1000B") on 1024: 4011.7 / 2013.7 / 15.6 (paper prints 4011 / 2013 / 15.6). GPT-2 1.5B: 24 GB of model states vs 3 GB fp16 weights. Largest model whose model states fit 32 GB at N_d = 64: 2.0B, 7.6B, 14.4B, 128.0B (Table 2, MP = 1 row).
2. **Simulation**: 4 simulated devices, an MLP (8 inputs, 16 tanh hidden units, no output bias) with Ψ = 160 parameters, 128 synthetic examples (32 per device), mixed-precision Adam (fp16 parameter copy and fp16 gradients, fp32 master parameters and Adam moments, lr 0.01), 30 steps, no loss scaling. Baseline loss 0.3982 → 0.0902.
   - Persistent bytes per device measured from the arrays held: baseline 2560, P_os 1120, P_os+g 880, P_os+g+p 640; the formulas give the same numbers (16Ψ, 4Ψ + 12Ψ/4, 2Ψ + 14Ψ/4, 16Ψ/4).
   - Final fp32 parameters vs baseline: max |diff| = 0.0e+00 for all three stages (bitwise identical), because Adam is elementwise and the reductions add the same numbers in the same order.
   - Elements sent per device per step (ring accounting): 240, 240, 240, 360; ratio to baseline 1.00, 1.00, 1.00, 1.50.
   - Limits: activations, temporary full-gradient buffers during backward, buckets, overlap and timing are not modelled; "persistent" counts only arrays kept between steps.

## Exercises (with answers)

1. **Understanding.** Why does partitioning gradients (stage 2) not add communication compared with ordinary data parallelism? — Ordinary DP's all-reduce is already a reduce-scatter followed by an all-gather. Stage 2 keeps the reduce-scatter (each process receives only the reduced gradients it owns) and replaces the gradient all-gather with an all-gather of the updated parameters, which has the same size. Total 2Ψ either way (§7.2.1).
2. **Hand calculation.** Ψ = 10B, N_d = 16, mixed-precision Adam. Per-device model-state memory for baseline and each stage? — Baseline 16 × 10 = 160 GB. P_os: 4 × 10 + 12 × 10/16 = 40 + 7.5 = 47.5 GB. P_os+g: 2 × 10 + 14 × 10/16 = 20 + 8.75 = 28.75 GB. P_os+g+p: 160/16 = 10 GB.
3. **Boundary/counterexample.** A team has one GPU and asks which ZeRO stage to enable to fit a larger model. — With N_d = 1 every formula reduces to 16Ψ: partitioning across one process saves nothing. ZeRO-DP divides states among data-parallel processes; a single device needs something else, such as offloading to CPU memory (ZeRO-Offload) or smaller states. Also, ZeRO-DP does not shrink activations; if activations dominate, use activation checkpointing (or ZeRO-R with model parallelism).
4. **Transfer/method choice.** 32 GPUs with 40 GB each over a slow inter-node network; a 4B-parameter model with Adam. Which stage? — Model states: baseline 64 GB (does not fit), P_os 16 + 48/32 = 17.5 GB, P_os+g 8 + 56/32 = 9.75 GB, P_os+g+p 2 GB. Stage 2 fits with room for activations and costs no extra communication; stage 3 would add 50% more traffic on a slow network for memory you do not need. Choose stage 2 and move to stage 3 only if activations or a bigger model require it.
5. **Evidence judgment.** A blog says "ZeRO-3 trained 170B models on 400 GPUs at 15 PFLOPS". Is that what the paper reports? — No. The 170B and 15 PFLOPS results are for ZeRO-100B, which implements P_os+g (stage 2) plus ZeRO-R, combined with Megatron model parallelism; stage 3 was planned for release, not evaluated in the paper (§1 p. 5, §10).

## Chinese terminology

| English | 中文 |
|---|---|
| ZeRO (Zero Redundancy Optimizer) | ZeRO（零冗余优化器） |
| model states | 模型状态 |
| residual states | 剩余状态 |
| optimizer states | 优化器状态 |
| momentum / variance (Adam moments) | 动量 / 方差（Adam 的一阶矩和二阶矩） |
| fp32 master copy of parameters | FP32 主权重副本 |
| mixed-precision training | 混合精度训练 |
| data-parallel degree N_d | 数据并行度 N_d |
| partition / shard | 分区 / 分片（本文统一用"分片"） |
| optimizer state partitioning (P_os) | 优化器状态分片 |
| gradient partitioning (P_os+g) | 梯度分片 |
| parameter partitioning (P_os+g+p) | 参数分片 |
| stage 1 / 2 / 3 | 第1、2、3阶段 |
| all-reduce / reduce-scatter / all-gather / broadcast | 全归约（all-reduce）/ 归约散射（reduce-scatter）/ 全收集（all-gather）/ 广播 |
| communication volume | 通信量 |
| bucketization | 分桶 |
| partitioned activation checkpointing | 分片激活检查点 |
| constant-size buffers | 固定大小缓冲区 |
| memory fragmentation / defragmentation | 内存碎片 / 碎片整理 |
| offload | 卸载 |
| model parallelism (tensor slicing) | 模型并行（张量切分） |
| super-linear speedup | 超线性加速 |
| delayed parameter update | 延迟参数更新 |

## Pitfalls for the writer

- The 16Ψ figure is model states only. Activations, buffers and fragmentation come on top; ZeRO-DP does not reduce activations.
- K = 12 is for mixed-precision Adam as ZeRO counts it. ZeRO-Infinity counts 20 bytes per parameter (fp32 gradients too). Other optimizers or precisions give other K. Say "as the ZeRO paper counts".
- GB in Table 1 are decimal (10^9 bytes): 7.5B × 16 = 120 GB.
- "Same communication as DP" is the paper's volume accounting (Ψ per collective, bandwidth-bound). Latency, bucket sizes and overlap are separate; stage 3's 1.5× is volume, not necessarily time.
- The paper's implementation (ZeRO-100B) was stage 2 + ZeRO-R. Do not attribute the 170B / 15 PFLOPS / super-linear results to stage 3.
- The paper describes stage 3 parameter fetching as broadcast from the owner; later systems (FSDP) use all-gather. Volume Ψ per pass either way in the paper's accounting.
- Exactness (example shows max diff 0.0) relies on an elementwise optimizer and identical reduction order. Real collectives may add in a different order, giving rounding-level differences; optimizer steps that need global quantities (e.g. global-norm clipping) need an extra reduction. This last point is our own reasoning plus FSDP §7.2.1; the ZeRO paper itself only says ZeRO does not change the optimizer or convergence.
- ZeRO-Offload's delayed parameter update changes the algorithm (one-step stale update). Only claim what was read.
- "Super-linear speedup" in the paper comes from larger per-GPU batch sizes made possible by freed memory; it is not a free lunch and the paper notes batch-size limits for convergence.
