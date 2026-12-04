# continuous-batching — fact sheet (batch 018)

## Scope

**This article answers:** how an LLM server schedules work one model iteration at a time instead of one request at a time; why request-level batching wastes slots and delays new arrivals; how Orca makes iteration-level scheduling work with selective batching (flattened tokens for non-attention operators, per-request attention) and slot reservation; how vLLM couples iteration-level scheduling with paged KV-cache blocks, first-come-first-served order, preemption of the newest requests, swapping and recomputation; how prefills interfere with ongoing decodes (generation stalls, the prefill-prioritizing versus decode-prioritizing split); and how chunked prefill with stall-free batching (Sarathi-Serve) bounds every step with a token budget.

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `model-serving` (latency percentiles, Little's law, queueing, a first sketch of LLM serving), `kv-cache` (what is cached and why), `gpu-memory` (KV-cache arithmetic), `memory-bandwidth` (why decode is memory-bound, roofline), `autoregressive-models`, `speculative-decoding`, `tensor-parallelism`, `pipeline-parallelism`.
- Unpublished, inline code only: `dynamic-batching` (request-level batching under a delay budget, Triton, Clipper AIMD, and a first look at iteration-level scheduling — do not repeat its request-level-versus-iteration-level simulation; its aliases own "iteration-level scheduling/batching"), `inference-latency` (TTFT, TBT, measurement; sibling in this batch), `batch-inference`.
- Not covered: PagedAttention kernel internals, prefix caching and copy-on-write beyond one sentence, disaggregated prefill/decode serving beyond one paragraph (only Sarathi-Serve's description was read), speculative decoding, multi-replica load balancing, fairness schedulers.

## Kind and level

`engineering`, level `advanced` (builds on model-serving, kv-cache and memory-bandwidth).

## Sources actually read (2026-12-03, pdftotext output of the PDFs)

| ID | What was read |
|---|---|
| `yu-orca-2022-scoped-017` (row copied unchanged from `dynamic-batching/data.json`) | USENIX OSDI 2022 PDF, pp. 521–538. Read in full except references: abstract, §1, §2 (inference procedure, initiation and increment phases, K/V state), §3 (C1/S1, C2/S2), §4.1 (distributed engine, control/data plane), §4.2 (iteration-level FCFS, max batch size, Algorithm 1, slot reservation, pipelining), §5, §6 (setup, 6.1, 6.2 incl. batch size and homogeneous trace), §7, §8. Plots only through the text. |
| `context-pagedattention-v1` (existing row reused unchanged) | arXiv:2309.06180v1 (SOSP '23). For this topic: abstract, §1, §2.2–2.3, §3 (incl. 800 KB/token, three wastes), §4 intro, §4.1–4.3, §4.5 (scheduling and preemption, swapping, recomputation), §4.6 first part, §6.1 (baselines, workloads, metric), §6.2, §7.2 (block size), §7.1 (kernel microbenchmark), §7.3 (recompute vs swap), §8 Discussion (first paragraph), §9 "Comparison to Orca" (Related Work), §10 conclusion. §4.4 and §6.3–6.5 skimmed only. |
| `agrawal-sarathi-serve-2024-scoped-018` (new) | arXiv:2403.02310v3 (17 Jun 2024). Read in full except references and most of the artifact appendix: abstract, §1, §2.1–2.5, §3.1–3.3, §4.1–4.4, §5 intro, §5.1–5.4 (incl. Table 3 and Table 4), §6, §7. Figures only through captions and text. The acknowledgements thank "OSDI reviewers" and the artifact appendix refers to "the OSDI paper"; the venue OSDI 2024 is inferred from these and the arXiv date. |

Not read: the vLLM code base or docs, TensorRT-LLM docs, Sarathi (2023, arXiv 2308.16369), DistServe, Splitwise, FastServe, BatchMaker/cellular batching.

## Key claims

1. A generative Transformer must run the whole model once per output token; Orca calls one run an iteration, the first iteration processes all input tokens at once (initiation phase), later ones one token each (increment phase). [orca §2]
2. With request-level scheduling the engine keeps a batch fixed until every request in it finishes; a request that finished early cannot return, a new arrival waits for the whole batch, and the engine keeps computing for finished ("inactive") requests. [orca §1, §3 C1]
3. Iteration-level scheduling repeats three steps: pick requests, run one iteration on them, collect the output tokens; finished requests return at once and a new request can start after the current iteration. [orca §3 S1]
4. A pair of requests cannot be batched in the usual [B, L, H] way when both are in the initiation phase with different input lengths, both are in the increment phase at different token positions, or they are in different phases. [orca §3 C2]
5. Selective batching flattens all tokens of the batch into one [ΣL, H] tensor for non-attention operators (Linear, LayerNorm, Add, GeLU), splits it per request only for attention, and merges the outputs back; Orca's example batch has 7 tokens. [orca §3 S2]
6. Skipping batching for attention costs little because attention has no model parameters, so batching it would not reuse loaded weights; in the microbenchmark Orca's engine was similar or slightly worse than FasterTransformer for this reason. [orca §1, §6.1]
7. Orca's scheduler keeps iteration-level first-come-first-served order and has a max batch size knob, because throughput gains shrink and latency grows as batches get larger. [orca §4.2] Because a request's keys and values cannot be freed until it finishes, Orca reserves max_tokens KV slots for a request when it is first scheduled; otherwise the scheduler could deadlock with no room for the next token. [orca §4.2, Algorithm 1]
8. Orca pipelines batches across workers without micro-batches by keeping up to n_workers batches in flight. [orca §4.2]
9. On GPT-3 175B with a synthetic Poisson trace (inputs U(32,512), outputs U(1,128), no early end-of-sequence) Orca gave 6.81 req/s versus 0.185 req/s for FasterTransformer at a median normalized latency of 190 ms per token, 36.9×. [orca §6.2] Raising Orca's max batch size raised throughput without hurting latency in those runs, but the authors say there is no general guarantee. [orca §6.2]
10. Even with fine-grained batching, the number of requests in a batch is limited by GPU memory for the KV cache. [paged §3]
11. Earlier systems stored each request's KV cache contiguously and pre-allocated it for the maximum length, wasting memory as reserved slots, internal fragmentation and external fragmentation; only 20.4%–38.2% of their KV memory held actual token states in vLLM's measurements. [paged §1, §3]
12. For OPT-13B one token's KV cache takes 800 KB (2 × 5120 × 40 × 2 bytes), so a 2048-token request can need 1.6 GB. [paged §3]
13. PagedAttention splits a sequence's KV cache into fixed-size blocks that need not be contiguous; a block table maps logical to physical blocks; blocks are allocated on demand, so a request wastes at most part of its last block. [paged §4.1–4.3] vLLM's default block size is 16: smaller blocks underuse GPU parallelism, larger ones increase internal fragmentation. [paged §7.2]
14. In each iteration vLLM selects candidate sequences, allocates blocks for them, and concatenates all input tokens (whole prompts for prompt-phase requests, the latest token for generation-phase requests) into one sequence for the model. [paged §4.3]
15. vLLM schedules first-come-first-served; when it must preempt, it keeps the earliest requests and preempts the latest; it evicts all or none of a sequence's blocks and gang-schedules the sequences of one request. [paged §4.5]
16. Evicted blocks are restored either by swapping (copy to CPU memory; vLLM then accepts no new requests until preempted sequences finish; swap space is bounded by GPU KV memory) or by recomputation (prompt plus generated tokens become a new prompt, processed in one parallel prefill). [paged §4.5] Swapping suffers with small blocks because of many small CPU–GPU transfers; recomputation overhead does not depend on block size and was never above 20% of swapping's latency; for blocks of 16–64 both performed similarly end to end. [paged §7.3]
17. On ShareGPT vLLM sustained 1.7–2.7× higher request rates than Orca (Oracle) and 2.7–8× higher than Orca (Max) at similar latency; Orca was not public, so these are vLLM's re-implementations; for OPT-13B vLLM batched 2.2× more requests than Orca (Oracle). [paged §6.1, §6.2]
18. vLLM's authors call iteration-level scheduling and PagedAttention complementary: one interleaves requests, the other fits more of them into memory. [paged §9]
19. Prefill processes all prompt tokens in parallel and is compute-bound; decode processes one token per request and is memory-bound; batching raises decode throughput almost linearly but barely changes prefill throughput. [sarathi §1, §2.2, §3.1]
20. Decode-prioritizing schedulers (request-level, e.g. FasterTransformer) keep time-between-tokens low but waste throughput; prefill-prioritizing iteration-level schedulers (Orca, vLLM) admit new prompts eagerly, which raises throughput but delays ongoing decodes. [sarathi §1, §2.5, §3.2]
21. A generation stall happens when prefills are scheduled between a request's consecutive decodes; vLLM runs batches that are all prefill or all decode, Orca allows hybrid batches but a long prompt still makes the whole iteration slow; Sarathi-Serve shows a vLLM stall lasting several seconds (Yi-34B). [sarathi §1, §3.2, Fig. 1, Fig. 7]
22. Chunked prefill splits a prompt into near-equal compute chunks processed over several iterations; stall-free batching fills each step with all ongoing decodes first, then a partly done prefill, then new requests, within a token budget. [sarathi §4.1, §4.2, Algorithm 3]
23. Adding a full prefill to a decode batch (Orca-style hybrid) raised TBT by up to 28.3× compared with a decode-only batch in Sarathi-Serve's measurement. [sarathi §4.2, Fig. 9]
24. The budget is a trade-off: smaller budgets lower TBT but add overhead from lower GPU utilization and from re-reading earlier chunks' KV cache (the first of N chunks is loaded N−1 times); tile quantization made a 257-token chunk up to 32% slower than a 256-token one; the authors pick the budget by profiling with the Vidur simulator. [sarathi §4.3] Chunking overhead on prefill time was at most about 25% with 512-token chunks and almost negligible with 2048 (Yi-34B); the evaluation used budgets of 512 (strict SLO) and 2048 (relaxed), except 1536 for LLaMA2-70B relaxed. [sarathi §5.1, §5.4.1]
25. Sarathi-Serve reports up to 2.6× higher serving capacity than vLLM for Mistral-7B on one A100 and up to 3.7× for Yi-34B on two A100s, and up to 5.6× for Falcon-180B with pipeline parallelism; capacity is the highest load meeting a P99 TBT SLO (5× or 25× a decode iteration time) with median scheduling delay under 2 s. [sarathi abstract, §2.4, §5.1]
26. Under strict SLOs vLLM's capacity was about the same for max batch sizes 32, 64 and 128: generation stalls, not memory, capped it. [sarathi §5.2]
27. In the ablation (Yi-34B, budget 1024, openchat_sharegpt4) hybrid batching alone had P99 TBT 0.68 s and chunking alone P50 TTFT 1.04 s; together 0.14 s and 0.76 s. [sarathi §5.4.2, Table 4]
28. Reading the cache through block tables made vLLM's attention kernel 20–26% slower than FasterTransformer's; the authors note it affects only the attention operator. [paged §7.1]
29. Paging helps where memory allocation is dynamic and memory capacity bounds performance; for compute-bound non-LLM serving the extra indirection may degrade performance. [paged §8]
30. Disaggregated systems (Splitwise, DistServe, TetriInfer) run prefill and decode on different replicas, removing interference but requiring KV-cache migration; Sarathi-Serve did not compare them quantitatively. [sarathi §6]

## Equations

$$t_{\text{step}}=\max\left(t_W,\;c\,n\right)+\kappa\,C$$

Our toy step-time model: $n$ tokens processed in the step, $C$ cached tokens read by attention, $t_W$ the time to read the weights (memory floor), $c$ compute time per token, $\kappa$ read time per cached token. The max form follows Sarathi-Serve's $T=\max(T_{\text{math}},T_{\text{mem}})$ (§3.1) and its observation that linear-layer time is flat until a token threshold, then linear (§3.1, Fig. 6). Constants invented: 10 ms, 0.025 ms, 0.0001 ms.

$$u=\frac{\sum_i\left(p_i+g_i\right)}{\sum_i\left(p_i+m\right)}$$

Share of reserved KV slots holding real tokens when each running request $i$ with prompt $p_i$ and $g_i$ generated tokens reserves $p_i+m$ slots ($m$ = requested output limit). Our formula for Orca-style reservation.

$$w_i=B\left\lceil \frac{\ell_i}{B}\right\rceil-\ell_i\le B-1$$

Slots wasted by a sequence of $\ell_i$ cached tokens under paging with block size $B$ (our formula of vLLM's "waste limited to one block").

$$d+\sum_k c_k\le\tau$$

Stall-free batching: $d$ decode tokens plus prefill chunks $c_k$ must fit the token budget $\tau$ (Algorithm 3).

$$\sum_{j=1}^{N}(N-j)=\frac{N(N-1)}{2}$$

Extra chunk-KV loads when a prompt is split into $N$ chunks: the $j$-th chunk's cache is re-read by every later chunk (Sarathi-Serve §4.3 states the N−1, N−2, … pattern; the sum is ours).

## Worked example (`example.py`, numpy + stdlib, about 1 s)

Synthetic token-level simulation; no model runs. Step time from the toy model above. KV cache 16,384 token slots, block 16. 600 requests, Poisson arrivals, seed 18; 20% prompts uniform 1024–3072, rest 32–512 (mean prompt 635.9, 19% long in this draw); outputs uniform 8–256 (mean 135.6); clients ask for up to 512 tokens. Policies: `static` (request-level, max 16 per batch, reserves (longest prompt + 512) per request, streams tokens but keeps slots until the longest request ends), `reserve` (iteration-level, Orca-style hybrid steps with full prefill, reserves prompt + 512), `paged` (vLLM-style blocks on demand, prefill-only steps when a waiting request fits, otherwise decode; preempt the newest by recomputation), `chunked` (paged + Sarathi-style budget of 512 tokens, decodes first). Max 64 running for iteration-level policies.

Printed (req/s, tok/s, TTFT p50/p99 in s, TBT p50/p99/max in ms, mean running batch, KV real/held, preemptions):
- 2 req/s: static **2.04, 277, 6.00, 15.49, 11.2, 11.4, 11, 5.4, 32%, 0**; reserve **2.08, 282, 0.02, 0.08, 10.3, 10.9, 77, 3.1, 63%, 0**; paged **2.08, 282, 0.02, 0.08, 10.3, 21.1, 117, 3.2, 99%, 0**; chunked **2.08, 282, 0.02, 0.09, 10.3, 13.1, 14, 3.1, 99%, 0**.
- 8 req/s: static **2.23, 302, 94.95, 194.32, 11.2, 11.4, 11, 6.1, 32%, 0** (overloaded); reserve **7.63, 1034, 1.94, 5.15, 10.9, 50.5, 92, 12.2, 63%, 0** (cannot keep up); paged **8.12, 1101, 0.02, 0.81, 11.2, 73.3, 450, 14.6, 99%, 24**; chunked **8.12, 1102, 0.02, 0.40, 11.0, 14.3, 118, 12.5, 99%, 11**.

Readings (checked with a separate diagnostic run, not in the example): the 77 ms and 92 ms maxima for `reserve` are steps that carry long full prefills (3072 × 0.025 ≈ 77 ms); `paged` maxima come from prefill-only steps and from preempted requests; the two long gaps in the `chunked` run at 8 req/s (117.8 and 99.7 ms) belong to preempted requests (IDs 290 and 514) waiting to be recomputed. Static's low TBT matches the decode-prioritizing pattern; its cost is queueing (TTFT) and capacity.

Limits: one device, invented costs, no attention FLOPs, prefill of a recomputed request priced like any prefill, single seed, streaming assumed for static, the reservation policy is simplified (no buddy allocator), no swapping.

## Exercises (with answers)

1. **Understanding.** Why does selective batching split the batch only around attention? — Non-attention operators act on each token independently, so tokens from all requests can be stacked into one [ΣL, H] matrix and share one read of the weights. Attention must mix only tokens of the same request and reads each request's own keys and values, whose length differs; it has no weights, so batching it would save no weight reads.
2. **Hand calculation.** Toy model, 40 running decodes, 30,000 cached tokens, a new 2048-token prompt arrives. Full hybrid step: n = 2088 → max(10, 52.2) + 3.0 = 55.2 ms. Chunked with τ = 512: chunk 472, n = 512 → max(10, 12.8) + 3.0 = 15.8 ms (cached tokens grow slightly in later steps); the prompt needs ⌈2048/472⌉ = 5 steps. Paging: a 1000-token sequence with B = 16 uses 63 blocks = 1008 slots, wasting 8. Reservation: prompt 400, 100 tokens generated, limit 512 → u = 500/912 ≈ 55%.
3. **Boundary.** When does iteration-level scheduling bring little? — When all requests have the same lengths and arrive together, nothing finishes early and nobody waits mid-batch; Orca's homogeneous-trace experiment shows FasterTransformer improving with batch size there (Orca still won except at max batch 1). At very low load (batch of one) there is nothing to interleave: in the example at 2 req/s all iteration-level policies have the same throughput. And when memory is the limit, scheduling alone does not help (reserve at 8 req/s).
4. **Transfer.** A chat service with long retrieved documents in prompts and a strict 100 ms P99 TBT target: which scheduler? — Prefill-prioritizing scheduling will stall decodes whenever a long prompt is admitted (example: paged P99 TBT 73.3 ms, max 450 ms; Sarathi-Serve reports multi-second stalls). Use chunked prefill with a small budget (e.g. 512), accepting some prefill overhead and higher TTFT; consider disaggregated prefill/decode if fast interconnects exist, noting the KV migration cost.
5. **Evidence judgment.** "vLLM is 2–4× faster than Orca." What qualifies it? — Orca was re-implemented by vLLM's authors in three variants (Oracle, Pow2, Max); the metric is request rate at similar normalized latency on ShareGPT/Alpaca-shaped synthetic traces with OPT/LLaMA on A100s; gains are larger for long sequences and complex decoding, smaller when memory is ample (OPT-175B, Alpaca).

## Chinese terminology

| English | 中文 |
|---|---|
| continuous batching | 连续批处理 |
| in-flight batching | 在途批处理 |
| iteration-level scheduling | 迭代级调度 |
| request-level scheduling | 请求级调度 |
| iteration (one model pass) | 迭代（模型完整运行一次） |
| selective batching | 选择性批处理 |
| initiation phase / increment phase (Orca) | 起始阶段 / 增量阶段 |
| prefill / decode | 预填充 / 解码 |
| KV cache, block, block table | KV 缓存、块、块表 |
| slot | 槽位 |
| reservation | 预留 |
| internal / external fragmentation | 内部碎片 / 外部碎片 |
| preemption | 抢占 |
| swapping | 换出（换入换出） |
| recomputation | 重算 |
| first-come-first-served (FCFS) | 先到先服务（FCFS） |
| generation stall | 生成停顿 |
| chunked prefill | 分块预填充 |
| stall-free batching | 无停顿批处理 |
| token budget | 词元预算 |
| hybrid batch | 混合批 |
| prefill-prioritizing / decode-prioritizing | 预填充优先 / 解码优先 |
| time to first token (TTFT) | 首词元延迟（TTFT） |
| time between tokens (TBT) | 词元间隔（TBT） |
| serving capacity | 服务容量 |
| disaggregation | 预填充与解码分离部署 |
| normalized latency | 归一化延迟 |
| token | 词元 |

## Pitfalls for the writer

- "Continuous batching" is the industry name; the papers say iteration-level scheduling/batching (Orca, Sarathi-Serve) or fine-grained batching (vLLM). Do not claim a paper coined "continuous batching".
- vLLM numbers compare against its own Orca re-implementations; Orca's 36.9× is at one latency point on a synthetic trace with no early stopping.
- vLLM's prefill-only/decode-only batches are as described by Sarathi-Serve for the vLLM version it compared against (2023–2024); later vLLM versions may differ (not read). Say "as described in Sarathi-Serve".
- Sarathi-Serve numbers are "up to"; SLOs are relative to each model's decode time.
- The toy simulation's numbers are illustrations of mechanisms, not predictions of any system.
- Disaggregation: only Sarathi-Serve's two-sentence account was read.
