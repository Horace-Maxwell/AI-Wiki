# dynamic-batching — fact sheet (batch 017)

## Scope

**This article answers:** what dynamic batching is — a server collecting requests that arrive at different times into one batch for the accelerator, under a latency budget; why it helps (fixed per-batch cost amortised, parallel hardware used) and what it costs (waiting, whole-batch completion); the two main knobs, maximum batch size and maximum queue delay, as Triton Inference Server defines them; preferred batch sizes, priorities and queue limits; Clipper's adaptive batch size (AIMD) and delayed batching; why request-level batching fails for text generation and how iteration-level (continuous) batching fixes it (Orca), with selective batching; and how KV-cache memory then limits the batch (vLLM).

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `kv-cache`, `gpu-memory` (KV cache arithmetic), `memory-bandwidth` (why decode steps are memory-bound, roofline), `speculative-decoding`, `autoregressive-models`, `transformer`.
- Unpublished, inline code only: `model-serving` (serving architecture, tail percentiles, Little's law — sibling), `batch-inference` (offline jobs — sibling), `continuous-batching` (its own later topic; here only the core idea), `inference-latency`, `model-compilation`.
- Not covered: multi-model GPU sharing, load balancing across replicas, chunked prefill and prefill/decode disaggregation (not in the sources read), PagedAttention internals.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `triton-server-docs-2-72-scoped-017` (row copied unchanged from sibling `model-serving`) | Triton Inference Server docs at tag v2.72.0 (commit 4bfa701, 2026-08-26). Read myself: docs/user_guide/batcher.md in full (294 lines: Dynamic Batcher, Recommended Configuration Process, Preferred Batch Sizes, Delayed Batching, Preserve Ordering, Priority Levels, Queue Policy, Custom Batching, Sequence Batcher, Iterative Sequences, Continuous/Inflight Batching with Iterative Sequences) and the "Maximum Batch Size" section of model_configuration.md. |
| `crankshaw-clipper-2017-scoped-017` (row copied unchanged from `model-serving`) | arXiv:1612.03079v2. Read: abstract, §1, §2.2 Prediction Latency and Throughput, §4.1, §4.3 (batching; 4.3.1 dynamic batch size, AIMD and quantile regression; 4.3.2 delayed batching), §4.4 start, §6 (TF Serving's static batch sizes and timeout). Figure values only through the text. |
| `yu-orca-2022-scoped-017` (new) | G.-I. Yu, J. S. Jeong, G.-W. Kim, S. Kim, B.-G. Chun, "Orca: A Distributed Serving System for Transformer-Based Generative Models", OSDI 2022, pp. 521–538 (USENIX open-access PDF, osdi22-yu.pdf), read as pdftotext output: abstract, §1, §2, §3 (C1/S1 iteration-level scheduling, C2/S2 selective batching), §4.1, §4.2 incl. Algorithm 1 and pipelining, §5, §6 (setup, 6.1 microbenchmark, 6.2 end-to-end incl. varying batch size and homogeneous traces), §7, §8. References not read; plots only through the text. Page range 521–538 from the PDF's running footers (first body page 521, last page 538). |
| `context-pagedattention-v1` (existing row, reused unchanged) | arXiv:2309.06180v1. For this topic: abstract, §1, §2.2 (prompt vs generation phase), §2.3 (batching techniques for LLMs), §3 (memory challenges; 800 KB per token; 20.4–38.2%), §4.5 (scheduling and preemption: FCFS, all-or-nothing eviction, swapping, recomputation), §6.1 (baselines Orca Oracle/Pow2/Max, workloads, normalized latency), §6.2 basic sampling prose. |

Not read: Triton tutorials and Model Analyzer docs, TensorRT-LLM docs, Sarathi/chunked-prefill papers, BatchMaker/cellular batching paper (only Orca's description of it), TF Serving batching guide.

## Key claims

1. Triton's dynamic batcher lets the server combine inference requests into batches created on the fly, which typically increases throughput; it is meant for stateless models, and its batches go to all instances of the model. [triton batcher.md Dynamic Batcher]
2. It is configured per model: preferred batch sizes, the maximum time a request may wait for others, and queue properties such as size, priorities and time-outs. [triton batcher.md]
3. With default settings (`dynamic_batching { }`) Triton builds batches as large as possible up to the model's maximum batch size and does not delay. [triton batcher.md Recommended Configuration Process]
4. Recommended tuning: choose a maximum batch size; measure latency and throughput; if latency is within budget, raise the maximum batch size or set a non-zero delay, increasing the delay until the latency budget is exceeded. [triton batcher.md Recommended Configuration Process]
5. Preferred batch sizes should not be set for most models — only when a size is clearly faster, e.g. TensorRT optimisation profiles. [triton batcher.md Preferred Batch Sizes]
6. When an instance is free, requests join the batch in arrival order; Triton sends the largest preferred size it can form, otherwise the largest batch up to the maximum. [triton batcher.md Preferred Batch Sizes]
7. `max_queue_delay_microseconds`: if a maximum or preferred batch cannot be formed, the batcher waits as long as no request has waited longer than the limit; an arrival that completes such a batch triggers immediate dispatch; when the delay expires the batch is sent as is. [triton batcher.md Delayed Batching]
8. Priority levels let higher-priority requests bypass lower ones; a queue policy can cap the queue size and reject or defer requests that wait past a time-out. [triton batcher.md Priority Levels, Queue Policy]
9. `max_batch_size` ≥ 1 enables Triton's batchers when the batch dimension is first; it must be 0 for models that cannot be batched that way. [triton model_configuration.md Maximum Batch Size]
10. Triton's sequence batcher serves stateful models; "iterative sequences" (marked provisional) let a backend finish any request at any step and start new ones, which Triton documents as continuous, iteration-level or in-flight batching for LLMs. [triton batcher.md Sequence Batcher, Iterative Sequences]
11. Batching raises throughput by amortising RPC and framework overheads and by using BLAS/GPU parallelism, but raises latency because all queries in a batch must finish before any result returns. [clipper §4.3]
12. Each Clipper model container has its own batching queue; a batch takes as many queued queries as possible up to the container's maximum batch size, which keeps latency within the objective and avoids delaying the first queries too long. [clipper §4.3]
13. Clipper defines the optimal batch size as the one maximising throughput while batch latency stays under the SLO, and finds it with AIMD: add a fixed amount until a batch exceeds the SLO, then cut by 10%; the small backoff is chosen because the optimum barely moves. [clipper §4.3.1]
14. Clipper also tried quantile regression of P99 latency on batch size; both strategies performed nearly identically, gave up to 26× throughput over no batching (scikit-learn linear SVM, 20 ms SLO), and AIMD became the default because it is simpler and adapts to changes such as garbage-collection pauses. [clipper §4.3.1]
15. Feasible batch size differs by model: under 20 ms it differed 241× between a linear SVM (~30,000 qps) and a kernel SVM (200 qps). [clipper §4.3]
16. Delayed batching: under moderate or bursty load, waiting briefly for more queries can raise throughput; like Nagle's algorithm, the gain depends on the ratio of fixed per-batch cost to per-item cost; a 2 ms delay gave the scikit-learn SVM 3.3× throughput, Spark SVM gained nothing. [clipper §4.3.2]
17. Clipper describes TensorFlow Serving's batching (at the time) as static batch sizes with a purely timeout-based mechanism and no explicit latency objective. [clipper §6]
18. Frameworks that fix the batch size in the model must pad smaller batches, losing throughput without gaining latency. [clipper §4.3]
19. Generative Transformers run the model once per output token; with request-level scheduling, a batch stays fixed until all its requests finish, so early-finished requests cannot return and new arrivals wait for the whole batch; the engine also computes for already finished requests. [orca §1, §3 C1]
20. Iteration-level scheduling: the scheduler picks requests, runs one iteration, gets the results, and repeats; finished requests return at once and a new request waits at most one iteration to start. [orca §3 S1]
21. Batching an arbitrary set of requests is hard because their tensors differ in shape (different prompt lengths, different token positions, different phases); selective batching flattens all tokens into one [ΣL, H] tensor for non-attention operations and splits per request only for attention. [orca §3 C2, S2]
22. Not batching attention costs little because attention has no parameters, so batching it would not save weight reads. [orca §1, §6.1]
23. Orca keeps iteration-level first-come-first-served order; it still has a max batch size knob because throughput gains diminish while latency grows; it reserves each request's max_tokens worth of KV-cache slots when first scheduled, to avoid deadlock. [orca §4.2, Algorithm 1]
24. On GPT-3 175B with a synthetic Poisson trace (prompts U(32,512), outputs U(1,128), no early end-of-sequence), Orca reached 6.81 req/s versus 0.185 for FasterTransformer at a median normalized latency of 190 ms per token: 36.9×. [orca §6.2]
25. With 101B and FasterTransformer's request-level scheduler, peak throughput was 0.49 req/s; raising Orca's max batch size raised throughput without hurting latency in these experiments, but the authors note no general guarantee. [orca §6.2]
26. Orca credits BatchMaker (cell-level batching for RNNs) as the closest prior work; it does not carry over to Transformers because each token position needs different keys and values. [orca §7]
27. vLLM: batching amortises weight movement; it is hard because requests arrive at different times and have very different lengths, so naive batching causes queueing or padding; fine-grained batching (cellular batching, iteration-level scheduling) removes finished requests and adds new ones after every iteration. [paged §2.3]
28. The prompt phase runs in parallel (matrix–matrix); the generation phase is sequential, matrix–vector, memory-bound and responsible for most of a request's latency. [paged §2.2]
29. Even with fine-grained batching, the number of requests in a batch is limited by KV-cache memory; OPT-13B needs 800 KB per token; earlier systems used only 20.4–38.2% of KV memory for real token states. [paged §3, §1]
30. vLLM schedules first-come-first-served, preempts the latest requests first, evicts all or none of a sequence's blocks, and restores them by swapping from CPU memory or recomputation. [paged §4.5]
31. vLLM reports 2–4× higher throughput than FasterTransformer and Orca at similar latency, and on ShareGPT 1.7–2.7× higher request rates than its re-implementation of Orca with oracle output lengths; latency first rises gradually with request rate, then explodes once the rate exceeds capacity. [paged §1, §6.2]

## Equations

$$s(b)=t_0+c\,b,\qquad X(b)=\frac{b}{t_0+c\,b}$$

Batch time with fixed cost $t_0$ and per-request cost $c$; throughput $X$ grows toward $1/c$. Linear profile as observed by Clipper (§4.3); constants invented.

$$b^{\ast}=\left\lfloor\frac{\tau-t_0}{c}\right\rfloor$$

Largest batch whose time stays within a batch-latency budget $\tau$ (Clipper's "optimal batch size" under a linear profile; our closed form).

$$b_{k+1}=\begin{cases}b_k+\Delta, & s_k\le\tau\\ \lfloor 0.9\,b_k\rfloor, & s_k>\tau\end{cases}$$

Clipper's AIMD update of the maximum batch size after each batch; $\Delta$ is the additive step, $s_k$ the measured batch time (claim 13).

$$w=1-\frac{\sum_{i=1}^{B}L_i}{B\cdot\max_i L_i}$$

Fraction of wasted slots when a request-level batch of $B$ requests with output lengths $L_i$ runs until the longest one finishes (our formula; Orca describes the waste in §3 C1).

## Worked example (`example.py`, numpy only, < 1 s)

Synthetic discrete-event simulations; all constants invented.

Part 1. One GPU, batch time $(8 + 0.25b)$ ms × lognormal noise (σ = 0.05), Poisson arrivals, 20,000 requests. Capacity at batch 1 **121 req/s**, at batch 48 **2400 req/s**. Columns: throughput, p50, p99, mean batch, GPU busy share (AIMD also: mean cap over second half of the run).
- 100 req/s: no batching **100, p50 21.3 ms, p99 108.7 ms, batch 1.0, busy 83%**; wait for 32 **p50 168.4, p99 395.1, batch 32.0, busy 5%**; max 32 no delay **p50 10.5, p99 17.1, batch 1.3, busy 66%**; max 32 delay 5 ms **p50 13.3, p99 17.1, batch 1.6, busy 54%**; AIMD (SLO 20 ms, start 8, step 1, hard max 512) **p50 10.5, p99 17.1, batch 1.3, busy 66%, cap 512.0**.
- 1000 req/s: no batching **overloaded**; wait for 32 **1002 req/s, p50 31.3, p99 53.9, busy 50%**; max 32 no delay **p50 16.3, p99 23.7, batch 10.7, busy 100%**; delay 5 ms **16.3 / 24.0, 10.7**; AIMD **16.3 / 23.7, 10.7, cap 512.0**.
- 2000 req/s: wait for 32 **1989, 56.0 / 106.9**; max 32 no delay **1989, 54.2 / 104.1, batch 31.7**; delay 5 ms **1988, 53.6 / 103.7**; AIMD **2001, 24.9 / 86.0, batch 32.1, cap 222.7**.
- 3000 req/s (above every fixed-cap capacity): fixed-cap policies **~1994–1995 req/s**, latencies of seconds that keep growing with run length; AIMD **2265 req/s, batch 41.9, cap 43.4**.
- Largest batch whose noise-free time meets 20 ms: **48**.

Part 2. Text generation, step time $(6 + 0.1\,\text{running})$ ms, output lengths uniform on 1..128, max batch 32, 3,000 requests; prefill counted as one ordinary step.
- 10 req/s: request-level **10.2 req/s, p50 1.16 s, p99 1.73 s, 18.0 ms/token, wasted 43%**; iteration-level **10.2, 0.42 s, 0.85 s, 6.6 ms/token, 0%**.
- 20 req/s: request-level **20.3, 1.49, 2.15, 23.1, 47%**; iteration-level **20.3, 0.45, 0.92, 7.1, 0%**.
- 40 req/s: request-level **27.7 req/s (saturated), 18.27 s, 34.99 s, 282.3 ms/token, 48%**; iteration-level **40.4, 0.54 s, 1.14 s, 8.3 ms/token, 0%**.

Readings: (a) at light load a greedy batcher with no delay is best for latency; a delay only trades latency for fewer, larger batches (busy 66% → 54%). (b) "Wait for a full batch" is terrible at light load. (c) Near a fixed cap's capacity, latency balloons; AIMD lets the cap grow while batch time stays within the SLO. (d) At light load AIMD's cap drifts to the hard limit because the SLO is never hit — harmless, since batches are limited by the queue. (e) For generation, iteration-level batching removes padding waste and raises capacity.

Limits: one GPU, no memory limit in part 2 (no KV cache), prefill priced as one decode step, noise only in part 1, single seed. The 3000 req/s latencies are not meaningful (unbounded queue).

## Exercises (with answers)

1. **Understanding.** Why does a dynamic batcher with zero delay still form batches larger than 1? — While the GPU runs one batch, new requests queue up; when it becomes free it takes them all (up to the maximum). The batch size adapts to the load by itself.
2. **Hand calculation.** $t_0 = 8$ ms, $c = 0.25$ ms, budget $\tau = 20$ ms: $b^\ast = \lfloor 12/0.25\rfloor = 48$; $X(48) = 48/20$ ms = 2400 req/s; $X(1) = 1/8.25$ ms ≈ 121 req/s. AIMD from 40 with Δ = 1 reaches 49, whose noise-free time is 20.25 ms > 20, so it drops to ⌊0.9·49⌋ = 44, then climbs again.
3. **Boundary.** At 100 req/s, does a 5 ms queue delay help? — In the simulation it raises p50 from 10.5 to 13.3 ms and leaves p99 at 17.1 ms; it only reduces GPU busy time (66% → 54%). Delay pays when the per-batch fixed cost is large and the hardware is the bottleneck or shared, not for latency at light load.
4. **Transfer.** Serving a chat model with outputs from 1 to 2,000 tokens: request-level or iteration-level batching? What limits the batch then? — Iteration-level: with request-level batching, short answers wait for the longest one and new requests wait for the whole batch. The batch is then limited by KV-cache memory (and the max batch size knob), which is what vLLM's paging targets.
5. **Evidence judgment.** A vendor reports "36.9× throughput". What must you check before expecting that? — Orca's 36.9× is at equal median normalized latency (190 ms/token) on GPT-3 175B, a synthetic trace with uniform lengths and no early stopping, against FasterTransformer with a simple request-level scheduler. Different hardware, lengths or baselines give different ratios.

## Chinese terminology

| English | 中文 |
|---|---|
| dynamic batching | 动态批处理 |
| batching / batch | 批处理 / 批 |
| maximum batch size | 最大批大小 |
| maximum queue delay | 最大排队延迟 |
| preferred batch size | 首选批大小 |
| latency budget / SLO | 延迟预算 / 服务等级目标（SLO） |
| throughput | 吞吐量 |
| p50 / p99 | p50/p99（第50/99百分位延迟） |
| AIMD | 加性增、乘性减（AIMD） |
| delayed batching | 延迟批处理 |
| queue policy / priority | 队列策略 / 优先级 |
| request-level scheduling | 请求级调度 |
| iteration-level scheduling | 迭代级调度 |
| continuous / in-flight batching | 连续批处理 / 在途批处理 |
| selective batching | 选择性批处理 |
| prefill (prompt phase) / decode (generation phase) | 预填充 / 解码 |
| KV cache | KV 缓存 |
| preemption / swapping / recomputation | 抢占 / 换出 / 重算 |
| normalized latency | 归一化延迟 |
| padding | 填充 |
| stateless / stateful model | 无状态 / 有状态模型 |

## Pitfalls for the writer

- Clipper's 26× and 3.3× are for specific scikit-learn models on their hardware; Orca's 36.9× is at a specific latency on a synthetic trace.
- The simulation does not reproduce Clipper's delayed-batching gain; say so rather than implying that delay always helps.
- Triton iterative sequences are marked provisional in v2.72.0.
- vLLM's comparison is against its own re-implementation of Orca (Orca was not public).
- "Continuous batching" is its own catalogue topic (`continuous-batching`); explain the core idea only and keep its alias out of this topic.
- Little's law and percentile theory belong to `model-serving`.
