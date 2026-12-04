# model-serving — fact sheet (batch 017)

## Scope

**This article answers:** what model serving is (putting a trained model behind an API that answers prediction requests); latency versus throughput and why serving systems track tail percentiles (p50, p99) rather than means; queues and the basics of queueing (utilisation, Little's law, why latency explodes as load approaches capacity); fan-out amplification of tails; model loading, warm-up and cold starts; replication and autoscaling; versioning, canaries, shadow traffic and rollback (pointer to `model-registry`); the architecture of three serving systems (Clipper, TensorFlow Serving, Triton Inference Server); and what changes for LLM serving (prefill/decode, iteration-level scheduling, KV-cache memory, PagedAttention/vLLM).

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `model-registry` (versions, aliases, promotion), `ml-lifecycle`, `kv-cache`, `randomized-experiments` (A/B tests), `contextual-bandits` / `multi-armed-bandits` if published (Clipper's Exp3/Exp4), `training-pipelines`, `feature-stores` (training–serving skew).
- Unpublished (inline code only): `dynamic-batching` and `batch-inference` (later in this batch), `continuous-batching`, `inference-latency`, `canary-shadow`, `deployment-strategies`, `ml-monitoring`, `gpu-memory` (KV-cache arithmetic), `model-compilation` (sibling), `quantization`.
- Not covered in depth: batching policies (only the principle and one example each), load-balancer algorithms, Kubernetes, security/auth, cost accounting, speculative decoding.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `crankshaw-clipper-2017-scoped-017` (new) | D. Crankshaw, X. Wang, G. Zhou, M. J. Franklin, J. E. Gonzalez, I. Stoica, "Clipper: A Low-Latency Online Prediction Serving System", arXiv:1612.03079v2 (28 Feb 2017), 15 pp.; NSDI 2017 per TF-Serving's reference [7]. Read as pdftotext output: abstract, §1, §2 (applications, challenges incl. latency and throughput), §3 architecture, §4.1–4.4 (caching, batching with AIMD and delayed batching, containers, replication), §5 (selection policies, Exp3, Exp4, confidence, stragglers, personalisation), §6 TF-Serving comparison, §7 limitations, §8 related work start. Figure values only via text. References not read. |
| `olston-tf-serving-2017-scoped-017` (new) | C. Olston et al., "TensorFlow-Serving: Flexible, High-Performance ML Serving", arXiv:1712.06139v2 (27 Dec 2017), 8 pp. (NIPS 2017 workshop format per its footer), read in full incl. references. |
| `triton-server-docs-2-72-scoped-017` (new) | NVIDIA Triton Inference Server docs at release tag v2.72.0 (commit 4bfa701, 2026-08-26; release published 2026-08-31). Read in full: docs/user_guide/architecture.md (59 lines at this tag), batcher.md (294 lines), model_management.md (193 lines). From model_configuration.md read sections Maximum Batch Size, Version Policy, Instance Groups (Multiple Model Instances, CPU Model Instance), Optimization Policy, Model Warmup, Response Cache. Not read: other sections, model_repository.md, metrics.md, rate limiter, ensemble, perf analyzer. |
| `little-law-50th-2011-scoped-017` (new) | J. D. C. Little, "Little's Law as Viewed on Its 50th Anniversary", Operations Research 59(3), 2011, pp. 536–549 (DOI 10.1287/opre.1110.0940); copy hosted on a UMass course reading page. Read §1, §2 (2.1–2.4 incl. Theorems LL.1 and LL.2 and corollaries), §3 (3.1–3.4), §4 intro and §4.1 up to the memory-tier discussion. Not read: rest of §4.1, §4.2 operations management cases, §4.3, §5, references. |
| `dean-barroso-tail-at-scale-2013-scoped-017` (new) | J. Dean, L. A. Barroso, "The Tail at Scale", Communications of the ACM 56(2), Feb 2013, pp. 74–80 (DOI 10.1145/2408776.2408794); copy on barroso.org, 7 pp., read in full (key insights, Why Variability Exists, Component-Level Variability Amplified by Scale with figure and Table 1, Reducing Component Variability, Living with Latency Variability incl. hedged/tied requests and Table 2, Cross-Request Long-Term Adaptations, Large Information Retrieval Systems incl. canary requests, Mutations, Hardware Trends, Conclusion). References not read. |
| `context-pagedattention-v1` (existing row, reused unchanged) | arXiv:2309.06180v1 (SOSP 2023). For this topic read: abstract, §1, §2.1–2.3, §3, §3.1, §4.1–4.6 (PagedAttention, KV cache manager, decoding, other decoding scenarios, scheduling and preemption, distributed execution), §5 implementation, §6.1–6.4 prose, §7.1 kernel microbenchmark. Not read: §7.2–§7.3 details, §8–§10. |

Not read: Little 1961 original, Kingman or any queueing textbook, Orca paper, Triton tutorials, KServe/Seldon/Ray Serve docs, autoscaling papers. The M/M/1 formula is not used.

## Key claims

1. Training estimates a model from data and may take hours or days; inference renders predictions and must often run in real time, on many more queries, as part of user-facing applications; most ML frameworks offered only basic offline batch inference. [clipper §1, §2]
2. A content-recommendation service should answer at interactive latencies (under 100 ms), scale to growing users and absorb flash crowds. Interactive systems that respond within about 100 ms feel more fluid. [clipper §1; tail opening paragraph]
3. Prediction latency is the time to render a prediction for a query; because serving is on the critical path, latency must be low and tail latency bounded to meet service-level objectives; sophisticated models can take 50–100 ms. [clipper §2.2 Prediction Latency and Throughput]
4. Batching requests raises throughput by amortising RPC and framework overheads and by using BLAS, SIMD or GPU parallelism, but it raises latency because a batch returns only when all its queries finish. [clipper §2.2, §4.3]
5. Clipper adapts the maximum batch size per model with additive increase and a 10% multiplicative backoff when batch latency exceeds the SLO; batching gave up to 26× throughput for a scikit-learn SVM under a 20 ms SLO; the largest batch meeting a 20 ms SLO differed 241× between a linear SVM (about 30,000 qps) and a kernel SVM (200 qps). Waiting 2 ms for more queries gave 3.3× throughput for the scikit-learn SVM. [clipper §4.3, §4.3.1]
6. Clipper puts each model in its own container behind a common batch-prediction interface; containers are stateless after initialisation, so they can be replicated; four GPU replicas raised throughput 3.95× (19,500 to 77,000 qps) on 10 Gbps Ethernet, while 1 Gbps saturated the network. [clipper §4.4, Fig. 6]
7. Clipper's model selection layer uses bandit algorithms (Exp3, Exp4) on feedback instead of static A/B choices and, in a simulated degradation of the best model, shifted traffic away within the run; at a latency deadline it combines whatever predictions have arrived (a late prediction is judged worse than a less accurate one). [clipper §2.2 Model Selection, §5.1–5.2, Figs. 8–9]
8. Clipper's throughput matched TensorFlow Serving on three models with C++ containers; Python containers lost 15–18%. Clipper does not speed up the models themselves: slow models stay slow. [clipper §6, §7]
9. Ad-hoc serving code grows complex as it adds versioning with rollback, multiple models for A/B tests, RAM management during version transitions, protection of tail latency while other models load, batching for GPUs/TPUs, and bin-packing of models onto servers. [tfs §1]
10. ML models differ from web content: they contain logic, can be hundreds of gigabytes so that two versions may not fit in RAM, may be retrained every few minutes, and need carefully managed batching on accelerators. [tfs §1.1]
11. TensorFlow-Serving's lifecycle chain: Sources discover model versions in storage, Source Adapters turn them into Loaders, and a Manager loads and unloads versions and hands out reference-counted handles; the "aspired versions" API lists which versions should be in memory. [tfs §2.1]
12. Canary in TF-Serving: load the newest version beside the serving one, keep sending all traffic to the old version while teeing a sample to the new one to compare predictions, then switch; this needs more peak resources. Rollback: aspire a specific older version. [tfs §2.1.1]
13. Version transition policies: availability-preserving (load the new version before unloading the old) or resource-preserving (unload first, for models too big for two copies, accepting an availability gap covered by other replicas or retrying clients). [tfs §2.1.2]
14. To protect tail latency TF-Serving frees memory of unloaded versions in a manager thread, uses separate thread pools for loading and inference, and uses all threads only for the initial load to speed up start-up. [tfs §2.1.2]
15. Inter-request batching merges requests (e.g. concatenating input tensors) to use accelerators; it must be managed to avoid hurting latency; separate queues per model/version are scheduled round-robin onto a shared device. [tfs §2.2.1]
16. In the hosted TFS2 service, capacity for big launches comes from user hints, and a separate system autoscales serving jobs reactively, adding and removing replicas as load changes; the router uses hedged backup requests. Measured core overhead: about 100,000 requests per second per core with RPC and TensorFlow factored out. The project started in fall 2015 and the library was open-sourced in winter 2016. [tfs §3.1, §4]
17. In-place online learning while serving is generally not practised at Google, partly for debuggability and quality assurance. [tfs §1.1 footnote 5]
18. Little's law: the average number of items in a queueing system equals the average arrival rate times the average time each spends in it, L = λW. For a system observed over a finite window [0, T] it holds exactly; it does not need stationarity, holds for any queue discipline, and holds for subsets of items. [little §1, §2.1–2.2, §3.1.2]
19. In server terms, L is the average number of requests in process, λ the arrival rate and W the average response time (latency); knowing two gives the third; with λ fixed by users, the only way to cut latency is to cut the number of requests in the system. Little's law relates averages, not percentiles. [little §2.3, §4.1]
20. Tail latency is amplified by fan-out: if each server is slow (1 s) on 1 request in 100, a request that needs 100 servers in parallel is slow 63% of the time; with 1 slow in 10,000 per server and 2,000 servers, almost 1 in 5 requests is slow. In a Google service, the p99 for one leaf was 10 ms but 140 ms for all leaves, and 70 ms for 95% of leaves. [tail Component-Level Variability, Table 1]
21. Latency variability comes from shared resources, background daemons, maintenance (garbage collection, log compaction), multiple layers of queueing, power and thermal throttling, SSD garbage collection and energy-saving modes; eliminating all of it is impractical, so large services need tail-tolerant techniques, by analogy with fault tolerance. [tail Why Variability Exists, key insights, Conclusion]
22. Hedged requests send a second copy after the first has been outstanding longer than the 95th-percentile expected latency, limiting extra load to about 5%; in a BigTable benchmark this cut the 99.9th-percentile latency from 1,800 ms to 74 ms with 2% more requests. Caching alone does not directly fix tail latency. [tail Within Request Short-Term Adaptations; Reducing Component Variability]
23. Dean and Barroso also use "canary requests" (send a request to one or two leaves before fanning out) and keep sending "shadow requests" to servers on probation; these are request-level ideas, different from canary and shadow deployments of a new model version. [tail Large Information Retrieval Systems; Latency-induced probation]
24. Triton architecture: models live in a file-system model repository; requests arrive over HTTP/REST, gRPC or a C API and go to a per-model scheduler that may batch them before the backend runs inference; readiness and liveness endpoints and latency/throughput metrics support deployment on systems such as Kubernetes. [triton architecture.md]
25. Triton's dynamic batcher builds batches up to a maximum (or preferred) size; `max_queue_delay_microseconds` lets requests wait a bounded time for others; the recommended tuning is to raise batch size or delay until the latency budget is exceeded; queue policies can cap queue size and reject or defer requests that wait too long. [triton batcher.md]
26. Triton loads a model's latest version by default (`Latest`, n = 1; other policies `All` and `Specific`); in POLL mode a failed reload keeps the old model, a successful one replaces it without loss of availability, in-flight requests to removed versions complete, and POLL is not recommended for production; models load in background threads (4 by default). By default one execution instance per GPU; instance groups add more. [triton model_configuration.md Version Policy, Instance Groups; model_management.md]
27. Some Triton backends defer initialisation to the first requests, which are then much slower; with ModelWarmup configured, Triton sends synthetic warm-up requests and does not mark the model ready until they succeed, at the cost of slower model updates. [triton model_configuration.md Model Warmup]
28. LLM serving: the prompt (prefill) phase processes all prompt tokens in parallel; the generation phase produces one token per step, is memory-bound and dominates a request's latency; the key/value vectors of earlier tokens are kept as a KV cache. Iteration-level scheduling adds and removes requests after every step instead of waiting for a whole batch. [paged §2.1–2.3]
29. KV-cache memory limits the batch size: earlier systems reserved each request's maximum length contiguously and used only 20.4%–38.2% of KV memory for actual tokens; PagedAttention stores the cache in fixed-size blocks allocated on demand, wasting at most one block per request; vLLM (SOSP 2023, per p. 1) raised throughput 2–4× at the same latency versus FasterTransformer and Orca. vLLM schedules first-come-first-served and preempts the latest requests by swapping their blocks to CPU memory or recomputing them. [paged abstract, §1, §3, §4.2–4.5]
30. In vLLM's experiments (Poisson arrivals), latency first rises slowly with the request rate and then explodes once the rate exceeds capacity, because the queue grows without bound. [paged §6.1–6.2]

## Equations

$$L=\lambda W$$

L: time-average number of requests in the system (queued or being served); λ: average arrival rate (requests/s); W: average time a request spends in the system (s). [little §1, §2.1]

$$\rho=\frac{\lambda}{c\,\mu}$$

Utilisation: arrival rate over total service capacity, with c replicas each serving μ requests per second. Standard definition (no source claim needed beyond the definition); ρ ≥ 1 means the queue grows without bound (paged §6.2 states the observation for vLLM).

$$P(\text{slow})=1-(1-p)^{n}$$

Probability a fan-out request over n independent servers is slow when each server is slow with probability p; reproduces Dean and Barroso's 63% (p = 0.01, n = 100) and about 18% (p = 0.0001, n = 2000). The formula is ours; the numbers are theirs. Assumes independence.

## Worked example (`example.py`, numpy + stdlib, about 1–3 s)

Synthetic discrete-event simulations; all times invented.

1. One replica, FCFS queue, Poisson arrivals, service time 8 ms + exponential(2 ms) (mean 10 ms), 50,000 requests per load level. Output (p50 / p99 / mean W in ms; L sampled every 1 ms; λ̂·W):
   - 0.30: 10.3 / 30.9 / 12.2; L 0.36, λW 0.36
   - 0.50: 12.1 / 46.6 / 15.3; 0.76 / 0.76
   - 0.70: 17.1 / 79.8 / 22.0; 1.54 / 1.54
   - 0.80: 23.6 / 114.7 / 31.0; 2.49 / 2.49
   - 0.90: 40.6 / 247.9 / 56.0; 5.03 / 5.03
   - 0.95: 74.6 / 351.7 / 97.8; 9.29 / 9.29
2. Step in traffic: 120 req/s for 60 s, then 240 req/s until 180 s; replica service 15 ms + exp(5 ms) (≈50 req/s each). Overload is noticed at t = 70 s. p50 / p99 for requests arriving after 60 s, max wait, replica-seconds:
   - 8 replicas all the time: 19.0 / 38.9 ms, 0.07 s, 1440
   - 4 + 4 ready 5 s after decision: 20.1 / 1981.2 ms, 2.11 s, 1160
   - 4 + 4 with 60 s cold start: 3565.3 / 11431.1 ms, 11.60 s, 1160
   - 4 + 4 ready in 5 s but no warm-up (first 20 requests per new replica +0.5 s): 21.4 / 3840.5 ms, 9.71 s, 1160
3. Fan-out: p = 0.01, n = 1: 0.010; n = 100: formula 0.634, simulated 0.635; p = 0.0001, n = 2000: 0.181 vs 0.179.
4. Rollout of v2 failing on 3% of requests (v1 1%), check every 500 requests, stop when v2 has ≥ 200 requests and two-proportion z > 3:
   - canary 5%: caught after 4000 requests, v2 saw 219, 8 failed v2 answers reached users
   - canary 1%: 20500 requests, v2 saw 200, 12 failed answers reached users
   - shadow (mirror all traffic): 2000 requests, v2 saw 2000, 0 reached users
   - switching everyone for those 4000 requests: about 120 failures instead of 40.

Limits: one FCFS queue, no batching, no network, failures are directly observable (exceptions/invalid outputs), z > 3 checked repeatedly (a real system must correct for repeated looks), replica cost counted from the moment of the decision.

## Exercises (with answers)

1. **Understanding.** Why do serving teams set objectives on p99 rather than the mean? — Users experience individual requests; a small slow fraction hurts many users, and fan-out turns rare slow servers into common slow requests (63% at n = 100, p = 1%). The mean can look fine while the tail is bad (load 0.9 in the example: mean 56 ms, p99 248 ms).
2. **Hand calculation.** A server handles 400 requests/s and averages 12 requests in flight. Average latency? A request fans out to 50 shards, each slow 0.1% of the time; chance it is slow? — W = L/λ = 12/400 = 0.03 s = 30 ms. 1 − 0.999^50 ≈ 0.0488, about 4.9%.
3. **Boundary.** Can Little's law give you the p99 latency, and what happens at ρ = 1.05? — No: it links averages only; percentiles need the distribution. At ρ ≥ 1 arrivals exceed capacity, the queue (and W) grows with time, so there is no steady state; vLLM's measurements show latency exploding past capacity.
4. **Transfer / method choice.** A 120 GB model replaces another 120 GB model on GPUs that fit only one copy. How do you roll out? — The resource-preserving transition (unload first) causes a gap on that replica, so roll replica by replica while others keep serving; use a canary on a few replicas, or shadow traffic on spare hardware if the risk is high (shadow costs a second full copy of the compute but exposes no users); keep the old version in the registry for rollback.
5. **Evidence judgment.** After adding autoscaling, average latency stayed flat but complaints rose during traffic spikes. Plausible cause? — Cold starts and missing warm-up: new replicas take time to load and their first requests are slow, so the queue builds and the tail grows (example: p99 1981 ms with 5 s start, 11431 ms with 60 s, 3841 ms without warm-up), while averages over a day hide it. Fixes: pre-warmed spare capacity, faster loading, warm-up before readiness, earlier scaling signals.

## Chinese terminology

| English | 中文 |
|---|---|
| model serving / serving system | 模型服务 / 服务系统 |
| inference / prediction request | 推理 / 预测请求 |
| latency / throughput | 延迟 / 吞吐量 |
| tail latency, p50/p99 | 尾延迟，p50/p99（第50/99百分位） |
| service-level objective (SLO) | 服务等级目标（SLO） |
| queue / queueing delay | 队列 / 排队延迟 |
| utilisation | 利用率 |
| Little's law | Little 定律 |
| arrival rate | 到达率 |
| fan-out | 扇出 |
| straggler | 掉队者（慢节点） |
| hedged request | 对冲请求 |
| replica | 副本 |
| autoscaling | 自动扩缩容 |
| cold start | 冷启动 |
| warm-up | 预热 |
| model loading | 模型加载 |
| version / rollback | 版本 / 回滚 |
| canary release | 金丝雀发布 |
| shadow traffic | 影子流量 |
| batching / dynamic batching | 批处理 / 动态批处理 |
| model repository | 模型仓库 |
| prefill / decode | 预填充 / 解码 |
| KV cache | KV 缓存 |
| iteration-level scheduling | 迭代级调度 |
| preemption | 抢占 |

## Pitfalls for the writer

- Little's law gives averages; never use it to claim a percentile.
- The fan-out formula assumes independence; Dean and Barroso's numbers are a hypothetical scenario plus one measured Google table.
- TF-Serving's "canary" tees a sample of traffic while users still get the old version: that is closer to what others call shadowing. Say so; do not invent a standard definition. Dean and Barroso's canary requests are a different thing.
- Clipper/TF-Serving/Triton numbers are from specific 2016–2017 hardware or are configuration facts at Triton v2.72.0.
- vLLM's 2–4× is against its baselines in 2023, not a general LLM-serving claim.
- Batching details belong to `dynamic-batching`; KV arithmetic to `gpu-memory` and `kv-cache`.
- The simulation times are invented; the cold-start numbers depend entirely on chosen delays.
- The repeated z > 3 check ignores multiple-testing correction; say so.
