# distributed-training — fact sheet (batch 017)

## Scope

**This article answers:** why neural networks are trained on many devices at once (the model does not fit in one device's memory, and one device would take far too long); the three ways to split the work (data parallelism, tensor parallelism, pipeline parallelism) and how they are combined (Narayanan et al. 2021, "PTD-P" in Megatron-LM); synchronous versus asynchronous updates, including the parameter-server design (Dean et al. 2012 DistBelief / Downpour SGD; Li et al. 2014 parameter server with bounded-delay consistency); the trade-off between computation and communication, including overlap; and stragglers (the slowest worker sets the pace of a synchronous step). A synthetic simulation shows speedup and efficiency as workers grow, with and without overlap, the straggler penalty, stale asynchronous updates, and the arithmetic of combining the three axes.

**Neighbouring topics (catalogue IDs):**
- Batch 017 distributed-training group, unpublished (inline code with one-line pointers): `data-parallelism` (sibling draft in this batch: replicate the model, split the batch, average gradients), `tensor-parallelism` (split the matrix multiplications inside a layer), `pipeline-parallelism` (split the layers into stages, feed microbatches), `zero-optimization` (shard optimizer state, gradients and parameters across data-parallel workers), `fsdp` (PyTorch's fully sharded data parallelism), `all-reduce` (the collective that sums gradients across workers), `checkpoint-recovery` (saving state and recovering from failures).
- Published and linkable (checked in src/content/articles/en): `sgd`, `minibatches`, `gpu-computing`, `parallel-computing`, `gradient-accumulation`, `activation-checkpointing`, `mixed-precision`, `adagrad`, `scaling-laws`, `compute-optimal-training`, `warmup`, `backpropagation`, `forward-pass`.
- Not published (no link): `gpu-memory`, `memory-bandwidth`, `model-serving`, `federated-learning`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `narayanan-megatron-ptdp-2021-scoped-017` | D. Narayanan, M. Shoeybi, J. Casper, P. LeGresley, M. Patwary, V. Korthikanti, D. Vainbrand, P. Kashinkunti, J. Bernauer, B. Catanzaro, A. Phanishayee, M. Zaharia, "Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM", arXiv:2104.04473v5 (23 Aug 2021), 13 pp., pdftotext. Read: abstract, §1, §2 (2.1 data, 2.2 pipeline incl. 2.2.1–2.2.2 bubble formulas, 2.3 tensor), §3 (3.1–3.5, takeaways #1–#3), §4 (4.1–4.2), §5.1 (Table 1, eqs. 2–4, training-time estimates), §5.2 (ZeRO-3), §5.3, §5.4 (5.4.1–5.4.3), §5.5–5.9 (microbatch, recomputation, scatter/gather, fusion, inter-node bandwidth, checkpoint loading), §6 related work (first part, through "Sharded Data Parallelism"). Not read: the end of §6, §7 conclusion, appendix (FLOP derivation). Figures read only via captions. |
| `dean-distbelief-2012-scoped-017` | J. Dean, G. S. Corrado, R. Monga, K. Chen, M. Devin, Q. V. Le, M. Z. Mao, M. Ranzato, A. Senior, P. Tucker, K. Yang, A. Y. Ng, "Large Scale Distributed Deep Networks", NIPS 2012 (Advances in Neural Information Processing Systems 25) proceedings PDF from papers.nips.cc, 9 pp., pdftotext. Read the whole body pp. 1–8: abstract, §1–§6 (model parallelism, Downpour SGD, Adagrad, Sandblaster L-BFGS, experiments, conclusions) and figure captions. Not read: the appendix with pseudocode (not in this PDF). |
| `li-parameter-server-2014-scoped-017` | M. Li, D. G. Andersen, J. W. Park, A. J. Smola, A. Ahmed, V. Josifovski, J. Long, E. J. Shekita, B.-Y. Su, "Scaling Distributed Machine Learning with the Parameter Server", 11th USENIX OSDI 2014, pp. 583–598, USENIX open-access PDF, pdftotext. Read pp. 583–590 (abstract, Table 1, §1–§3: contributions, related work, goals, risk minimization and Algorithm 1, architecture, push/pull, asynchronous tasks, flexible consistency incl. bounded delay, filters; §4.1 vector clocks), p. 591 partly (§4.3–4.4 replication), pp. 592–594 (§5 intro, §5.1 sparse logistic regression incl. Figures 9–10, 13 text and Table 3; §5.2 opening). Not read: §4.2 details, §4.5, §5.2 results onward, §5.3, §6, references. |
| `goyal-large-minibatch-v1` (existing row, reused unchanged) | P. Goyal et al., "Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour", arXiv:1706.02677v1, 12 pp., pdftotext. For this topic used: abstract (≈90% scaling efficiency from 8 to 256 GPUs), §4 intro (aggregation in parallel with backprop because gradients of different layers are independent), §4.1 (three-phase allreduce; recursive halving/doubling vs ring: each server sends and receives 2(p−1)/p·b bytes; 2log2 p vs 2(p−1) steps; 3× faster than ring on 32 servers), §5.1 bandwidth estimate for ResNet-50 (~15 Gbit/s). The whole paper body pp. 1–11 was read for the sibling `data-parallelism` topic; appendix not read. |

Not read (mentioned only as reported by the papers above, or not used): GPipe, PipeDream, Megatron (2019), ZeRO, Hogwild!, DeepSpeed, Horovod, Chen et al. 2016 on synchronous vs asynchronous SGD.

## Key claims

1. Training very large models is hard for two reasons: their parameters no longer fit in the memory of even the largest GPU (NVIDIA's then-new 80 GB A100), and even if they did, the number of operations means unrealistic training times — Narayanan et al. estimate about 288 years to train GPT-3 (175B parameters) on one V100. [Narayanan §1, p. 1]
2. Data-parallel scale-out "usually works well" but has two limits: beyond a point the per-GPU batch becomes too small, lowering GPU utilization and raising communication cost, and the number of devices cannot exceed the batch size. [Narayanan §1, p. 1]
3. Data parallelism: each worker holds a full copy of the model, the input data are sharded, and workers aggregate gradients periodically so all see consistent weights; for models too large for one worker it can be applied to smaller model shards. [Narayanan §2.1, p. 2]
4. Tensor (intra-layer) model parallelism splits the matrix multiplications inside each transformer layer across GPUs; it works well up to about 20B parameters on an 8-GPU DGX A100 server but breaks down beyond, because its all-reduces must cross slower inter-server links and small matrix multiplications lower utilization. [Narayanan §1, p. 1]
5. In Megatron's transformer partitioning, the MLP's first weight matrix is split by columns and the second by rows, so each layer needs only two all-reduces in the forward pass and two in the backward pass. [Narayanan §2.3, p. 3]
6. Pipeline model parallelism assigns groups of layers to different devices and splits each batch into microbatches that flow through the stages; to keep strict optimizer semantics the pipeline is flushed at the end of each batch, and devices idle at the start and end of a batch (the pipeline bubble). As much as 50% of time can be spent in the flush, depending on the number of microbatches. [Narayanan §1, §2.2, pp. 1–2]
7. For the GPipe schedule the bubble fraction is (p − 1)/m for p stages and m microbatches per batch; PipeDream-Flush (1F1B) has the same bubble but stores activations for at most p microbatches; an interleaved schedule with v chunks per device cuts the bubble by v at the cost of v times more communication. [Narayanan §2.2.1–2.2.2, pp. 2–3]
8. Narayanan et al. combine pipeline, tensor and data parallelism ("PTD-P"); with p, t, d the pipeline, tensor and data-parallel sizes, p·t·d = n GPUs, and the number of microbatches per pipeline is m = B/(b·d) for global batch B and microbatch size b. [Narayanan §2 intro, §3.1, p. 3]
9. Takeaway #1: use tensor parallelism up to the number of GPUs in one server (e.g. 8) and pipeline parallelism across servers. Tensor parallelism uses all-reduce communication; pipeline parallelism uses cheaper point-to-point communication. [Narayanan §3.2, p. 4; §5.4.1]
10. Takeaway #2: choose the total model-parallel size t·p just large enough for the model's parameters and intermediate data to fit in GPU memory, then use data parallelism to scale to more GPUs. [Narayanan §3.3.2, p. 5]
11. With t = 1 the bubble is (n − d)/b′ with b′ = B/b, so larger data-parallel size d shrinks the bubble; the communication time of a ring-based all-reduce scales with (d − 1)/d, so data-parallel all-reduce does not grow much with d. Data parallelism all-reduces once per batch, whereas tensor parallelism all-reduces for every microbatch. [Narayanan §3.3.1–3.3.2, pp. 4–5]
12. Sub-optimal combinations of tensor and pipeline parallelism gave up to 2× lower throughput even with fast inter-server links. [Narayanan §1, p. 2]
13. Data parallelism alone cannot train very large models with a limited batch size: GPT-3 was trained with batch size 1536, so data parallelism alone supports only 1536 GPUs, while roughly 10,000 GPUs were used. [Narayanan §5.4.3]
14. Result: a 1-trillion-parameter GPT model trained at 502 petaFLOP/s on 3072 A100 GPUs, 163 teraFLOP/s per GPU, 52% of the 312 teraFLOP/s peak, including communication, data loading and optimizer steps; estimated end-to-end training about 3 months (84 days for an assumed 450B tokens). [Narayanan abstract, §1, §5.1, Table 1]
15. At scale training is communication-intensive: on the trillion-parameter run the effective bisection bandwidth was 892 GB/s for pipeline point-to-point traffic and 12.9 TB/s for data-parallel all-reduce (the introduction rounds it to 13 TB/s). The trillion-parameter checkpoint is 13.8 TB. [Narayanan §1, §5 inter-node bandwidth and checkpoint paragraphs]
16. Asynchronous or bounded-staleness pipeline schemes (PipeDream-2BW, PipeMare) avoid flushes but relax weight-update semantics, possibly at a cost in convergence rate or final accuracy. [Narayanan §2.2, §6]
17. Dean et al.'s DistBelief framework supported model parallelism within a machine (multithreading) and across machines (message passing), and data parallelism with many model replicas optimizing one objective. [Dean §1, p. 1–2]
18. In DistBelief model parallelism only nodes whose edges cross a partition boundary send their state; the typical cause of less-than-ideal speedups was variance in processing times, with many machines waiting for the single slowest machine. [Dean §3, Fig. 1, p. 3]
19. Measured model-parallel speedups: a 42M-parameter fully connected speech model ran fastest on 8 machines (2.2× faster than one), and more machines slowed it because network overhead dominated; a locally connected 1.7B-parameter image model gave more than 12× on 81 machines, with diminishing returns. [Dean §5, Fig. 3, pp. 6–7]
20. Downpour SGD is asynchronous SGD: the data are split into subsets, a model replica runs on each, and replicas fetch parameters from and push gradients to a centralized parameter server sharded across machines; replicas and shards run independently. [Dean §4.1, Fig. 2, p. 4]
21. A replica almost certainly computes gradients on slightly out-of-date parameters; Dean et al. note little theoretical grounding for this on nonconvex problems but found relaxed consistency "remarkably effective" in practice, especially with Adagrad and a warmstart using a single replica. [Dean §4.1, pp. 4–5]
22. Asynchronous SGD is more robust to machine failures: in synchronous SGD one failed machine delays the whole training, whereas in Downpour the other replicas continue. [Dean §4.1, p. 5]
23. Sandblaster handles slow replicas by giving out many small work portions and scheduling backup copies of unfinished portions, using whichever finishes first. [Dean §4.2, pp. 5–6]
24. Downpour SGD with Adagrad and 200 replicas reached the speech-model accuracy targets fastest, and a cluster trained a modestly sized network in less than 1/10 of the time of a GPU. [Dean §1, §5, Fig. 4–5]
25. Li et al.'s parameter server keeps globally shared parameters on server nodes and data on worker nodes; workers communicate only with servers through push and pull. [Li §1, §3, pp. 583, 588]
26. In a three-month log from one cluster, the failure rate of machine-learning jobs rose with size: 7.8% for jobs of about 100 machine-hours, 13.7% for about 1,000 and 24.7% for about 10,000. [Li Table 1, p. 583]
27. Li et al. offer three consistency models: sequential (bulk synchronous), eventual, and bounded delay with maximum delay τ, where τ = 0 is sequential and τ = ∞ is eventual. [Li §3.5, p. 590]
28. Synchronous iterative systems scale well to tens of nodes, but at large scale the chance that some node is slow grows. [Li §2, p. 585]
29. On sparse logistic regression (170B examples, 65B features, 636 TB uncompressed, 800 workers and 200 servers), workers of the two barrier-synchronized comparison systems were 32% and 53% idle, versus under 2% with relaxed consistency; but asynchronous updates needed more iterations. [Li §5.1, pp. 592–593]
30. Bounded delay trade-off: at τ = 0 workers were 50% idle; at τ = 16 idle time fell to 1.7%, but computing time grew nearly linearly with τ because inconsistency slows convergence; τ = 8 was the best trade-off. [Li §5.1, Fig. 13 text, p. 593–594]
31. Goyal et al. overlap gradient aggregation with backpropagation: as soon as one layer's gradient is ready it is aggregated while the next layer's gradient is computed, since gradients of different layers have no data dependency. [Goyal §4, p. 5]
32. In the bandwidth-optimal all-reduce algorithms Goyal et al. used (recursive halving/doubling and ring), each server sends and receives 2(p − 1)/p · b bytes for a buffer of b bytes and p servers; halving/doubling takes 2 log2 p steps versus 2(p − 1) for the ring, and was 3× faster on 32 servers. [Goyal §4.1, p. 5]
33. Goyal et al. report about 90% scaling efficiency moving from 8 to 256 GPUs. [Goyal abstract]

## Equations

Symbols: K workers; T(K) time per training step with K workers; T_f, T_b forward and backward time of one step on one device; G gradient size in bytes; β link bandwidth; α per-message latency; T_i worker i's compute time in a step; w parameters; η learning rate; g a stochastic gradient; τ staleness; p, t, d pipeline, tensor and data-parallel sizes; n GPUs; B global batch; b microbatch; m microbatches per pipeline.

$$S(K)=\frac{T(1)}{T(K)},\qquad E(K)=\frac{S(K)}{K}$$

$$C(K)=\frac{2(K-1)}{K}\,\frac{G}{\beta}+2(K-1)\,\alpha$$

$$T_{\text{no overlap}}(K)=\frac{T_f+T_b}{K}+C(K),\qquad T_{\text{overlap}}(K)=\frac{T_f}{K}+\max\Big(\frac{T_b}{K},\,C(K)\Big)$$

$$T_{\text{sync step}}=\max_{1\le i\le K}T_i$$

$$w_{t+1}=w_t-\eta\,g\big(w_{t-\tau}\big)$$

$$n=p\cdot t\cdot d,\qquad m=\frac{B}{b\,d},\qquad \text{bubble}=\frac{p-1}{m}$$

Notes: S and E are standard definitions. The bandwidth term of C(K) restates Goyal §4.1's 2(K−1)/K·b bytes; the latency term and the overlap formula are the example's own simplified model (overlap assumes communication can hide only under the backward pass, after Goyal §4 and Li 2020's DDP design). The async update is the example's model of a staleness-τ gradient (Dean §4.1, Li §3.5). The last line restates Narayanan §2.2.1 and §3.1.

## Worked example (example.py, numpy only, about 0.2 s with one BLAS thread)

All numbers are synthetic (made-up step times and bandwidth), not measurements.

1. **Compute vs communication.** One-device step: forward 1.0 s, backward 2.0 s; gradient transfer time G/β = 0.03 s; latency 20 µs. Printed (K: all-reduce time; speedup and efficiency without overlap; with overlap):
   - K = 8: 0.0528 s; 7.0, 0.88; 8.0, 1.00.
   - K = 64: 0.0616 s; 27.7, 0.43; 38.9, 0.61.
   - K = 512: 0.0803 s; 34.8, 0.07; 36.5, 0.07.
   Reading: the compute share shrinks as 1/K but the all-reduce time does not; it even grows a little (latency term). Overlap hides the all-reduce while it is shorter than the backward pass (K = 8 is perfect), helps at 64, and no longer helps once communication dominates (512).
2. **Stragglers.** Each worker's step time is 1 + Exponential(mean 0.1); 2000 steps. Mean worker time 1.099–1.100 for every K; mean synchronous step (the max): K = 8: 1.271; K = 64: 1.476; K = 512: 1.681. With one worker 1.5× slower at K = 64: 1.668. Check: for exponential jitter the expected max is 1 + 0.1·H_K (H_K the K-th harmonic number): H_8 = 2.718 → 1.272; H_64 ≈ 4.744 → 1.474; H_512 ≈ 6.816 → 1.682.
3. **Stale asynchronous updates** on a synthetic least-squares problem (2000 × 20, batch 32), counting updates until the excess loss is below 0.01 (checked every 10 updates): with lr 0.02, τ = 0: 630; τ = 8: 620; τ = 32: 620; τ = 64 and 128: diverged. With lr reduced to 0.02·16/τ for τ > 16: τ = 32 (lr 0.01): 1200; τ = 64 (0.005): 2390; τ = 128 (0.0025): 4730. Reading: mild staleness is harmless here, larger staleness makes the same step size unstable, and the smaller step needed for stability makes convergence roughly proportionally slower.
4. **Combining axes**, n = 512 GPUs, t = 8, B = 1024, b = 1: p = 1: d = 64, m = 16, bubble 0.000, model share 1/8; p = 2: d = 32, m = 32, 0.031; p = 4: d = 16, m = 64, 0.047; p = 8: d = 8, m = 128, 0.055; p = 16: 0.059; p = 32: 0.061; p = 64: d = 1, m = 1024, 0.062, model share 1/512. Reading: more pipeline stages shrink each GPU's share of the model but raise the idle fraction; check p = 8: 7/128 = 0.0547.

Thread note: the example must be run with one BLAS thread (as CI does); with many threads on a laptop it is slow (~17 s) though the output is identical.

## Exercises (with answers)

1. **Understanding.** Name the two reasons Narayanan et al. give for training on many GPUs, and say which axis of parallelism addresses each. — Memory: the model does not fit on one GPU → tensor and pipeline parallelism split the model. Time: too many operations (≈288 V100-years for GPT-3) → data parallelism (and model parallelism) spread the work. Data parallelism alone cannot fix memory because each worker holds the full model.
2. **Hand calculation.** Using the example's model (T_f = 1, T_b = 2, G/β = 0.03, α = 2·10⁻⁵), compute speedup and efficiency at K = 64 without and with overlap. — C = 2·63/64·0.03 + 126·2·10⁻⁵ = 0.05906 + 0.00252 = 0.06158. No overlap: 3/64 + 0.06158 = 0.10846 s → S = 27.7, E = 0.43. Overlap: 1/64 + max(0.03125, 0.06158) = 0.07721 s → S = 38.9, E = 0.61.
3. **Boundary/counterexample.** "Asynchronous updates remove stragglers, so they are always faster." — No. They remove waiting (Li: idle time 50% → 1.7% from τ = 0 to τ = 16) but stale gradients slow convergence: Li's computing time grew nearly linearly with τ and τ = 8 was best; in the example τ = 64 diverged at lr 0.02 and needed 2390 instead of 630 updates at a safe step size. Also, Narayanan et al. kept strict synchronous semantics.
4. **Transfer/method choice.** 512 GPUs in 8-GPU servers; the model needs at least 16 GPUs' memory; batch 1024. Choose (p, t, d). — Takeaway #1: t = 8 (one server). Takeaway #2: smallest t·p that fits: p = 2 → d = 32, m = 32, bubble 1/32 ≈ 0.031. Larger p (e.g. 8) would also fit but raises the bubble to 0.055 and needs more point-to-point traffic for no gain.
5. **Evidence judgment (stragglers).** With 1 + Exp(0.1) jitter, a synchronous step costs 1.271 at K = 8 and 1.681 at K = 512 though the average worker takes 1.10. What fraction of worker time is idle at K = 512? Name two remedies from the sources. — 1 − 1.100/1.681 ≈ 0.35. Remedies: relaxed or bounded-delay consistency (Li §3.5), backup copies of slow work portions and small work units (Dean §4.2 Sandblaster), or dropping/replacing slow workers (Li mentions terminating the slowest workers as an option — only mentioned in passing; avoid relying on it).

## Chinese terminology

| English | 中文 |
|---|---|
| distributed training | 分布式训练 |
| worker / device | 工作节点 / 设备 |
| data parallelism | 数据并行 |
| model parallelism | 模型并行 |
| tensor (intra-layer) parallelism | 张量并行（层内并行） |
| pipeline parallelism | 流水线并行 |
| microbatch | 微批次 |
| pipeline bubble / flush | 流水线气泡 / 流水线清空 |
| model replica | 模型副本 |
| synchronous / asynchronous update | 同步更新 / 异步更新 |
| parameter server | 参数服务器 |
| shard | 分片 |
| stale gradient; staleness | 陈旧梯度；陈旧度 |
| bounded delay consistency | 有界延迟一致性 |
| bulk synchronous (BSP) | 整体同步（BSP） |
| straggler | 掉队者（拖后腿的节点） |
| all-reduce | 全归约（all-reduce） |
| ring all-reduce | 环形全归约 |
| point-to-point communication | 点对点通信 |
| overlap computation with communication | 计算与通信重叠 |
| speedup / scaling efficiency | 加速比 / 扩展效率 |
| bandwidth / latency | 带宽 / 延迟 |
| throughput | 吞吐量 |
| strict optimizer semantics | 严格的优化器语义 |
| checkpoint | 检查点 |

## Pitfalls for the writer

- Narayanan et al. call their combination "PTD-P"; the phrase "3D parallelism" is not in the parts read. Say "this article calls the combination of the three axes 3D parallelism for short".
- The 52%-of-peak and 502 PFLOP/s numbers are for one cluster (Selene, DGX A100, InfiniBand) and one model family; do not generalize.
- The 288-years figure is the paper's estimate, not a measurement.
- Dean et al.'s "async works remarkably well" is empirical; they explicitly say there is little theoretical grounding. Keep the hedge.
- Li's idle-time and τ numbers are for one workload (sparse logistic regression); "τ = 8 was best" is for that workload.
- The example's step times, bandwidth and jitter are invented; the straggler numbers depend on the exponential jitter assumption.
- Do not explain ZeRO, FSDP, all-reduce algorithms or checkpointing in depth: they are later topics (inline code).
- Narayanan's ZeRO-3 comparison (70%) used ZeRO-3 without model parallelism; leave it out or keep that qualifier.
