# inference-latency — fact sheet (batch 018)

## Scope

**This article answers:** what makes up the latency of a neural-network inference request and, for LLMs, of a generated answer: queueing, prefill and the time to first token (TTFT), decode steps and the time between tokens (TBT, with the per-request average often reported as time per output token, TPOT); why prefill is compute-bound and decode memory-bound, with an analytic roofline-style latency model for a stated model size and hardware peak; how batch size trades per-token latency against throughput and how memory caps the batch; how benchmarks state latency constraints (MLPerf Inference scenarios, tail-latency bounds, latency-bounded throughput, query counts for statistical confidence); and measurement pitfalls: warm-up and one-off costs, asynchronous GPU execution and synchronization, percentiles and sample size, closed-loop versus open-loop load.

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `model-serving` (percentiles, SLOs, Little's law, queueing, fan-out, cold starts), `memory-bandwidth` (roofline, arithmetic intensity, decode model), `gpu-memory` (KV-cache arithmetic), `kv-cache`, `dynamic-batching` (batching under a delay budget), `speculative-decoding`, `flash-attention`.
- Unpublished, inline code only: `continuous-batching` (sibling in this batch: iteration-level scheduling, chunked prefill), `batch-inference`, `quantization`.
- Not covered: network latency and serialization, CPU-side tokenization, multi-GPU communication latency beyond one sentence, energy.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `reddi-mlperf-inference-2020-scoped-018` (new) | arXiv:1911.02549v2 (9 May 2020), pdftotext output (plain and layout modes). Read: abstract, §I (contributions 1–5, impact), §II (challenges), §III-A (models and tasks), §III-B (quality targets), §III-C (scenarios, Table II, Table III latency constraints), §III-D (statistical tail-latency bounds, Eq. 1–2, Table IV), §IV-A–D (SUT and model-equivalence rules, LoadGen incl. untimed warm-up, data set, accuracy checker), §V-A, §V-B (result review and validation tests: accuracy verification, caching detection, alternate seeds, custom data sets), §VI (results incl. Fig. 6 discussion), §VII-B, §VII-D, §VII-E, §VIII, §IX. References not read; figures only through captions and text. |
| `agrawal-sarathi-serve-2024-scoped-018` (new; same row as in continuous-batching) | arXiv:2403.02310v3. For this topic: §1, §2.2, §2.4 (TTFT, TBT, capacity), §3.1 (cost analysis, T = max(Tmath, Tmem), arithmetic intensity, Fig. 3–6 captions, footnote 2), §3.2, §5 Metrics, §5.1 and Table 3, §5.4.2 Table 4. |
| `context-pagedattention-v1` (existing row reused unchanged) | arXiv:2309.06180v1. For this topic: §1 (sequential generation is memory-bound), §2.2 (prompt phase matrix–matrix; generation phase matrix–vector, memory-bound, most of a request's latency), §3 (800 KB per token), §6.1 (normalized latency definition), §6.2 (latency rises slowly then explodes past capacity). |
| `pytorch-cuda-semantics-2-4-scoped-018` (new) | PyTorch docs source `docs/source/notes/cuda.rst` at tag v2.4.0 (commit d990dad, 2024-07-09), 1,300 lines. Read: "Asynchronous execution" and "CUDA streams" (lines 209–310), "Memory management" (397–422), "Just-in-Time Compilation" (644–660), "CUDA Graphs" intro, "Why CUDA Graphs?" and "PyTorch API" (855–960). Other sections not read; nothing was run on a GPU. |

Not read: MLPerf Inference rules repository and later MLPerf rounds (LLM benchmarks with TTFT/TPOT limits were not read and must not be described), DistServe, Orca's latency metric beyond what vLLM states, NVIDIA profiling docs.

## Key claims

1. LLM inference has a prefill phase that processes the whole prompt and produces the first output token, and a decode phase that produces the remaining tokens one at a time. [sarathi §2.2] [paged §2.2]
2. TTFT is the latency from a request's arrival to its first output token; TBT is the interval between consecutive output tokens of a request; under load, low throughput causes scheduling delays and so higher TTFT. [sarathi §2.4]
3. Sarathi-Serve reports the median TTFT, because there is one value per request, and the P99 TBT, because every decoded token gives a value. [sarathi §5 Metrics]
4. vLLM and Orca use normalized latency: each request's end-to-end latency divided by its output length, averaged over requests. [paged §6.1]
5. The prompt phase can use matrix–matrix products and the GPU's parallelism; the generation phase is sequential, uses matrix–vector products, is memory-bound and accounts for most of a single request's latency. [paged §2.2]
6. An operation's time can be approximated as T = max(Tmath, Tmem); it is memory-bound when Tmath < Tmem; arithmetic intensity is operations per byte fetched, and the balance point matches the device's FLOPS-to-bandwidth ratio. [sarathi §3.1]
7. Decode batches have very low arithmetic intensity; prefill batches amortize weight fetches over many tokens; linear layers dominate runtime (over 80% even at long sequences in their Mistral-7B breakdown). [sarathi §3.1, Fig. 4–5]
8. Decode throughput grows roughly linearly with batch size, while prefill throughput nearly saturates with one request (Mistral-7B, A100, prompt 1024). [sarathi §3.1, Fig. 3]
9. In theory linear operators become compute-bound around 200 tokens on A100s; in practice the authors saw about 500–600 tokens at higher tensor-parallel degrees because of fixed overheads. [sarathi §3.1 footnote 2]
10. KV cache per token = 2 (key and value) × hidden size × layers × bytes per value; 800 KB for OPT-13B. [paged §3]
11. As the request rate grows, latency first rises gradually and then explodes once the rate exceeds capacity, because the queue grows without bound. [paged §6.2]
12. Sarathi-Serve sets the P99 TBT SLO at 5× (strict) or 25× (relaxed) the time of an interference-free decode iteration (prefill length 4k, batch 32): e.g. Mistral-7B 0.1 s / 0.5 s, Yi-34B 0.2 s / 1 s, LLaMA2-70B and Falcon-180B 1 s / 5 s; a load counts as sustainable only if median scheduling delay stays under 2 s. [sarathi §5.1, Table 3]
13. MLPerf Inference defines four scenarios: single-stream (one query of one sample at a time, the next sent when the previous completes; metric 90th-percentile latency), multistream (a query of N samples at a fixed interval of 50–100 ms; a busy system skips intervals; at most 1% of queries may skip; metric number of streams), server (one-sample queries with Poisson arrivals; metric queries per second within a latency bound), offline (all samples in one query; metric samples per second). [mlperf §III-C, Table II]
14. Server latency bounds range from 15 to 250 ms: image classification heavy 15 ms and light 10 ms, object detection heavy 100 ms and light 10 ms, translation 250 ms; at most 1% of queries may exceed the bound for vision and 3% for translation. [mlperf §III-C, Table III]
15. Server bounds derive from estimates of the inference time budget within an overall user latency target; multistream intervals of most vision tasks correspond to 15–20 Hz frame rates. [mlperf §III-C]
16. MLPerf sets the minimum query count from the tail percentile, a 99% confidence level and a margin of one-twentieth of (1 − percentile), with the same mathematics as an opinion-poll sample size; this gives 23,886, 50,425 and 262,742 queries for the 90th, 95th and 99th percentiles, rounded up to multiples of 2^13 (24,576, 57,344, 270,336); translation's 97th percentile needs about 90K. [mlperf §III-D, Eq. 1–2, Table IV]
17. Single-stream needs 1,024 queries and offline one query of at least 24,576 samples; the server scenario is run five times and the minimum is reported; every run lasts at least 60 seconds so that power management and dynamic voltage and frequency scaling reach equilibrium. [mlperf §III-D]
18. The LoadGen lets the system under test load samples and do untimed work such as compilation, cache warm-up and preprocessing before it signals readiness for the first query. [mlperf §IV-B]
19. MLPerf prohibits caching of queries and checks for it with duplicate-sample tests; traffic is generated from a fixed seed, and optimizations exploiting the seed are prohibited and tested with alternate seeds. [mlperf §IV-A, §V-B]
20. All systems delivered less throughput in the server scenario than offline, because of the latency bound and less effective batching; losses ranged from about 3% to 50% depending on system and model (ResNet-50 3–35%, average about 20%; NMT 39–55%; MobileNet under 10% on average). [mlperf §VI-B, §VII-B, Fig. 6]
21. The authors conclude that throughput measured without a latency constraint says little about latency-constrained performance and that both should be reported; latency-bounded throughput is their measure for data-centre use. [mlperf §VI-B, §IX]
22. Operation counts mispredict speed: SSD-ResNet-34 needs 175× the operations of SSD-MobileNet-v1 but measured throughput was only 50–60× lower. [mlperf §VII-D]
23. PyTorch GPU operations are asynchronous: they are enqueued and run later; timing without synchronization is therefore inaccurate, and one should call torch.cuda.synchronize() or use CUDA events. [torch Asynchronous execution]
24. Some PyTorch operations are just-in-time compiled on first use, which can take up to a few seconds and happens once per process unless a kernel cache is used. [torch Just-in-Time Compilation]
25. PyTorch's caching allocator keeps freed memory, which still appears as used in nvidia-smi. [torch Memory management]
26. CUDA graphs replay recorded kernels with greatly reduced CPU overhead; PyTorch's docs tell users to warm up with a few eager iterations before capture. [torch CUDA Graphs]

## Equations

$$t(n,C)=\max\left(\frac{2Pn}{F},\;\frac{sP+k\,(C+n)}{\beta}\right)$$

Step time of a decoder-only model processing $n$ new tokens while attending over $C$ cached ones: $P$ parameters, $s$ bytes per parameter, $k$ KV bytes per token, $F$ peak FLOP/s, $\beta$ memory bandwidth. Max form from Sarathi-Serve §3.1; "2 FLOPs per parameter per token" is the standard approximation (also used in the published memory-bandwidth article's decode model, labelled ours); attention FLOPs ignored. Our model.

$$k=2\,L\,d\,s$$

KV bytes per token (vLLM §3's formula): $L$ layers, $d$ hidden size.

$$n^{\ast}=\frac{s\,F}{2\,\beta}$$

Tokens per step at which weight reading and arithmetic take equal time (ignoring KV); with $s=2$, $n^\ast=F/\beta$. Our derivation.

$$T=\mathrm{TTFT}+\left(n_{\text{out}}-1\right)\overline{\mathrm{TBT}}$$

End-to-end latency of a streamed answer with $n_{\text{out}}$ tokens; TTFT includes queueing and prefill. TPOT as commonly reported is $(T-\mathrm{TTFT})/(n_{\text{out}}-1)$, i.e. the mean TBT; this naming is a common convention, not from the sources read.

$$N=z_{(1-c)/2}^{2}\,\frac{p\,(1-p)}{\delta^{2}},\qquad \delta=\frac{1-p}{20}$$

MLPerf's query count for tail percentile $p$ at confidence $c$ (Eq. 1–2; written with the normal quantile $z$).

## Worked example (`example.py`, numpy + stdlib, < 1 s)

Part 1 (analytic, no randomness): hypothetical 7B-parameter fp16 model shaped as 32 layers × 4096, on a made-up accelerator with 300 TFLOP/s, 2.0 TB/s and 80 GB.
- KV per token **0.50 MiB**; ridge **150** tokens per step.
- Prefill: 128 tokens **7.0 ms (memory)**; 512 **23.9 ms (compute)**; 2048 **95.6 ms**; 8192 **382.3 ms**.
- Decode with 1024-token contexts — batch, step ms, tokens/s, memory GB, request ms (512 prompt, 256 out): 1: **7.27, 138, 14.5, 1877**; 8: **9.15, 874, 18.3, 2357**; 32: **15.60, 2052, 31.2, 4001**; 64: **24.20, 2645, 48.4, 6194**; 128: **41.39, 3092, 82.8, 10579, does not fit**.

Part 2 (simulated timings, seed 2026; service = 7.5 ms × lognormal(σ=0.05) plus a 40 ms pause with probability 2%):
- Warm-up: first call +900 ms, calls 2–5 +20 ms: mean of 50 calls **28.79**, after dropping 10 **8.62**, median **7.65**.
- No synchronization: per-call timer **0.020** ms; synchronise once at the end **9.15** per call; true mean **9.15**.
- True distribution (10^6 samples): mean **8.31**, p50 **7.51**, p90 **8.04**, p99 **47.50**, p99.9 **48.14**.
- p99 estimates over 200 repeats, 5th–95th percentile range: n=100 **[8.42, 47.89]**; 1000 **[47.16, 47.70]**; 10,000 **[47.41, 47.56]**; 100,000 **[47.48, 47.52]**.
- MLPerf counts: **23,886**, **50,425**, **262,742** (match Table IV).
- Closed loop: **120 q/s, p50 7.51, p99 47.50**; open loop Poisson at 90%: **108 q/s, p50 43.09, p99 272.86**.

Readings: prefill is compute-bound above ~150 tokens and costs about 0.047 ms per token here; a decode step costs ~7 ms regardless of batch until the KV reads grow; batching multiplies tokens/s (138 → 2645) while each user's TBT and request time grow (1877 → 6194 ms); memory, not compute, stops batch 128. The p99 sits inside the rare-pause mode, so few samples give unstable p99s. A closed-loop test never queues.

## Exercises (with answers)

1. **Understanding.** Which phase dominates TTFT and which dominates the rest of a long answer, and why do they respond differently to batching? — Prefill (plus queueing) sets TTFT; decode steps set TBT and, for long answers, most of the total. Prefill already has many tokens per step, so it is compute-bound and batching adds little; a decode step has one token per request, so it is memory-bound and extra requests ride almost free until the step becomes compute-bound or the KV reads dominate.
2. **Hand calculation.** OPT-13B-like model (P = 13e9, 40 layers, d = 5120, fp16) on the same accelerator. KV per token = 2·40·5120·2 = 819,200 bytes (≈800 KB). Prefill of 1000 tokens: compute 2·13e9·1000/3e14 = 86.7 ms > memory (26e9 + 0.82e9)/2e12 ≈ 13.4 ms → 86.7 ms. Decode at batch 1 with 1000 cached: (26e9 + 819,200·1001)/2e12 = 13.4 ms. 200-token answer: 86.7 + 199·13.4 ≈ 2755 ms. MLPerf count for p97: z² = 6.635, p(1−p) = 0.0291, δ = 0.0015 → 85,811, rounded up to 11·8192 = 90,112 ("90K").
3. **Boundary / counterexample.** A team runs 100 requests back to back on a test box and reports p99 = 8.4 ms. Why might the production p99 be over 250 ms? — Two errors: with 100 samples, the p99 estimate ranged from 8.42 to 47.89 ms in the simulation because the rare pauses may or may not appear; and back-to-back (closed-loop) testing never builds a queue: at 90% load with Poisson arrivals the same service gave p99 272.86 ms. MLPerf's server scenario uses Poisson arrivals and 270K queries for p99 for these reasons.
4. **Transfer / method choice.** The model in Part 1 must meet a 20 ms TBT target at the highest throughput. Which batch size? — Batch 32 (15.60 ms, 2052 tokens/s); batch 64 breaks the target (24.20 ms). Check memory (31.2 GB fits) and that prefills scheduled between decodes do not stall streams (see continuous-batching: chunked prefill).
5. **Evidence judgment.** A vendor quotes offline throughput. What does that tell you about an interactive service? — Little on its own: in MLPerf v0.5 every system delivered less throughput under the server scenario's latency bound, by 3% to 50% depending on system and model. Ask for latency-bounded throughput (server scenario or equivalent) with the latency percentile and bound stated.

## Chinese terminology

| English | 中文 |
|---|---|
| inference latency | 推理延迟 |
| time to first token (TTFT) | 首词元延迟（TTFT） |
| time between tokens (TBT) | 词元间隔（TBT） |
| time per output token (TPOT) | 每输出词元时间（TPOT） |
| end-to-end latency | 端到端延迟 |
| normalized latency | 归一化延迟 |
| prefill / decode | 预填充 / 解码 |
| compute-bound / memory-bound | 计算受限 / 访存受限 |
| arithmetic intensity, ridge point | 算术强度、脊点 |
| tail latency, percentile | 尾延迟、百分位 |
| latency bound / constraint | 延迟上限 / 约束 |
| latency-bounded throughput | 延迟约束下的吞吐量 |
| single-stream / multistream / server / offline scenario | 单流 / 多流 / 服务器 / 离线场景 |
| system under test (SUT), load generator (LoadGen) | 被测系统（SUT）、负载生成器（LoadGen） |
| warm-up | 预热 |
| synchronization | 同步 |
| asynchronous execution | 异步执行 |
| just-in-time compilation | 即时编译 |
| caching allocator | 缓存分配器 |
| CUDA graph | CUDA 图 |
| closed loop / open loop | 闭环 / 开环 |
| confidence, margin | 置信度、误差幅度 |
| dynamic voltage and frequency scaling (DVFS) | 动态电压频率调节（DVFS） |
| service-level objective (SLO) | 服务等级目标（SLO） |
| token | 词元 |

## Pitfalls for the writer

- The accelerator and model in Part 1 are hypothetical; do not name a GPU. The ideal roofline overstates speed (Sarathi's 200 vs 500–600 tokens).
- TPOT is not defined in the sources read; present it as a common name for the mean TBT.
- MLPerf facts are from v0.5 (2019–2020); later rounds added LLM benchmarks — do not describe them (not read).
- The 40 ms pause is a stand-in for any rare slow event; do not attribute it to a specific cause.
- Percentile estimate ranges come from the simulation, not from any theorem quoted.
- "Coordinated omission" is not a term from the sources; describe closed-loop versus open-loop load without it.
