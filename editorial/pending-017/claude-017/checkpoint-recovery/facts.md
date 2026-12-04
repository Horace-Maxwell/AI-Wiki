# checkpoint-recovery — fact sheet (batch 017)

## Scope

**This article answers:** what a training checkpoint must contain to resume after a failure (weights, optimizer state, step counter and schedule, random-number-generator state, data-loader position, and in distributed jobs every rank's shard); how often large jobs fail (Llama 3 405B, OPT-175B, Check-N-Run's cluster statistics); the checkpoint-interval trade-off and the first-order optimum (Young's formula as restated by Aupy et al.), with its assumptions; how asynchronous ("decoupled") and sharded checkpoints cut the pause (Check-N-Run, PyTorch Distributed Checkpoint); differential and quantized checkpoints; and what bit-identical resumption requires and where it stops being possible.

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `distributed-training`, `data-parallelism`, `all-reduce` is NOT yet published (inline code), `tensor-parallelism`, `pipeline-parallelism`, `random-seeds` (PRNG state), `sgd`, `momentum`, `adam`, `adamw`, `learning-rate-schedules`, `warmup`, `dropout`, `early-stopping` (choosing the best checkpoint — different meaning), `activation-checkpointing` (recomputing activations — a different technique that shares the word), `experiment-tracking`, `training-pipelines`, `mixed-precision`, `floating-point`, `agent-failure-recovery` (retries for agents; owns the alias "checkpoint and resume").
- Unpublished (inline code): `all-reduce`, `zero-optimization`, `fsdp`.
- Not covered: checkpointing for inference serving, elastic training frameworks in detail, Gemini (SOSP 2023) in-memory checkpointing (not read), CheckFreq (not read).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `aupy-checkpointing-prediction-2013-scoped-017` | G. Aupy, Y. Robert, F. Vivien, D. Zaidouni, "Checkpointing algorithms and fault prediction", arXiv:1302.3752v1 (15 Feb 2013). Read abstract, §1, §2 (framework: C, D, R, T, µ; fault predictor; fault rates incl. µ = µ_ind/N; waste objective) and §3 (revisiting Young and Daly; waste derivation, equations 1–13; validity conditions; cap T ≤ 0.27µ). Not read: §4 onward (predictions, simulations, related work, appendix). Young 1974 and Daly 2006 themselves were NOT read (no open copy reachable); their formulas are cited only as restated by Aupy et al. |
| `grattafiori-llama3-2024-scoped-017` | A. Grattafiori et al. (Llama Team, AI @ Meta), "The Llama 3 Herd of Models", arXiv:2407.21783v3 (PDF created 25 Nov 2024). Read §3.3.1 (Compute, Storage, Network paragraphs), Table 5 and §3.3.4 Reliability and Operational Challenges in full. Not read: rest of the 92-page paper except skimming §3.4.1. |
| `zhang-opt-2022-scoped-017` | S. Zhang et al., "OPT: Open Pre-trained Transformer Language Models", arXiv:2205.01068v4 (21 Jun 2022). Read §2.2 (training setup, last paragraph), §2.4 Training Efficiency, §2.5 Training Processes (hardware failures, loss divergences, other mid-flight changes). Not read: the released logbook, the rest of the paper. |
| `eisenman-check-n-run-2022-scoped-017` | A. Eisenman et al., "Check-N-Run: a Checkpointing System for Training Deep Learning Recommendation Models", NSDI 2022 (USENIX open access PDF). Read abstract, §1, §2, §3 (failures, model size, updates), §4 (what to checkpoint, decoupled checkpointing, frequency, workflow), §5 (differential checkpointing, tracking, quantization) and §6.1–6.3 (performance, accuracy, bandwidth/capacity, partially: text, not every figure). Not read: §7–9 related work/conclusion in detail. |
| `pytorch-dcp-2-8-scoped-017` | PyTorch 2.8 docs, "Distributed Checkpoint - torch.distributed.checkpoint" (last updated 16 Jun 2025): introduction, save, async_save, load, Stateful protocol. Not read: planner/storage-layer API details further down. |
| `pytorch-randomness-2-8-scoped-017` | PyTorch 2.8 docs, "Reproducibility" note (last updated 26 Nov 2024), read in full. |

## Key claims

1. A checkpoint is a snapshot of the training job's state written to persistent storage; to recover from a failure the most recent checkpoint is loaded. Checkpoints are also used to move jobs between nodes, for online training and for transfer learning. [eisenman §1]
2. Failures in long training runs include network issues, hardware failures, system failures such as out-of-memory, power outages and code issues. [eisenman §1]
3. Check-N-Run lists four criteria: accuracy (no perceivable difference after a restart), frequency (checkpointing every 5000 batches instead of 1000 wastes up to 5× more work), write bandwidth, and storage capacity. [eisenman §1]
4. In one month on 21 training clusters, the longest-running 10% of failed jobs ran at least 13.5 hours before failing, and the top 1% at least 53.9 hours. [eisenman §3.1]
5. The trainer state includes all model layers, the optimizer state and metrics; replicated parts can be read from one GPU, sharded embedding tables must be snapshotted by every GPU that holds a part. [eisenman §4.1]
6. The checkpoint must also include the data reader's state (pending splits and partially read splits with cursor position), so a resumed run trains on the same data and does not train a sample twice. [eisenman §4.1]
7. Batches read but not yet consumed ("in flight") create a gap between reader and trainer state; Check-N-Run makes the reader deliver exactly the batches up to the next checkpoint, so nothing is in flight when it is taken. [eisenman §4.1]
8. Decoupled checkpointing: training stalls only while the model state is copied from GPU to CPU memory (atomically, for consistency); CPU processes then optimize and write it in the background. The stall was under 7 s for a model on 128 GPUs; with the default 30-minute interval that is under 0.4% of training time. [eisenman §4.2, §6.1]
9. Checkpoint frequency is bounded by write bandwidth to remote storage; consecutive checkpoints do not overlap; a new checkpoint is declared valid only after all nodes finish storing their part, after which older ones may be deleted. [eisenman §4.3, §4.4]
10. Recommendation models update only part of their embedding tables per interval (about 26% of the model per 30-minute interval in their measurement); differential checkpoints store only modified vectors. [eisenman §3.3, §5.1]
11. Quantizing only the stored checkpoint (training stays in FP32) loses accuracy only when a job restores from it, and the error accumulates with each restore: 2-bit exceeded their 0.01% threshold after two or more restores; 3-bit allowed up to 3, 4-bit up to 20, 8-bit over 100. [eisenman §5.2, §6.2]
12. Check-N-Run cut required write bandwidth by 6–17× and capacity by 2.5–8× on production models; Zstandard compression alone reduced size by at most 7%. [eisenman abstract, §1]
13. Llama 3 405B trained on up to 16K H100 GPUs. Checkpoint writes are bursty and saturate the storage fabric (240 PB, 2 TB/s sustained, 7 TB/s peak) for short periods; each GPU's state is 1 MB to 4 GB; Meta aimed to minimize GPU pause time and checkpoint more often to reduce lost work. [llama3 §3.3.1]
14. Synchronous training is less fault-tolerant: a single GPU failure may require restarting the entire job. [llama3 §3.3.4]
15. In a 54-day snapshot of Llama 3 405B pre-training there were 466 job interruptions: 47 planned and 419 unexpected; about 78% of unexpected ones were confirmed or suspected hardware issues, GPU issues 58.7%; significant manual intervention was needed only three times. [llama3 §3.3.4, Table 5]
16. Meta achieved more than 90% effective training time (useful training time over elapsed time), helped by reducing job start-up and checkpointing time and by fast diagnosis tools. [llama3 §3.3.4]
17. When tens of thousands of GPUs wait together, for example for checkpointing, data-centre power can swing by tens of megawatts. [llama3 §3.3.4]
18. OPT-175B trained on 992 80 GB A100 GPUs with Fully Sharded Data Parallel and Megatron-LM tensor parallelism. [opt §2.4]
19. Hardware failures caused at least 35 manual restarts and the cycling of over 100 hosts in about 2 months; after diagnostics, training resumed from the last saved checkpoint; the authors estimate 70+ automatic restarts. [opt §2.5]
20. For loss divergences, OPT's team lowered the learning rate and restarted from an earlier checkpoint, choosing restart points where the dynamic loss scalar was still at least 1.0. [opt §2.5]
21. Model: periodic checkpoints of length C every period T (so T − C of work per period), downtime D and recovery R after a fault, platform MTBF µ; for N components with individual MTBF µ_ind, µ = µ_ind/N regardless of the fault distribution. [aupy §2.1, §2.3]
22. The waste is the fraction of time not spent on useful work; fault-free waste is C/T, and each fault costs on average T/2 + D + R. [aupy §2.4, §3]
23. Young's first-order formula is T_opt = √(2µC) + C; Daly's refinement adds recovery: √(2(µ + R)C) + C (with D: √(2(µ + D + R))C) + C). Aupy et al. derive a refined first-order formula √(2(µ − (D + R))C). [aupy §1, §3, eqs. 9, 13]
24. These are first-order approximations: they assume µ is large relative to T and at most one fault per period; Aupy et al. cap T at 0.27µ so that the chance of two or more faults per period stays at or below 0.03. [aupy §3]
25. PyTorch DCP saves and loads from multiple ranks in parallel, writes at least one file per rank, and can reshard at load time (save on one topology, load on another); each rank saves only its local shards. [pytorch-dcp intro, save]
26. DCP's async_save first copies the state dict to staging storage (CPU memory by default) and then saves in a separate thread, returning a future; it was marked experimental. [pytorch-dcp async_save]
27. DCP gives no backward-compatibility guarantee for saved state dicts across PyTorch versions. [pytorch-dcp save warning]
28. Fully reproducible results are not guaranteed across PyTorch releases, commits or platforms, or between CPU and GPU, even with identical seeds. [pytorch-randomness intro]
29. To limit nondeterminism: seed torch, Python and NumPy (including NumPy Generator objects), disable cuDNN benchmarking, enable deterministic algorithms (slower), and give DataLoader a seeded generator and worker_init_fn. [pytorch-randomness sections]

## Equations

Symbols: τ work time between checkpoints; C time to write one checkpoint (training paused); R time to restart and reload; M mean time between failures of the whole job (Aupy's µ); M_ind per-component MTBF; N components.

$$M=\frac{M_{\text{ind}}}{N}$$

$$\text{waste}(\tau)\approx\frac{C}{\tau}+\frac{\tau/2+R}{M}$$

$$\tau^{*}=\sqrt{2CM}$$

First = Aupy §2.3. Second = our simplified first-order estimate built from Aupy §3's ingredients (checkpoint waste C/T and an average loss of half a period plus recovery per fault, with T ≈ τ and cross terms dropped); it is not printed in that form in the source. Third = its minimiser, which equals the work interval in Young's T_opt = √(2µC) + C as restated by Aupy et al.; R drops out at first order (Daly and Aupy's refinements move it slightly).

## Worked example (example.py, numpy only, ~0.3 s)

Part 1 (synthetic, minutes): M = 180, C = 2, R = 10, 20000 min of work, 40 seeds, exponential failures; a failure destroys the segment in progress including a checkpoint being written.

| τ | simulated waste | lost work | checkpoint time | first-order |
|---|---|---|---|---|
| 5 | 33.7% | 8.5 h | 133.3 h | 46.9% |
| 10 | 23.8% | 13.6 h | 66.7 h | 28.3% |
| 15 | 20.4% | 18.3 h | 44.5 h | 23.1% |
| 20 | 19.0% | 23.0 h | 33.3 h | 21.1% |
| 27 | 18.7% | 30.4 h | 24.7 h | 20.5% |
| 35 | 18.8% | 37.0 h | 19.1 h | 21.0% |
| 50 | 21.0% | 53.6 h | 13.3 h | 23.4% |
| 80 | 26.5% | 88.5 h | 8.3 h | 30.3% |
| 120 | 34.8% | 145.6 h | 5.6 h | 40.6% |

Best in sweep 27 min; √(2CM) = 26.8 min. No checkpoints: chance of 20000 failure-free minutes exp(−W/M) = 5.6e-49.
Part 2: C = 0.2 min: τ = 8.5 → simulated 9.7%, first-order 10.3%; τ = 27 → 12.8% / 13.8%; √(2CM) = 8.5 min.
Part 3 (synthetic least-squares, SGD + momentum 0.9, warmup + cosine, fresh shuffle each epoch, random input dropout): crash at step 230 of 400. Uninterrupted final loss 0.226724. Restore everything: bit-identical True, max |w − ref| 0.00e+00, loss 0.226724. Momentum reset: False, 1.27e-04, 0.226705. RNG re-seeded: False, 6.84e-02, 0.198606. Data position lost: False, 9.06e-02, 0.208522. Step counter lost: False, 1.11e-01, 0.276144.

Readings: the waste curve is flat near the optimum (18.7–19.0% between 20 and 35 min). First-order formula overestimates waste in this setup (worst at small τ, where C/τ is not small), but its minimiser is in the right place. A faster checkpoint lowers both the optimal interval and the waste. Losing state does not always raise the loss (two variants ended lower), but the run is no longer the same run.

## Exercises (with answers)

1. **Understanding.** Why save the RNG state and data position, not only weights? — The rest of the run consumes random numbers (shuffles, dropout) and data in a fixed order; without them the resumed run sees different batches and noise, so it diverges from the uninterrupted run (example: max diff 6.8e-2 and 9.1e-2) and may train some samples twice (Check-N-Run §4.1).
2. **Hand calculation.** 16,000 GPUs, each failing independently with MTBF 50,000 h: M = 50000/16000 = 3.125 h ≈ 188 min. With C = 2 min: τ* = √(2·2·187.5) = √750 ≈ 27.4 min. Waste ≈ 2/27.4 + 27.4/375 + R/M; with R = 10 min: 0.073 + 0.073 + 0.053 ≈ 0.20.
3. **Boundary.** Checkpoint takes 30 min, M = 60 min. √(2·30·60) = 60 min = M: assumptions (τ ≪ M, one failure per period; Aupy's cap τ ≤ 0.27M ≈ 16 min) fail; the formula is not trustworthy; reduce C (async, sharded, differential) or raise M.
4. **Transfer.** Checkpoint write is 10 min, of which 20 s is copying to CPU memory. Use decoupled/async save: training pauses only ~20 s, so effective C ≈ 0.33 min and τ* falls (e.g. M = 180: from 60 to ≈ 11 min). Caveats: a checkpoint is only valid after the write completes; the next cannot start before (Check-N-Run §4.3–4.4); needs CPU memory.
5. **Evidence judgment.** A resumed run's loss curve matches to 3 decimals. Is resumption correct? — Not proven; small state losses (momentum reset gave 1.3e-4 weight difference and a loss differing in the 5th decimal) hide in loss curves. Test: crash-and-resume on a short run and compare weights bitwise on the same hardware and software (PyTorch: no guarantee across versions/platforms).

## Chinese terminology

| English | 中文 |
|---|---|
| checkpoint / checkpointing | 检查点 / 保存检查点 |
| fault recovery, resume | 故障恢复，恢复训练 |
| checkpoint interval | 检查点间隔 |
| mean time between failures (MTBF) | 平均故障间隔时间（MTBF） |
| waste | 浪费比例 |
| lost work | 丢失的工作 |
| restart / recovery time | 重启 / 恢复时间 |
| downtime | 停机时间 |
| asynchronous (decoupled) checkpoint | 异步（解耦）检查点 |
| snapshot | 快照 |
| sharded / distributed checkpoint | 分片 / 分布式检查点 |
| resharding | 重新分片 |
| differential / incremental checkpoint | 差分 / 增量检查点 |
| quantized checkpoint | 量化检查点 |
| optimizer state | 优化器状态 |
| random number generator state | 随机数生成器状态 |
| data-loader position | 数据加载位置 |
| bit-identical resumption | 逐位一致的恢复 |
| effective training time | 有效训练时间 |
| silent data corruption | 静默数据损坏 |
| straggler | 掉队者 |
| loss divergence | 损失发散 |

## Pitfalls for the writer

- Young 1974 and Daly 2006 were not read; attribute formulas "as restated by Aupy et al.".
- The waste equation is our simplification; say so. It drops R from the optimum.
- Llama 3's "one unexpected interruption about every 3.1 hours" is our arithmetic (54 days × 24 h / 419); label it.
- Table 5's "Faulty GPU 148, 30.1%" is internally inconsistent with 419 total (148/419 = 35.3%); do not quote that row.
- Check-N-Run is about recommendation models; differential checkpointing relies on sparse updates and does not carry over to dense models (they say so, §1).
- "Activation checkpointing" is a different technique; disambiguate.
- Bit-identical resumption holds on the same hardware and software; PyTorch makes no guarantee across versions or platforms.
- Example numbers are synthetic; invented M, C, R.
