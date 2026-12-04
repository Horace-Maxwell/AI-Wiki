# pipeline-parallelism — fact sheet (batch 017)

## Scope

**This article answers:** what pipeline parallelism is (cutting a network's layers into consecutive groups called stages, one per device, and passing activations forward and gradients backward between neighbours); why naive model parallelism leaves most devices idle; how GPipe splits a mini-batch into micro-batches and applies one synchronous update per mini-batch, and what the remaining idle time (the bubble) costs, $(p-1)/(m+p-1)$ of the wall-clock time for $p$ equal stages and $m$ micro-batches; how PipeDream's one-forward-one-backward (1F1B) schedule keeps at most about $p$ micro-batches in flight, why asynchronous pipelining needs weight stashing, and how PipeDream-Flush keeps 1F1B's memory benefit with strict synchronous semantics; how Narayanan et al.'s interleaved schedule divides the bubble by the number of model chunks per device at the cost of more communication; why activation recomputation is usually needed and what it costs; and how pipeline parallelism combines with tensor and data parallelism.

**Neighbouring topics (catalogue IDs):**
- `tensor-parallelism` (sibling in this pair; inline code until published): splitting each layer's matrices; owns Megatron's column/row split, sequence parallelism. Here only the "TP inside a server, PP across servers" rule.
- `distributed-training` (overview) and `data-parallelism` (being written in parallel; inline code): replicating the model; here only how DP combines with PP.
- `zero-optimization`, `fsdp` (later; inline code): sharding state across data-parallel ranks.
- `checkpoint-recovery` (later; inline code): saving training state for fault tolerance. Not to be confused with activation checkpointing.
- Published, link: `activation-checkpointing` (recomputation in general; here only how it interacts with pipelines), `gradient-accumulation` (summing gradients over micro-batches), `minibatches`, `backpropagation`, `forward-pass`, `batch-normalization` (micro-batch statistics issue), `transformer`, `gpu-computing`, `parallel-computing`, `sgd`.

## Kind and level

`engineering`, level `advanced`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `huang-gpipe-2019-scoped-017` | Y. Huang, Y. Cheng, A. Bapna, O. Firat, M. X. Chen, D. Chen, H. Lee, J. Ngiam, Q. V. Le, Y. Wu, Z. Chen, "GPipe: Easy Scaling with Micro-Batch Pipeline Parallelism", arXiv 1811.06965v5 (25 Jul 2019; v1 16 Nov 2018; NeurIPS 2019 under the title "GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism"). PDF via pdftotext. Read in full: abstract, §1, §2 (2.1 interface, 2.2 algorithm, 2.3 performance optimisation), §3 performance analyses with Tables 1–3, §4 image classification with Table 4, §5 multilingual translation incl. Table 5, §6 design features and trade-offs, §7 conclusion. Not read: supplementary material, figure contents beyond captions. |
| `narayanan-pipedream-sosp-2019-scoped-017` | D. Narayanan, A. Harlap, A. Phanishayee, V. Seshadri, N. R. Devanur, G. R. Ganger, P. B. Gibbons, M. Zaharia, "PipeDream: Generalized Pipeline Parallelism for DNN Training", SOSP '19, doi 10.1145/3341301.3359646. PDF hosted on M. Zaharia's Berkeley page, via pdftotext. Read: abstract, §1, §2 (2.1–2.3), §3 (3.1 partitioning incl. profiler and dynamic program, 3.2 work scheduling incl. NOAM and 1F1B-RR, 3.3 effective learning incl. weight stashing, vertical sync, staleness formulas, memory overhead), §4 implementation, §5.4 microbenchmarks (memory footprint, communication overhead, effect of pipeline depth, comparison to GPipe), §6 conclusion. Skimmed only: §5.1–5.3 (setup, comparison to data parallelism, Table 1 headline speedups). Not read: figure contents beyond captions. The earlier arXiv preprint 1806.03377 (Harlap et al. 2018) was downloaded but not read and is not cited. |
| `narayanan-megatron-ptdp-2021-scoped-017` | D. Narayanan, M. Shoeybi, J. Casper, P. LeGresley, M. Patwary, V. Korthikanti, D. Vainbrand, P. Kashinkunti, J. Bernauer, B. Catanzaro, A. Phanishayee, M. Zaharia, "Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM", SC '21; arXiv 2104.04473v5 (23 Aug 2021). PDF via pdftotext. Read: abstract, §1, §2 (2.1, 2.2.1, 2.2.2, 2.3), §3 (3.1–3.5), §4 (4.1, 4.2), §5 (5.1–5.9 text), §6 related work. Not read: appendix, §7 beyond its heading. Locators use section numbers. |
| `korthikanti-activation-recomputation-2022-scoped-017` | V. Korthikanti et al., "Reducing Activation Recomputation in Large Transformer Models", arXiv 2205.05198v1 (10 May 2022). PDF via pdftotext. Read: abstract, §1–§7 main text, Tables 1–5. Not read: Appendices A–C. Used here only for §4.2.3 (first pipeline stage stores p micro-batches; interleaving factor), §5 (full recomputation stores 2sbh per layer; 30–40% overhead) and §1. |

The data.json row for `narayanan-megatron-ptdp-2021-scoped-017` is copied identically from the sibling `distributed-training` folder (same ID, same paper and version); this topic's own locators are in data.json `sourceChecks`.

Not read (do not cite): PipeDream-2BW / "Memory-Efficient Pipeline-Parallel DNN Training" (Narayanan et al. 2020, arXiv 2006.09503; PipeDream-Flush is described here only as Narayanan et al. 2021 describe it), TeraPipe, PipeMare, DAPPLE, DeepSpeed pipeline docs, Chen et al. 2016 (sublinear memory; the published `activation-checkpointing` article covers it), torchgpipe.

## Key claims

1. GPipe is a pipeline-parallelism library for any network that can be written as a sequence of layers; consecutive layers are grouped into cells (partitions), and each cell is placed on a separate accelerator. [huang abstract, p. 1; §1, p. 2; §2.1, p. 3]
2. Naive model parallelism, where one batch moves through the partitions one at a time, leaves devices severely under-utilised because of the sequential dependency (Fig. 2b); PipeDream makes the same point: with one minibatch active, at most one GPU is active at a time. [huang Fig. 2 caption, p. 3; pipedream §3, p. 4]
3. GPipe divides each mini-batch of size N into M equal micro-batches that are pipelined through the K accelerators; in the backward pass each micro-batch's gradients use the same parameters as its forward pass; gradients from all M micro-batches are accumulated and applied once at the end of the mini-batch. [huang §2.2, p. 3]
4. Because the update is synchronous, GPipe's gradient updates are consistent regardless of the number of partitions. [huang §1, p. 2; §7, p. 9]
5. GPipe's partitioner minimises the variance of the estimated per-cell costs to balance the pipeline; imbalanced layers (e.g. AmoebaNet) lead to sub-linear speedup. [huang §2.2, p. 3; §2.3, p. 4; §3, p. 5]
6. GPipe supports re-materialization: each accelerator stores only the activations at partition boundaries and recomputes its cell's forward function during the backward pass, reducing peak activation memory to O(N + (L/K) × (N/M)), versus O(N × L) without re-materialization and partitioning. [huang §2.3, p. 4]
7. GPipe calls the idle time per accelerator the bubble overhead, O((K − 1)/(M + K − 1)) amortised over M micro-steps, and found it negligible when M ≥ 4K, partly because recomputation in the backward pass can be scheduled earlier. [huang §2.3, p. 4]
8. GPipe communicates only activation tensors at partition boundaries; on P100 GPUs without NVLink (transfers through PCIe and the host), with M = 32, going from 2 to 8 partitions gave 2.7× speedup for AmoebaNet-D(18,128) and 3.3× for a 24-layer Transformer. [huang §2.3, p. 4; §3, Table 3, p. 5]
9. In GPipe's Table 2 (TPUs), Transformer-48 with K = 8 partitions has normalised throughput 1.3 at M = 1, 4.8 at M = 4 and 6.3 at M = 32; with M = 1 there is effectively no pipeline parallelism and only one device computes at a time. [huang §3, Table 2, p. 5]
10. GPipe assumes a single layer fits in one accelerator's memory, and micro-batch splitting complicates layers that compute across the batch, such as BatchNorm, which uses micro-batch statistics in training. [huang §6, pp. 8–9; §2.2, p. 3]
11. With 128 partitions on Cloud TPUv3, GPipe scaled a Transformer to 83.9B parameters, 298× what fits on a single accelerator; it trained a 6B-parameter, 128-layer multilingual translation Transformer. [huang §3, p. 5; abstract]
12. PipeDream: DNN training is bi-directional, so naive pipelining can mismatch the weight versions used in the forward and backward passes, or need frequent pipeline flushes that lower hardware efficiency. [pipedream abstract, p. 1; §1, p. 1]
13. In PipeDream a stage is a group of consecutive layers on one worker; the steady-state throughput of the pipeline is the throughput of its slowest stage, so PipeDream profiles each layer and uses dynamic programming to partition layers into balanced stages, possibly replicating a stage with data parallelism. [pipedream §1, p. 2; §3.1, pp. 5–6]
14. PipeDream's startup phase admits NUM_OPT_ACTIVE_MINIBATCHES (NOAM) = ⌈workers / replicas of the input stage⌉ minibatches; in steady state each stage alternates one forward pass and one backward pass for different minibatches (1F1B). [pipedream §3.2, p. 6]
15. Without extra care, in a 4-stage PipeDream pipeline the forward pass of minibatch 5 on stage 1 uses weights after minibatch 1's update, while its backward pass comes after updates from minibatches 2, 3 and 4, giving invalid gradients. [pipedream §3.3, p. 7]
16. Weight stashing keeps one weight version per active minibatch; the forward pass uses the latest version and the backward pass reuses the same stashed version; it does not guarantee consistent versions across stages, which the optional vertical sync addresses. [pipedream §3.3, p. 7]
17. With weight stashing, stage 1's gradients use weights n steps delayed, stage 2's n − 1 steps, and so on; PipeDream's default semantics sit between single-worker minibatch SGD and synchronous data parallelism. [pipedream §3.3, pp. 7–8]
18. PipeDream argues its peak per-worker memory is on par with data parallelism: each of n workers holds 1/n of the weights, and admitting n inputs increases this by at most a factor of n. [pipedream §3.3, p. 8; §5.4, p. 12]
19. Pipelining communicates only activations and gradients between consecutive stages, peer-to-peer; PipeDream reports more than 85% less communication than data parallelism for some models (VGG-16, AWD LM). [pipedream §1, p. 1; §3, p. 5]
20. PipeDream reports reaching target accuracy up to 5.3× faster than data parallelism (image classification) and 1.7× faster than GPipe's approach; on GNMT-16 with the same partitions, GPipe at pipeline depth equal to NOAM was 55% and 71% slower on two clusters. [pipedream §1, p. 2; §5.4, p. 12]
21. Narayanan et al. (2021): to keep strict optimizer semantics, the pipeline is flushed at the end of every batch; the idle time at the start and end is the pipeline bubble; asynchronous or bounded-staleness schemes (PipeDream, PipeDream-2BW, PipeMare) avoid flushes but relax weight-update semantics. [narayanan2021 §2.2]
22. For GPipe's schedule, the bubble consists of p − 1 forward passes at the start and p − 1 backward passes at the end, t_pb = (p − 1)(t_f + t_b); the ideal batch time is t_id = m(t_f + t_b), so the bubble time fraction (relative to ideal time) is (p − 1)/m, and m ≫ p is needed. [narayanan2021 §2.2.1]
23. GPipe's schedule must keep stashed activations (or stage inputs, with recomputation) for all m micro-batches; PipeDream-Flush (warm-up, then 1F1B, then cool-down) has the same bubble but at most p micro-batches in flight, so it is much more memory-efficient when m ≫ p. [narayanan2021 §2.2.1]
24. Depending on the number of micro-batches, as much as 50% of time can be spent flushing the pipeline. [narayanan2021 §1]
25. Interleaved schedule: each device holds v model chunks (e.g. device 1 has layers 1, 2, 9, 10); the bubble time fraction becomes (1/v)(p − 1)/m; the number of micro-batches must be a multiple of p; communication increases by a factor of v. [narayanan2021 §2.2.2]
26. On GPT-3 175B on 96 GPUs, the interleaved schedule with the scatter/gather optimisation outperformed the default schedule, with the gap closing at larger batch sizes; without scatter/gather the default schedule was better at large batch sizes; the abstract cites throughput gains of 10+%. [narayanan2021 abstract; §5.3.2]
27. Activation recomputation runs the forward pass a second time just before the backward pass, storing only each stage's input activations; Narayanan et al. say it is required to train reasonably large models with pipeline parallelism; checkpointing every 1 or 2 transformer layers is usually optimal. [narayanan2021 §3.5]
28. For a 145B GPT model on 128 GPUs, recomputation lowered throughput by up to 33% at small batch sizes, but enabled larger batches whose throughput was up to 2× the best without recomputation, thanks to a smaller bubble. [narayanan2021 §5.6]
29. The micro-batch size trades arithmetic efficiency against bubble size: batch time ≈ (b′/b + p − 1)(t_f(b) + t_b(b)); the best value is model-dependent (e.g. 2 for a 91B model, 4 in one estimate). [narayanan2021 §3.4; §5.5]
30. Pipeline parallelism uses cheaper point-to-point communication and can span servers; Narayanan et al. advise tensor parallelism up to the GPUs per server and pipeline parallelism across servers, and note pipeline parallelism alone can scale only to as many devices as the model has layers. [narayanan2021 §3.2 Takeaway #1; §5.4.1; §6]
31. Korthikanti et al.: with the 1F1B schedule the first stage must store activations for p micro-batches, i.e. L layers' worth regardless of p; the interleaved schedule multiplies this by (1 + (p − 1)/(p·m_i)), where m_i is the number of interleaving stages. [korthikanti §4.2.3, p. 8]
32. Korthikanti et al.: full activation recomputation (storing only each layer's input, 2sbh bytes per layer) adds 30–40% execution-time overhead in their runs; without recomputation a layer stores about sbh(34 + 5as/h) bytes. [korthikanti §1, p. 2; §4.1, p. 4; §5, pp. 8–9]
33. Narayanan et al. combine pipeline (with flushes and interleaving), tensor and data parallelism to run training iterations of a 1-trillion-parameter GPT model at 502 PFLOP/s on 3,072 A100 GPUs. [narayanan2021 abstract; §1]

## Equations

Symbols: $p$ number of stages (devices in the pipeline), $m$ micro-batches per batch, $t_f$, $t_b$ forward and backward time of one micro-batch on one stage (stages assumed equal), $v$ model chunks per device in the interleaved schedule, $T$ wall-clock time of one batch.

$$T=(m+p-1)\,(t_f+t_b)$$

$$\beta=\frac{(p-1)(t_f+t_b)}{(m+p-1)(t_f+t_b)}=\frac{p-1}{m+p-1}$$

$$\frac{t_{pb}}{t_{id}}=\frac{p-1}{m},\qquad \frac{t_{pb}^{\mathrm{int}}}{t_{id}}=\frac{1}{v}\cdot\frac{p-1}{m}$$

Readings: (1) the first micro-batch needs $p-1$ extra steps to reach the last stage and the last backward needs $p-1$ extra steps to return, so a batch takes $m+p-1$ slots of length $t_f+t_b$ instead of $m$. (2) The share of all device time that is idle is $\beta$; it depends only on $p$ and $m$, and falls towards zero as $m$ grows. (3) Narayanan et al. measure the bubble against the ideal time instead of the total time, giving $(p-1)/m$; interleaving $v$ chunks per device divides it by $v$. The two forms describe the same idle time: $\beta = x/(1+x)$ with $x=(p-1)/m$.

## Worked example (example.py, stdlib only, < 1 s)

A discrete-event simulator: each stage is a device; forward takes 1 unit, backward 2 units (as in the papers' figures); communication is free; each device runs its operations in the order its schedule prescribes, starting each as soon as the device is free and its dependency (previous stage's forward, next stage's backward) is done. Times are exact fractions. Schedules: GPipe (all forwards then all backwards), 1F1B with a flush (PipeDream-Flush order: warm-up p − 1 − s forwards on stage s, then alternate), interleaved 1F1B with v = 2 chunks (each chunk takes half the time).

Printed numbers to quote:
- Part 1 (p = 4, m = 8): GPipe makespan 33, bubble 0.273, peak stored activations per stage [8, 8, 8, 8]; 1F1B makespan 33, bubble 0.273, peak [4, 3, 2, 1]. ASCII timelines printed.
- Part 2 (p = 4): bubble fraction for m = 1, 2, 4, 8, 16, 32, 64: formula (p−1)/(m+p−1) = 0.750, 0.600, 0.429, 0.273, 0.158, 0.086, 0.045; GPipe and 1F1B simulations equal the formula in every row. Interleaved v = 2 (m multiple of 4): 0.273 (m=4), 0.158 (8), 0.086 (16), 0.045 (32), 0.023 (64). Narayanan's ratio (p−1)/m: 3.000, 1.500, 0.750, 0.375, 0.188, 0.094, 0.047. Peak stored activations on stage 1: GPipe = m (1, 2, 4, 8, 16, 32, 64); 1F1B = 1, 2, 4, 4, 4, 4, 4; interleaved (in full-stage units) 4.0 at m = 4, 5.5 for m ≥ 8.
- Interleaved check: v = 2, m = 8: bubble 0.158 = (p−1)/(v·m+p−1); peak 5.5 = Korthikanti's p + (p−1)/v.
- Part 3 (PipeDream-style 1F1B, p = 4, update after every backward): for micro-batch 5, updates applied before its forward / before its backward / in between: stage 1: 1/4/3; stage 2: 2/4/2; stage 3: 3/4/1; stage 4: 4/4/0; weight versions to stash 4, 3, 2, 1.
- Part 4 (p = 4, m = 32, 1F1B): storing activations makespan 105 (3 units per micro-batch), recomputing in backward makespan 140 (4 units), bubble 0.086 in both. One stage of 12 GPT-3-sized layers (s = 2048, h = 12288, a = 96, no tensor parallelism): all activations 32.1 GiB per micro-batch versus 0.56 GiB for layer inputs only, ratio 57×.

Readings: the simulated bubble matches $(p-1)/(m+p-1)$ exactly for both GPipe and 1F1B; 1F1B does not shrink the bubble but caps stored micro-batches at p on the first stage (4 instead of 32 at m = 32). Interleaving with v = 2 cuts the bubble (0.273 to 0.158 at m = 8) at the cost of 1.5 more stored stages on stage 1 and twice as many boundary transfers. Part 3 reproduces PipeDream's "minibatch 5" example. Part 4: recomputation leaves the bubble fraction unchanged but makes every micro-batch 4/3 as long (105 to 140, +33%), in exchange for storing 57× less per micro-batch (Korthikanti's formulas, toy configuration).

## Exercises (with answers)

1. (Understanding) GPipe and 1F1B-with-flush give the same bubble in the simulation (0.273 at p = 4, m = 8). What does 1F1B gain, then? — Memory. GPipe runs all m forwards before any backward, so every stage holds activations for all m micro-batches (8 in Part 1, 32 at m = 32). 1F1B starts each micro-batch's backward as soon as possible, so stage s holds at most p − s + 1 (4, 3, 2, 1). Narayanan et al.: same bubble, at most p micro-batches in flight.
2. (Hand calculation) p = 8, m = 32, equal stages. Compute the bubble as a share of total time and relative to ideal time, and with interleaving v = 2. — β = 7/39 ≈ 0.179; ratio 7/32 ≈ 0.219. Interleaved: ratio 7/64 ≈ 0.109, share 7/(64 + 7) = 7/71 ≈ 0.099. Stored micro-batches on stage 1: GPipe 32, 1F1B 8.
3. (Boundary/counterexample) The formula says a 4-stage pipeline with m = 1 is idle 75% of the time. What else breaks the formula's promise even with large m? — Unequal stages: throughput is set by the slowest stage (PipeDream §3.1), so if one stage takes twice as long, the others wait on it and the bubble formula, which assumes equal t_f and t_b, underestimates idle time; GPipe's AmoebaNet scaled sub-linearly for this reason. Also, layers with batch statistics (BatchNorm) see micro-batch statistics, and a layer too large for one device cannot be placed at all.
4. (Evidence judgment) GPipe says the bubble was negligible when M ≥ 4K. For K = 4, M = 16, the formula gives 0.158. Is that a contradiction? — Not necessarily. 0.158 is the idealised idle share for equal stages with no overlap. GPipe's statement is an empirical observation that also credits scheduling the recomputation early (during what would be idle time) and reports normalised throughput, not idle share. The formula still says idle time falls only as 1/m, so "negligible" depends on the setting.
5. (Transfer/method choice) A model does not fit in one 8-GPU server; servers are linked by slower InfiniBand; memory is tight. Which parallelism goes where, and which schedule? — Tensor parallelism inside each server, pipeline parallelism across servers (only boundary activations, point-to-point), data parallelism for more throughput. Use 1F1B with flush (bounded memory) or interleaved 1F1B if the bubble is large and the network can carry v times more boundary traffic; keep m a good multiple of p; add activation recomputation if activations still do not fit, accepting about 33% more compute.

## Chinese terminology

| English | 中文 |
|---|---|
| pipeline parallelism (catalogue title) | 流水线并行 |
| pipeline model parallelism / inter-layer model parallelism | 流水线模型并行 / 层间模型并行 |
| stage / partition / cell | 阶段 / 分区 / 单元（cell） |
| micro-batch / mini-batch | 微批次 / 小批量 |
| pipeline bubble | 流水线气泡 |
| pipeline flush | 流水线清空（flush） |
| bubble time fraction | 气泡时间占比 |
| schedule | 调度 |
| one-forward-one-backward (1F1B) | 一前一后（1F1B）调度 |
| warm-up / steady state / cool-down | 预热 / 稳态 / 收尾 |
| interleaved schedule, model chunk | 交错调度，模型块 |
| weight stashing | 权重暂存 |
| vertical sync | 纵向同步（vertical sync） |
| weight version / staleness | 权重版本 / 陈旧度 |
| synchronous update / asynchronous | 同步更新 / 异步 |
| activation recomputation / re-materialization | 激活重计算 / 重物化 |
| point-to-point communication | 点对点通信 |
| load balancing / slowest stage | 负载均衡 / 最慢阶段 |
| gradient accumulation | 梯度累积 |
| tensor parallelism / data parallelism | 张量并行 / 数据并行 |
| throughput | 吞吐量 |

## Pitfalls for the writer

- $(p-1)/(m+p-1)$ is the idle share of total time (GPipe's O-expression, our simulation); Narayanan et al.'s $(p-1)/m$ is idle time divided by ideal time. State which one each number is.
- 1F1B (with flush) does not reduce the bubble; it reduces stored activations. The interleaved schedule reduces the bubble.
- PipeDream (2019) is asynchronous: no flushes, weight stashing, staleness. PipeDream-Flush is the synchronous variant used by Megatron; it was introduced in a 2020 paper not read here, so describe it only as Narayanan et al. 2021 describe it.
- GPipe's "negligible when M ≥ 4K" is an empirical claim; do not present it as following from the formula.
- GPipe's Table 1 header says "NVIDIA GPUs (8GB each)" while the text says Cloud TPUv2 with 8 GB for AmoebaNet; avoid quoting that table's hardware.
- Activation recomputation's cost in the simulation (+33%) assumes backward = 2 × forward and one extra forward; Narayanan et al. report "up to 33% lower throughput" at small batch sizes, Korthikanti et al. 30–40% overhead. Do not merge into one universal number.
- The simulator ignores communication time and assumes equal stages; it is a timing model, not a measurement.
- Speedups (5.3×, 1.7×, 55%/71%) are PipeDream's own experiments on their hardware and models.
- `checkpoint-recovery` (saving training state) is different from activation checkpointing.
