# data-parallelism — fact sheet (batch 017)

## Scope

**This article answers:** what data parallelism is (every worker holds a full copy of the model, the batch is split across workers, gradients are averaged so all copies stay identical); why synchronous data parallelism is mathematically the same as single-device mini-batch SGD with the large global batch; the implementation details that make or break that equivalence (normalize by the total batch, one shared shuffle, batch-normalization statistics, unequal shards); the linear scaling rule and gradual warmup of Goyal et al. 2017 and where it breaks; how PyTorch DistributedDataParallel (DDP) makes it fast with gradient bucketing, overlap of communication with the backward pass and optional skipped synchronization (Li et al. 2020); and what large batches do to generalization and training steps (Keskar et al. 2017 sharp minima; Shallue et al. 2019 perfect scaling, diminishing returns, maximal data parallelism; tuning and compute budgets).

**Neighbouring topics (catalogue IDs):**
- `distributed-training` (sibling 017 draft, inline code until published): the overview of the three axes, synchronous vs asynchronous updates, parameter servers and stragglers.
- Later 017 topics, unpublished (inline code): `all-reduce` (the collective that sums gradients), `zero-optimization` and `fsdp` (shard optimizer state, gradients and parameters instead of replicating them), `tensor-parallelism`, `pipeline-parallelism`, `checkpoint-recovery`.
- Published and linkable: `sgd`, `minibatches`, `warmup`, `learning-rate-schedules`, `gradient-accumulation`, `batch-normalization`, `momentum`, `adam`, `generalization`, `loss-landscapes`, `sam-optimization`, `logistic-regression`, `gpu-computing`, `parallel-computing`, `backpropagation`, `hyperparameter-search`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `goyal-large-minibatch-v1` (existing row, reused unchanged) | P. Goyal, P. Dollár, R. Girshick, P. Noordhuis, L. Wesolowski, A. Kyrola, A. Tulloch, Y. Jia, K. He, "Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour", arXiv:1706.02677v1 (8 Jun 2017), 12 pp., pdftotext. Read the body pp. 1–11: abstract, §1, §2 (2.1 linear scaling rule and interpretation, 2.2 constant and gradual warmup, 2.3 batch normalization), §3 (weight decay, momentum correction, gradient aggregation, data shuffling; Remarks 1–4), §4 (4.1 allreduce, 4.2 software, 4.3 hardware incl. bandwidth estimate), §5.1–5.5 (settings, Table 1, optimization vs generalization, Figure 1 minibatch-size curve, Tables 2–3, ImageNet-5k, timings) and figure captions. Not read: §6 and references beyond spot checks. Displayed equations (3)–(4) were garbled by text extraction; their content is restated from the surrounding text. |
| `li-pytorch-ddp-2020-scoped-017` | S. Li, Y. Zhao, R. Varma, O. Salpekar, P. Noordhuis, T. Li, A. Paszke, J. Smith, B. Vaughan, P. Damania, S. Chintala, "PyTorch Distributed: Experiences on Accelerating Data Parallel Training", arXiv:2006.15704v1 (28 Jun 2020), 14 pp., pdftotext. Read §1, §2 (2.1–2.3: PyTorch, data parallelism vs parameter averaging, AllReduce), §3 (3.1 API, 3.2.1–3.2.4 naive solution, gradient bucketing, overlap with Algorithm 1, gradient accumulation / no_sync, 3.3 collective backends), §4 (4.1–4.2 Python front end, reducer: bucket mapping, hooks, 25 MB default), §5 (5.1 latency breakdown, 5.2 bucket size, 5.3 scalability incl. skipping synchronization and convergence), §6 (lessons and ideas) and §7 related work opening. Not read: references; figures only via captions and text. The paper also appeared at VLDB 2020; only the arXiv v1 text was read. |
| `keskar-large-batch-2017-scoped-017` | N. S. Keskar, D. Mudigere, J. Nocedal, M. Smelyanskiy, P. T. P. Tang, "On Large-Batch Training for Deep Learning: Generalization Gap and Sharp Minima", ICLR 2017, arXiv:1609.04836v2 (9 Feb 2017), 16 pp., pdftotext. Read pp. 1–9: abstract, §1 (incl. notation), §2 (2.1 main observation, 2.2 numerical evidence: Tables 1–4, Metric 2.1), §3 (success of small-batch methods, warm-starting), §4 discussion and conclusion; Appendix B network descriptions skimmed for the C1/F2 names. Not read: Appendices A, C (performance model), D, E (attempted remedies) beyond the main-text summary. |
| `shallue-data-parallelism-2019-scoped-017` | C. J. Shallue, J. Lee, J. Antognini, J. Sohl-Dickstein, R. Frostig, G. E. Dahl, "Measuring the Effects of Data Parallelism on Neural Network Training", JMLR 20 (2019) 1–49, arXiv:1811.03600v3 (19 Jul 2019), pdftotext. Read §1 (1.1 questions, 1.2 contributions), §2 (definitions, SGD and momentum, effective learning rate, terminology), §3.1 (related work on steps vs batch size, first part), §4 intro and §4.1–4.8 (steps-to-result curves, momentum, data set, label smoothing, learning-rate/momentum scaling, compute budgets), §5 discussion. Not read: §3.2–3.3 in full, §4.2–4.5 details beyond headings and captions, §6, appendices. |

Not read: Krizhevsky 2014 (one weird trick), Hoffer et al. 2017, Smith & Le 2018, McCandlish et al. 2018, LARS/LAMB, Horovod.

## Key claims

1. Synchronous distributed SGD divides each SGD minibatch over a pool of workers; for it to be efficient the per-worker workload must be large, which forces a larger total minibatch. [Goyal abstract, §1]
2. Data parallelism replicates the model on every worker, each replica computes gradients on its own part of the data, and gradients are communicated every iteration to keep the replicas consistent. [Li 2020 abstract, §2.2]
3. PyTorch DDP guarantees equivalence with local training by starting all replicas from the same state (broadcast at construction) and giving them the same averaged gradients after every backward pass; each process then runs its own optimizer step to the same result. [Li 2020 §3, §3.2.1]
4. Parameter averaging (averaging parameters after local optimizer steps) is not mathematically equivalent to local training, especially with optimizers that keep state such as momentum, and it cannot overlap computation with communication. [Li 2020 §2.2]
5. All-reduce takes an equal-sized tensor from every process, applies an operation such as sum, and returns the same result to all; because it cannot start until all processes join, it is a synchronized communication, unlike the point-to-point communication of parameter servers. [Li 2020 §2.3]
6. Linear scaling rule: when the minibatch size is multiplied by k, multiply the learning rate by k, keeping other hyperparameters fixed. [Goyal §2.1]
7. Interpretation: k SGD steps with minibatches B_j and learning rate η equal one step with their union and learning rate kη only if the gradients barely change over those k steps (∇l(x, w_t) ≈ ∇l(x, w_{t+j})); this assumption often fails. [Goyal §2.1]
8. The rule fails in two cases: early in training when the network changes rapidly, and beyond some batch size where accuracy degrades quickly (about 8k images for ResNet-50 on ImageNet). [Goyal §2.1]
9. Gradual warmup: start at the small-batch rate η and raise it by a constant amount each iteration until it reaches kη after 5 epochs. Constant warmup (5 epochs at η, then jump to kη) was not enough for large k: training error spiked after the switch. [Goyal §2.2, §5.2]
10. With gradual warmup, ResNet-50 with batch 8192 on 256 GPUs reached 23.74% ± 0.09 top-1 validation error versus 23.60% ± 0.12 for the batch-256 baseline (5 runs); without warmup the error was about 1.2% higher, attributed to about 2.1% higher training error. Training took one hour. [Goyal abstract, Table 1, §5.2]
11. Validation error stayed stable from batch 64 to 8k and rose beyond; beyond 64k training diverged under linear scaling. Batches of 12k and above were simulated on one server with gradient accumulation, which the authors verified gives equivalent results. [Goyal §5.3, Fig. 1, footnote 5]
12. Goyal et al. conclude that, at least on ImageNet, optimization difficulty rather than poor generalization is the main issue with large minibatches. [Goyal §1, §5.2]
13. Implementation pitfalls: scaling the loss is not the same as scaling the learning rate when weight decay is present (Remark 1); apply momentum correction after changing the learning rate in the variant that folds η into the momentum buffer (Remark 2); normalize the per-worker loss by the total minibatch size kn, not the per-worker size n, because all-reduce sums (Remark 3); use one random shuffle per epoch divided among the k workers (Remark 4). [Goyal §3]
14. With batch normalization, the per-worker batch n defines the loss being optimized; Goyal et al. keep n = 32 per worker as k changes and compute BN statistics per worker, not across all workers, so the loss stays the same. [Goyal §2.3, §5.1]
15. Goyal et al. report about 90% scaling efficiency from 8 to 256 GPUs, using commodity Ethernet. [Goyal abstract, §4.3]
16. Collective communication is more efficient on large tensors; DDP therefore groups gradients into buckets and launches one all-reduce per bucket rather than one per parameter. [Li 2020 §3.2.2, Fig. 2]
17. Communicating all gradients in one all-reduce would prevent any overlap, since communication could start only after the backward pass; with smaller buckets, all-reduce runs concurrently with the backward pass. [Li 2020 §3.2.2–3.2.3]
18. Buckets are filled in the reverse order of model.parameters(), approximating the order in which gradients become ready in the backward pass; all processes must use the same bucket order or the reductions mismatch. [Li 2020 §3.2.3]
19. Bucket size is the key trade-off; the default is 25 MB, exposed as bucket_cap_mb, and applications should measure it. In the experiments on 16 GPUs, NCCL was fastest at 10–25 MB for ResNet-50 and at 50 MB for BERT, while Gloo preferred 5 MB. [Li 2020 §4.2, §5.2]
20. Overlap gave 38.0% and 35.2% speedups for ResNet-50 and BERT with NCCL, and 26.8% and 21.5% with Gloo; the gain is largest when computation and communication take about the same time. [Li 2020 §5.1]
21. DDP attains near-linear scalability on 256 GPUs when configured appropriately (abstract); in their shared-cluster measurements, 256 GPUs made each ResNet-50 iteration about twice as slow as local training, which they describe as a real scaling factor of 256 × 50% = 128. [Li 2020 abstract, §5.3]
22. Skipping gradient synchronization (no_sync, reducing every n iterations) cuts amortized latency — 38% and 57% speedups for ResNet-50 with NCCL and Gloo on 256 GPUs when synchronizing every 8 iterations — and the same mechanism supports gradient accumulation; its effect on convergence depends on the configuration. [Li 2020 §3.2.4, §5.3]
23. More than 60% of Facebook's production GPU hours in a sampled period (11 May–5 June 2020) were spent on DDP. [Li 2020 §1]
24. Keskar et al. observe a generalization gap with large batches: in their setup (ADAM, large batch = 10% of the training data, small batch = 256) training accuracy was similar but testing accuracy was lower, e.g. 80.04% vs 77.26% for the C1 network on CIFAR-10 and 64.02% vs 59.45% for F2 on TIMIT. [Keskar §2.2, Table 2]
25. They present numerical evidence that large-batch methods tend to converge to sharp minimizers (many large positive Hessian eigenvalues) and small-batch methods to flat ones, attributing the difference to gradient noise; their sharpness metric differed by one to two orders of magnitude. They call this evidence, not proof, and list it as an open question. [Keskar abstract, §2.1–2.2, §4]
26. The gap was not overfitting in the usual sense (no peak-then-decay of test accuracy), so early stopping would not close it; data augmentation, conservative training and adversarial training reduced but did not remove it. [Keskar §2.2, §4]
27. Warm-starting a large-batch method from a small-batch iterate after enough epochs improved its test accuracy, suggesting the small-batch phase finds a flat region first. [Keskar §3, Fig. 5]
28. Shallue et al. (35 workloads, 168,160 models) find the same shape everywhere: as batch size grows, the steps needed to reach a goal error first halve with every doubling (perfect scaling), then show diminishing returns, then stop falling (maximal data parallelism). [Shallue abstract, §1.2, §4.1, Fig. 1]
29. The perfect-scaling regime ended anywhere between batch sizes 2^4 and 2^13 depending on the workload, and the maximum useful batch size ranged from about 2^9 to 2^16. Momentum extended perfect scaling to larger batches than plain SGD. [Shallue §5, §4.4]
30. The best learning rate did not consistently follow linear or square-root scaling, sometimes even decreasing with batch size; Shallue et al. recommend re-tuning all optimization metaparameters when the batch size changes. [Shallue §1.2, §4.7, §5]
31. They found no evidence that larger batches necessarily degrade out-of-sample performance; much of the disagreement in the literature comes from tuning only at one batch size and from epoch versus step budgets (an epoch budget favors small batches, a step budget favors large ones). Additional regularization such as label smoothing may become important at large batches. [Shallue abstract, §4.6, §4.8, §5]

## Equations

Symbols: K workers; B the global minibatch, split into disjoint shards B_1…B_K of sizes n_k with Σ n_k = |B|; ℓ(x, w) the per-example loss; g the minibatch gradient; η learning rate; k the batch multiplier; t step; T_w warmup steps; ALPHA, BETA the toy all-reduce latency and per-MB cost.

$$g(w)=\frac{1}{|B|}\sum_{x\in B}\nabla\ell(x,w)=\sum_{k=1}^{K}\frac{n_k}{|B|}\,g_k(w),\qquad g_k(w)=\frac{1}{n_k}\sum_{x\in B_k}\nabla\ell(x,w)$$

$$w_{t+1}=w_t-\eta\,\frac{1}{K}\sum_{k=1}^{K}g_k(w_t)\quad\text{(equal shards)}$$

$$w_{t+k}=w_t-\frac{\eta}{n}\sum_{j=0}^{k-1}\sum_{x\in B_j}\nabla\ell(x,w_{t+j}),\qquad \hat w_{t+1}=w_t-\frac{\hat\eta}{kn}\sum_{j=0}^{k-1}\sum_{x\in B_j}\nabla\ell(x,w_t)$$

$$\eta_t=\eta+(k\eta-\eta)\,\frac{t}{T_w}\quad(t<T_w),\qquad \eta_t=k\eta\quad(t\ge T_w)$$

The first two equations are exact algebra (weighted average of shard means). The third restates Goyal §2.1's comparison; with η̂ = kη the two match when the gradients at w_{t+j} equal those at w_t. The fourth is Goyal's gradual warmup (linear ramp, in steps). The toy all-reduce cost in the example (ALPHA + BETA × bucket size) is described in prose only, not as a display equation; it is not from a source.

## Worked example (example.py, numpy only, about 0.4 s with one BLAS thread)

Synthetic logistic-regression data: n = 16384, d = 10, labels drawn from a logistic model with a steep slope. K workers simulated in one process.

1. **Equivalence.** Batch of 512 at random weights. Four equal shards, plain mean of shard gradients: max |diff| from the full-batch gradient 8.9e-16 (rounding). Uneven shards (256, 128, 64, 64), plain mean: 3.2e-02 (wrong). Size-weighted: 7.8e-16. Summing four shard gradients without dividing by K: norm ratio 4.00. 200 SGD steps (lr 0.5) with 4 workers vs one process on the same batches: max |w diff| 4.4e-16.
2. **Linear scaling, fixed 10 epochs**, base batch 16 and lr 0.05, k × batch with k × lr; warmup ramps from 0.05 to k·0.05 over the first 2 epochs. Final training loss (no warmup / warmup):
   - k = 1 (batch 16, lr 0.05, 10240 steps): 0.0730 / 0.0730.
   - k = 16 (256, 0.80, 640): 0.0729 / 0.0739.
   - k = 64 (1024, 3.20, 160): 0.0729 / 0.0742.
   - k = 256 (4096, 12.80, 40): 0.0709 / 0.0720.
   - k = 512 (8192, 25.60, 20): 0.1008 / 0.1530.
   Reading: linear scaling matches the small-batch loss with 256× fewer steps up to k = 256, then breaks at k = 512 (20 steps). In this convex toy warmup did not help: it never fixed k = 512 and slightly slowed the others. Warmup targets an early-phase problem this toy does not have; it cannot fix a final learning rate that is too large (consistent with the published `warmup` article).
3. **Why the rule is approximate.** k = 32 small steps (batch 16, lr 0.05) vs one step on their union with lr 32·0.05: distance between the two results divided by the length of the small-step path = 1.30 at w = 0, 0.24 after 3000 small steps of training. Reading: early, gradients change fast within 32 steps, so one big step lands far away (Goyal's early-training failure case); later the approximation is much better.
4. **Bucketing and overlap (toy timing model, ms).** 48 gradient tensors totalling 133.5 MB, backward compute 0.8 ms/MB = 106.8 ms, gradients ready in reverse order; an all-reduce costs 3.0 ms + 0.6 ms/MB, one at a time. One all-reduce after the backward pass: 189.9. Bucket caps: 0 MB (one all-reduce per tensor) 226.1; 1 MB 172.3; 5 MB 139.7; 25 MB 124.0; 100 MB 169.7. Reading: tiny buckets pay the per-message latency 48 times; one huge bucket cannot overlap; the middle wins (here 25 MB, which happens to equal DDP's default; that is a property of the made-up constants, not evidence for the default).

## Exercises (with answers)

1. **Understanding.** Why does DDP average gradients rather than parameters? — Averaged gradients plus identical starting states and identical optimizers keep replicas exactly equal to single-process training; parameter averaging is not equivalent, especially with momentum, and forces computation and communication into separate phases (Li §2.2).
2. **Hand calculation.** Shard gradients (scalar) g_1 = 0.8 on 256 examples, g_2 = 0.2 on 128, g_3 = −0.4 on 64, g_4 = 1.0 on 64. Full-batch gradient? Plain mean? — Weighted: (0.8·256 + 0.2·128 − 0.4·64 + 1.0·64)/512 = (204.8 + 25.6 − 25.6 + 64)/512 = 268.8/512 = 0.525. Plain mean: (0.8 + 0.2 − 0.4 + 1.0)/4 = 0.4. Wrong by 0.125. Fix: weight by shard size, or make shards equal.
3. **Boundary/counterexample.** Goyal's baseline: batch 256, lr 0.1. Linear scaling to batch 65536 gives lr 25.6. Should it work? — No: Goyal found error rises beyond 8k and training diverges beyond 64k under linear scaling; the rule is an approximation that holds only while gradients change little over k small steps. In the example, k = 512 broke too.
4. **Transfer/method choice.** You move from 8 to 64 GPUs keeping 32 examples per GPU. What do you change? — Global batch 256 → 2048 (k = 8). Start with lr × 8 and gradual warmup over a few epochs (Goyal), keep BN per-worker batch at 32, normalize the loss by the total batch (or average gradients), use one shared shuffle. Then check the training curve against the baseline early, and be ready to re-tune lr and momentum (Shallue: linear scaling is not reliable everywhere).
5. **Evidence judgment.** A team sees 2% lower test accuracy at batch 8192 than at 256 with the same epoch budget and learning rate tuned only at 256. Does this show large batches generalize worse? — Not by itself. Shallue: tuning only at one batch size and an epoch budget both favour the small batch. Re-tune at 8192 (lr, momentum, warmup, schedule), compare at matched steps or until convergence, and consider regularization such as label smoothing; Goyal matched accuracy at 8k on ImageNet once optimization was fixed. Keskar's sharp-minima evidence is from untuned ADAM runs with 10%-of-data batches.

## Chinese terminology

| English | 中文 |
|---|---|
| data parallelism | 数据并行 |
| replica | 副本 |
| worker / process | 工作节点 / 进程 |
| shard (of a batch) | 分片 |
| global (total) minibatch | 全局小批量 |
| per-worker batch | 每个节点的批量 |
| gradient averaging | 梯度平均 |
| all-reduce | 全归约（all-reduce） |
| parameter averaging | 参数平均 |
| linear scaling rule | 线性缩放规则 |
| gradual / constant warmup | 渐进预热 / 恒定预热 |
| momentum correction | 动量修正 |
| batch normalization statistics | 批量归一化统计量 |
| gradient bucketing; bucket | 梯度分桶；桶 |
| overlap communication with computation | 通信与计算重叠 |
| skip synchronization (no_sync) | 跳过同步（no_sync） |
| gradient accumulation | 梯度累积 |
| generalization gap | 泛化差距 |
| sharp / flat minimizer | 尖锐极小值点 / 平坦极小值点 |
| perfect scaling; diminishing returns; maximal data parallelism | 完美缩放；收益递减；最大数据并行 |
| steps to result | 达到目标所需步数 |
| metaparameter (hyperparameter) | 元参数（超参数） |
| label smoothing | 标签平滑 |
| epoch budget / step budget | 轮数预算 / 步数预算 |

## Pitfalls for the writer

- Equivalence is exact only for losses that are averages of independent per-example terms. Batch normalization breaks independence; Goyal keeps per-worker BN batches fixed to keep the loss the same.
- "Linear scaling rule" is an empirical guideline with stated failure cases; Shallue found no reliable learning-rate heuristic. Do not present it as a law.
- Goyal's "optimization, not generalization" is "at least on ImageNet"; Keskar's sharp-minima account is numerical evidence with untuned large batches. Present both with their conditions; Shallue partly reconciles them.
- Li 2020's "near-linear scalability" (abstract) and the "256 GPUs = 2× slower per iteration" measurement are both in the paper; present both.
- The example's warmup did not help; say so plainly, and that it says nothing about deep networks where Goyal found warmup necessary.
- The 25 MB optimum in the timing toy follows from invented constants.
- Do not explain all-reduce algorithms, ZeRO or FSDP here (later topics).
