# batch-inference — fact sheet (batch 017)

## Scope

**This article answers:** what batch (offline, bulk) inference is — running a trained model over a large, already-known dataset and writing the predictions to storage instead of answering requests one at a time; when to use it instead of an online endpoint; how the input is sharded across replicas; how to choose the batch size against device memory and a per-batch cost model; how many replicas to start for a deadline and what start-up time does to cost; how to make jobs idempotent and resumable (per-shard outputs, atomic commit, deterministic model, skip committed shards); stragglers and bad records; cost per prediction; and when to precompute predictions versus serve them online.

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `gpu-memory` (what fills device memory; KV cache arithmetic), `memory-bandwidth` (roofline; why small batches are memory-bound), `kv-cache`, `data-pipelines` (batch data processing, idempotent backfills), `checkpoint-recovery` (resuming long training jobs), `feature-stores` (precomputed features, training–serving skew), `ml-lifecycle`, `training-pipelines`.
- Unpublished, inline code only: `model-serving` (serving architecture, latency percentiles, Little's law — sibling in this batch), `dynamic-batching` (grouping online requests under a latency budget — sibling), `model-compilation` (sibling), `continuous-batching`, `inference-latency`, `quantization`.
- Not covered: distributed data frameworks in depth (Spark, Beam), LLM batch APIs from vendors, scheduling across clusters, pricing of real cloud products (all prices here are invented).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `vertex-ai-batch-inference-doc-scoped-017` (new) | Google Cloud Vertex AI documentation page "Get batch inferences from a custom trained model" (URL path /vertex-ai/docs/predictions/get-batch-predictions), page footer "Last updated 2025-10-02 UTC", read from the Wayback Machine snapshot of 2025-10-07 (20251007080457) as text extracted from the archived HTML. Read in full the prose sections: introduction, Limitations and requirements, Input data requirements (JSON Lines, TFRecord, CSV, file list, BigQuery — prose, not every table row), Partition data, Filter and transform input data, Request a batch inference (console steps; API section headings only, code samples skimmed), Feature importance, Choose machine type and replica count, For GPU- or TPU-accelerated machines, Retrieve batch inference results, Example batch inference result, User-facing endpoint, Use Explainable AI. Not read: linked pages (custom container requirements, compute resources, notebooks), language-specific code samples line by line. |
| `sagemaker-batch-transform-doc-scoped-017` (new) | AWS SageMaker AI Developer Guide page "Batch transform for inference with Amazon SageMaker AI" (/sagemaker/latest/dg/batch-transform.html), Wayback snapshot 2026-07-08 (20260708165129), read in full: when to use batch transform, Use batch transform to get inferences from large datasets, Speed up a batch transform job, Use batch transform to test production variants, sample notebooks. Not read: the subpages "Associate Prediction Results with Input Records", "Storage in Batch Transform", "Troubleshooting". |
| `sagemaker-createtransformjob-api-scoped-017` (new) | AWS SageMaker API Reference page "CreateTransformJob" (/sagemaker/latest/APIReference/API_CreateTransformJob.html), Wayback snapshot 2026-07-11 (20260711112058), read in full: description, request syntax, all request parameters (BatchStrategy, DataCaptureConfig, DataProcessing, Environment, ExperimentConfig, MaxConcurrentTransforms, MaxPayloadInMB, ModelClientConfig, ModelName, Tags, TransformInput, TransformJobName, TransformOutput, TransformResources), response, errors. Nested data types (TransformInput, ModelClientConfig fields) not opened. |
| `dean-ghemawat-mapreduce-2004-scoped-017` (new) | J. Dean, S. Ghemawat, "MapReduce: Simplified Data Processing on Large Clusters", OSDI 2004, Google-hosted PDF (13 pp.), read as pdftotext output: abstract, §1, §3 (3.1 execution overview, 3.2 master data structures, 3.3 fault tolerance incl. semantics in the presence of failures, 3.4 locality, 3.5 task granularity, 3.6 backup tasks), §4.1–4.7 (partitioning, ordering, combiner, input/output types, side-effects, skipping bad records, local execution start). Not read: §2 examples in detail, §5 performance, §6 experience, §7–8, appendix. |
| `crankshaw-clipper-2017-scoped-017` (row copied unchanged from sibling `model-serving`) | arXiv:1612.03079v2. For this topic read: abstract, §1, §2.2 (Prediction Latency and Throughput), §4.1 overview, §4.3 (batching, 4.3.1 dynamic batch size, 4.3.2 delayed batching), §4.4 first part (containers), §6 (TF Serving comparison, hand-tuned batch sizes). |
| `context-pagedattention-v1` (existing row, reused unchanged) | arXiv:2309.06180v1. For this topic: §1 (memory layout of a 13B model on a 40 GB A100: ~65% weights, ~30% KV cache; KV cache management determines the maximum batch size) and §3 (800 KB per token for OPT-13B; up to 1.6 GB per request). |

Not read: Google Cloud batch prediction pages for Gemini/LLMs, AWS Batch, Apache Beam/Spark docs, any paper on precompute-versus-online cost models. The precompute-versus-online break-even below is our own synthetic analysis, not a sourced claim.

## Key claims

1. Training builds a model from data and may take hours or days; inference applies it and in user-facing applications must run in real time, often on many more queries than training saw. [clipper §1]
2. Most ML frameworks are optimised for offline batch processing rather than single-input latency. [clipper §2.2]
3. SageMaker recommends batch transform when you need inferences for large datasets, when you do not need a persistent endpoint, to preprocess datasets, or to associate input records with inferences. [sm-bt intro]
4. A Vertex AI batch inference request names an input source and an output location (Cloud Storage or BigQuery) where results are written. [vertex intro]
5. Unlike online inference, Vertex AI batch jobs do not autoscale: all the input is known up front, so the data is partitioned to the replicas when the job starts; the starting replica count is used and the maximum is ignored. [vertex Limitations and requirements]
6. Vertex AI uses MapReduce to shard the input across replicas; JSON Lines, file lists and BigQuery are partitioned automatically; CSV is not (rows are not self-describing, untyped, may contain newlines) and is discouraged for throughput-sensitive jobs; TFRecord input must be split by hand into at least as many files as replicas. [vertex Partition data]
7. SageMaker batch transform partitions S3 objects by key and maps objects to instances; with one input file and several instances, only one instance processes it and the rest are idle. [sm-bt Use batch transform to get inferences]
8. SageMaker can split files into mini-batches (SplitType = Line); BatchStrategy MultiRecord packs as many records as fit under MaxPayloadInMB, SingleRecord sends one record per request; MaxPayloadInMB defaults to 6 MB, cannot exceed 100 MB, and MaxConcurrentTransforms × MaxPayloadInMB must also stay within 100 MB; mini-batches are never combined across input files. [sm-api BatchStrategy, MaxPayloadInMB; sm-bt]
9. MaxConcurrentTransforms is the maximum number of parallel requests to each instance; the docs say its ideal value equals the number of compute workers. [sm-api MaxConcurrentTransforms; sm-bt Speed up]
10. SageMaker writes one output file per input file (input1.csv → input1.csv.out), only if all records in that input file succeed, with predictions in the same order as the input records. [sm-bt]
11. Vertex AI writes a set of JSON Lines files named prediction.results-XXXXX-of-YYYYY; the number of files is nondeterministic; each line carries the instance and its prediction. [vertex Example batch inference result]
12. Vertex AI: adding replicas raises throughput more linearly and predictably than larger machines; use the smallest machine type and more replicas. [vertex Choose machine type and replica count]
13. Vertex AI bills per replica node hour including roughly 5 minutes of start-up per replica, so it recommends a replica count that makes the job run at least 10 minutes; GPU machines take about 10 minutes to start, so aim for at least 20. [vertex Choose machine type…; For GPU- or TPU-accelerated machines]
14. Vertex AI's rule of thumb for replicas: N / (T · (60 / Tb)), with N batches, T the target minutes and Tb seconds per batch; its example: 1 million instances in batches of 100 = 10,000 batches, T = 10 min, Tb = 1 s → 17 replicas. The page calls these approximate starting points. [vertex Choose machine type…]
15. Vertex AI: loading a batch model times out after about 40 minutes; input, output and model must be in the same region. [vertex Limitations]
16. Vertex AI advises against feature-based explanations over large batch data because each input can fan out into thousands of requests. [vertex Use Explainable AI]
17. Batching raises throughput by amortising RPC and framework overheads (such as copying inputs to GPU memory) and by letting frameworks use data-parallel BLAS or GPU kernels; the cost is latency, since every query in a batch waits for the whole batch. [clipper §4.3]
18. GPU frameworks that fix the batch size in the model pad smaller inputs, which lowers throughput without reducing latency. [clipper §4.3]
19. The best batch size depends on the model: under a 20 ms limit the largest feasible batch differed 241× between a linear SVM (~30,000 qps) and a kernel SVM (200 qps). [clipper §4.3]
20. For a 13B-parameter LLM on a 40 GB A100, about 65% of memory holds weights and close to 30% the KV cache; how the KV cache is managed decides the maximum batch size. OPT-13B needs 800 KB of KV cache per token, up to 1.6 GB per 2048-token request. [paged §1, §3]
21. MapReduce splits the input into M pieces of typically 16–64 MB and a master assigns tasks to idle workers. [mapreduce §3.1]
22. MapReduce re-executes tasks of failed workers; when the user functions are deterministic, the output equals that of a non-faulting sequential run. [mapreduce §3.3]
23. This relies on atomic commits: each task writes to private temporary files; a reduce task atomically renames its temporary file to the final name, so the final state holds the output of exactly one execution even if the task ran twice; duplicate completion messages are ignored. [mapreduce §3.3]
24. With nondeterministic functions MapReduce gives weaker semantics: different output partitions may reflect different executions. [mapreduce §3.3]
25. Making M and R much larger than the number of workers improves load balancing and speeds recovery, since a failed worker's many small tasks spread over the others. [mapreduce §3.5]
26. Stragglers lengthen jobs; MapReduce launches backup copies of the last in-progress tasks, costing a few percent more resources; a sort took 44% longer with backups disabled. [mapreduce §3.6]
27. Side-effect outputs must be made atomic and idempotent by the application, typically by writing a temporary file and renaming it; there is no two-phase commit across several output files. [mapreduce §4.5]
28. Records that deterministically crash user code can be skipped: after more than one failure on the same record, the master tells the next re-execution to skip it. [mapreduce §4.6]
29. SageMaker's ModelClientConfig sets a per-invocation timeout and a maximum number of retries. [sm-api ModelClientConfig]

## Equations

$$X(b)=\frac{b}{t_0+c\,b}$$

Throughput of one replica at batch size $b$, when one batch takes a fixed time $t_0$ plus $c$ per item (a linear latency profile, the shape Clipper reports in §4.3). It rises with $b$ and approaches $1/c$.

$$b_{\max}=\left\lfloor\frac{M-M_w}{m}\right\rfloor$$

Largest batch that fits: device memory $M$, memory for weights (and other fixed state) $M_w$, memory per item $m$ (activations, or KV cache for LLMs). Our simplification; real per-item memory is not exactly linear.

$$R=\left\lceil\frac{N_b}{T\cdot 60/T_b}\right\rceil$$

Replicas needed to finish $N_b$ batches within $T$ minutes when one batch takes $T_b$ seconds (Vertex AI's rule of thumb, claim 14).

$$C=R\,(t_{\text{run}}+t_{\text{start}})\,p$$

Cost when every replica is billed for its run time plus its start-up time at price $p$ per hour (billing structure from claim 13; prices invented).

## Worked example (`example.py`, numpy + stdlib, < 1 s)

All sizes, timings and prices are invented. Model: logistic regression with 16 features over 20 synthetic shards × 5,000 rows.

1. Cost model $t(b) = 20 + 2b$ ms, memory 16 GB, weights 6 GB, 0.02 GB per item, $2.00 per replica hour. Largest batch that fits: **500**. Throughput and cost per million predictions: b=1 **45 pred/s, $12.222**; b=8 **222, $2.500**; b=64 **432, $1.285**; b=256 **481, $1.155**; b=500 **490, $1.133** (16.00 GB); b=1024 needs **26.48 GB → out of memory**. Ceiling **500 pred/s**.
2. 10 million predictions at b=500 (one batch **1.02 s**), 5 min start-up per replica: target 10 min → **34 replicas, 10.0 min, $17.00, start-up share 33%**; 30 min → **12, 28.3 min, $13.33, 15%**; 120 min → **3, 113.3 min, $11.83, 4%**.
3. Crash halfway through shard 7 (shards 0–6 committed), then rerun. Naive single-file append rerun from scratch: **137,500 rows, 100,000 unique ids, 37,500 duplicates**. Per-shard temp file + `os.replace`, skip committed shards: attempt 1 committed **7 shards**; attempt 2 computed **shards 7..19 (13 shards)**; result **100,000 rows, 100,000 unique, 0 duplicates**; SHA-256 prefix of clean and resumed output both **0d2669fbaaea**, identical.
4. Nightly job for **100,000,000** users within 120 min: **29 replicas, $118.17 per day**. Online replica at batch 8: **222 pred/s**; replicas = max(2, ceil(peak / (0.6 × 222))), peak = 3 × daily average rate. Active 0.1%: peak **3 req/s, 2 replicas, $96.00 → online cheaper**; 1%: **35 req/s, 2, $96.00 → online cheaper**; 10%: **347 req/s, 3, $144.00 → batch cheaper**; 30%: **1042 req/s, 8, $384.00 → batch cheaper**.

Limits: linear latency profile with no noise; no stragglers, no data loading time, one model version; the online comparison ignores freshness and new inputs, which in practice often decide the question.

## Exercises (with answers)

1. **Understanding.** Why does Vertex AI not autoscale batch jobs, while online endpoints autoscale? — The whole input is known when the job starts, so it can be divided among a fixed number of replicas up front; online traffic is unknown ahead of time, so capacity must follow it.
2. **Hand calculation.** $t_0 = 20$ ms, $c = 2$ ms, $b = 100$: $t = 220$ ms, $X = 100/0.22 ≈ 454.5$ pred/s. 1 million predictions in batches of 100 is $N_b = 10{,}000$; with $T = 10$ min and $T_b = 0.22$ s, $R = \lceil 10{,}000 / (600/0.22)\rceil = \lceil 3.67\rceil = 4$ replicas. With 5 min start-up each and run time 10,000/4 × 0.22 s = 550 s ≈ 9.17 min, billed time = 4 × 14.17 min ≈ 56.7 replica-minutes.
3. **Boundary.** A job samples from the model (temperature > 0) without a fixed seed, writes per-shard files and skips committed shards on restart. Is the resumed output identical to a clean run? — No guarantee: committed shards are kept, but recomputed shards draw new random outputs, so values differ from any single clean run (MapReduce's weaker semantics for nondeterministic functions). Fix: seed per record or per shard, pin the model version, and record both in the output path.
4. **Transfer/method choice.** Product recommendations for 100M known users, refreshed nightly, versus fraud scores for card payments. — Recommendations can be precomputed (input space known, a day of staleness acceptable; new users need a fallback). Fraud scoring needs online inference: the transaction does not exist until it happens and the answer is needed in milliseconds.
5. **Evidence judgment.** After a crash, the rerun output has exactly 100,000 rows. Does that prove there are no duplicates or gaps? — No: a duplicate could hide a missing row. Check unique ids against the input and compare a hash with a clean run, as the example does.

## Chinese terminology

| English | 中文 |
|---|---|
| batch inference / batch prediction / offline inference | 批量推理 / 批量预测 / 离线推理 |
| online inference / endpoint | 在线推理 / 端点 |
| throughput / latency | 吞吐量 / 延迟 |
| batch size | 批大小 |
| mini-batch (request payload) | 小批（请求负载） |
| shard / partition | 分片 / 分区 |
| replica | 副本 |
| start-up time | 启动时间 |
| idempotent | 幂等 |
| resumable job | 可续跑的作业 |
| atomic commit / atomic rename | 原子提交 / 原子重命名 |
| straggler / backup task | 掉队者 / 备份任务 |
| bad record | 坏记录 |
| precompute | 预计算 |
| staleness | 陈旧度（过时） |
| cost per prediction | 每次预测成本 |
| KV cache | KV 缓存 |
| latency profile | 延迟曲线 |

## Pitfalls for the writer

- Prices, timings and the break-even in the example are invented; never present them as cloud prices.
- The replica formula and the 10-minute/5-minute advice are Vertex AI guidance, called approximate by the page itself.
- "Batch jobs don't autoscale" is a Vertex AI statement about its own service, not a universal law.
- MapReduce's identical-output guarantee needs deterministic functions; do not say atomic rename alone guarantees identical outputs.
- SageMaker's output order guarantee is per input file; Vertex's file count is nondeterministic. Don't generalise either.
- Don't explain serving architecture, percentiles or Little's law here — point to `model-serving`.
- Don't repeat the KV cache derivation; link `gpu-memory` and `kv-cache`.
