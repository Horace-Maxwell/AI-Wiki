# ml-observability — fact sheet (batch 018)

## Scope

**This article answers:** once a monitor says something is wrong, how do you find out why? It covers the three telemetry types (metrics, logs, traces) and the OpenTelemetry vocabulary for them (signals, spans, SpanContext, trace and span IDs, context propagation, resources, exemplars, sampling), prediction logs that keep inputs, model version and feature values so failures can be replayed and sliced, slicing as the main root-cause tool for ML bugs, trace context that follows one request through a feature store and a model server, sampling and its effect on catching rare errors, LLM-specific telemetry (token counts, time to first token, per-step spans) as far as the OpenTelemetry GenAI conventions define it, and privacy limits on what to log.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-monitoring` (what to watch and when to alert; four golden signals, alert fatigue, label delay — do not repeat), `data-drift`, `deployment-strategies`, `canary-shadow`, `model-serving`, `inference-latency` (TTFT/TPOT in depth), `feature-stores`, `data-pipelines` (training–serving skew), `model-registry`, `multiple-testing`, `rag`, `agent-evaluation`.
- Batch-018 siblings / later, inline code only: `concept-drift`, `model-rollback`, `ml-testing`, `ml-ci-cd`, `slice-evaluation` (systematic slice evaluation offline), `privacy-engineering` (privacy methods in depth), `ml-incident-response`, `energy-efficiency`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sigelman-dapper-2010-scoped-018` (new) | Sigelman, Barroso, Burrows, Stephenson, Plakal, Beaver, Jaspan, Shanbhag, "Dapper, a Large-Scale Distributed Systems Tracing Infrastructure", Google Technical Report dapper-2010-1, April 2010. Google-hosted 14-page PDF, pdftotext, read in full: abstract, §§1–9, acknowledgments, references (spot). Cited by section. |
| `otel-spec-v1600-scoped-018` (new) | open-telemetry/opentelemetry-specification at tag v1.60.0 (commit 29ae8c7, released 2026-08-07). Read in full: specification/overview.md; context/README.md (overview through Set value); context/api-propagators.md lines 46–135 and 308–392 (overview, propagator types, carrier, inject/extract, TextMap opening, global propagators, propagators distribution, W3C Trace Context requirements); trace/sdk.md "Sampling" through "ParentBased" (lines 288–590); logs/data-model.md design notes, field table, Timestamp, ObservedTimestamp, trace context fields, Body, Resource, InstrumentationScope, Attributes, EventName; metrics/data-model.md Overview, Events→Data Stream→Timeseries opening, Exemplars, Data point flags opening; metrics/sdk.md "Cardinality limits" (configuration, overflow attribute, synchronous limits). Not read: trace/api.md, the rest of trace/sdk.md and metrics specs, baggage, resource SDK, glossary, W3C Trace Context itself. |
| `otel-genai-semconv-v1411-scoped-018` (new) | open-telemetry/semantic-conventions at tag v1.41.1 (commit ead83b9, released 2026-05-11; the last tag before the GenAI docs moved to a separate repository in v1.42.0, released 2026-06-12). Read: docs/gen-ai/README.md; gen-ai-spans.md inference span (attribute table and notes 1–17), retrieval span opening, execute-tool span opening, "Capturing instructions, inputs, and outputs" (full content, recording on attributes, external storage), streaming chunks heading; gen-ai-metrics.md client metrics intro, gen_ai.client.token.usage, gen_ai.client.operation.duration, server metrics intro, gen_ai.server.request.duration, time_per_output_token, time_to_first_token. Status of all GenAI conventions: Development. Not read: events, exceptions, agent spans, provider-specific pages, MCP page, JSON schemas, embeddings span. |
| `sre-monitoring-distributed-systems-scoped-018` (reuse, unchanged row) | Chapter 6 web page re-fetched 2026-12-04; re-read Definitions (root cause, white-box), Why Monitor? (ad hoc retrospective analysis / debugging), Black-Box Versus White-Box (telemetry for debugging; "how fast the web server perceives the database" example), Worrying About Your Tail, Choosing an Appropriate Resolution, As Simple as Possible (keep monitoring separate from profiling, log analysis, etc.). |
| `breck-ml-test-score-2017-scoped-017` (reuse, unchanged row) | PDF re-downloaded 2026-12-04; re-read Data 5 (privacy controls in the data pipeline), Monitor 3 (log a sample of serving traffic, identifiers per example), Monitor 6 (versions of code, data and model), Monitor 7 (bias on slices). |
| `shankar-operationalizing-ml-2022-scoped-018` (reuse, unchanged row) | PDF re-downloaded 2026-12-04; re-read §4.1 (monitoring and response task: slicing sub-populations) and §5.1.3 "Taming the Long Tail of ML Pipeline Bugs" in full. |

## Key claims

1. Dapper's motivating problem: one web-search query can touch thousands of machines and many services; an engineer looking only at overall latency may know there is a problem but not which service is at fault or why. [dapper §1]
2. Dapper's requirements were ubiquitous deployment and continuous monitoring (always on, because unusual behaviour is often hard to reproduce); design goals were low overhead, application-level transparency and scalability. [dapper §1]
3. Dapper models a trace as a tree of spans. Each span has a name, a span id and a parent id; spans without a parent are root spans; all spans of one trace share a trace id. Dapper's ids were probabilistically unique 64-bit integers. [dapper §2.1]
4. A span is a log of timestamped records (start, end, RPC timing, optional annotations); an RPC span usually holds client and server annotations, so clock skew matters; Dapper uses the fact that a client sends before the server receives to bound server timestamps. [dapper §2.1]
5. Dapper achieves transparency by instrumenting a few common libraries: the trace context (a small container with trace and span ids) lives in thread-local storage, callbacks carry their creator's trace context, and the RPC framework sends span and trace ids from client to server. [dapper §2.2]
6. Dapper lets developers add annotations (text or key-value); per-span annotation volume has a configurable upper bound. 70% of spans and 90% of traces carried at least one application annotation. [dapper §2.3, §3.3]
7. Privacy: Dapper stores RPC method names but logs no RPC payload data, because payloads may hold information that should not be disclosed even to engineers debugging performance; application annotations are the opt-in path for extra data. [dapper §2.6 "Security and privacy considerations"]
8. Sampling: Table 2 shows average latency rising 16.3% when every request is traced (1/1) and −0.20% (within error) at 1/1024; throughput changes are small. A rate as low as 1/1024 still gave adequate data for high-volume services; the first production version used a uniform 1/1024. [dapper §4.3, §4.4, Table 2]
9. Low-traffic workloads may miss important events at such rates; Dapper moved to adaptive sampling parameterised by a desired number of sampled traces per unit time, recording the sampling probability with each trace. [dapper §4.4]
10. For high-throughput services, "if a notable execution pattern surfaces once … it will surface thousands of times"; low-volume services can trace every request. [dapper §4.5]
11. A second sampling stage in collection hashes the trace id to a number z in [0,1] and keeps a span only if z is below a coefficient, so whole traces are kept or dropped together, never single spans. [dapper §4.6]
12. Dapper traces are joined to other systems through ids: exception reports carry trace and span ids and link to traces; common queries from a separate secure logs repository were joined on trace ids to list slow queries per subsystem. [dapper §6.1.1, §6.3]
13. Dapper's critical-path analysis showed that engineers "routinely guess wrong" about the root cause of poor end-to-end performance; momentary network degradation affected outlier latency far more than throughput. [dapper §6.3]
14. Limits: batching or coalescing can blame one traced request for a group's work; Dapper finds which part of a system is slow but not always the root cause (a request may be slow because others were queued ahead of it); kernel-level detail is hard to tie to user-level trace context. [dapper §7]
15. OpenTelemetry organises telemetry into signals (tracing, metrics, logs, baggage) that share one context-propagation subsystem but work independently. [otel overview "OpenTelemetry Client Architecture", "Tracing/Metric/Log/Baggage Signal"]
16. A distributed trace is a set of events triggered by one logical operation, consolidated across components; a trace is defined implicitly by its spans, as a directed acyclic graph with parent/child edges. [otel overview "Tracing Signal", "Traces"]
17. A span holds an operation name, start and finish timestamps, attributes (key-value pairs), events, the parent's span id, links, and its SpanContext. [otel overview "Spans"]
18. SpanContext must be propagated to child spans and across process boundaries; TraceId is 16 random bytes, SpanId 8 random bytes, TraceFlags 1 byte whose lowest bit is the sampled flag, plus Tracestate. [otel overview "SpanContext"; api-propagators "W3C Trace Context Requirements"]
19. Propagators inject context into a carrier (for example HTTP headers) and extract it on the other side; the W3C Trace Context propagator must parse and propagate the traceparent and tracestate headers. If extraction fails, the implementation must not throw and must keep any existing valid value. [otel api-propagators "Operations", "W3C Trace Context Requirements"]
20. Links can connect a span to several causally related spans, for example a batch operation started by many incoming items. [otel overview "Links between spans"]
21. A Resource describes the entity producing telemetry (for example cluster, namespace, pod, container). [otel overview "Resources"]
22. OpenTelemetry log records have optional TraceId, SpanId and TraceFlags fields, so a log line produced during a request can point to the span it belongs to. [otel logs data-model "Trace Context Fields"]
23. An exemplar attaches trace context (trace_id, span_id) and a value to a metric point, so a metric can be linked to example traces. [otel metrics data-model "Exemplars"]
24. Cardinality is the number of unique attribute combinations for a metric; SDKs should support a cardinality limit (default 2000) and report the excess under an overflow attribute otel.metric.overflow=true. [otel metrics sdk "Cardinality limits"]
25. Sampling in OpenTelemetry controls noise and overhead; it can happen before a trace is created or later in the Collector. The sampled flag propagates to child spans. The default sampler is ParentBased(root=AlwaysOn). The TraceIdRatioBased sampler must be deterministic on the trace id, so every child gets the same decision, and a higher-ratio sampler must keep every trace a lower-ratio one keeps; it is deprecated in favour of ProbabilitySampler (status Development in v1.60.0). [otel trace sdk "Sampling", "Built-in samplers"]
26. The OpenTelemetry Collector can do aggregation and sampling and can scrub personal information before export. [otel overview "Collector"]
27. OpenTelemetry GenAI conventions (status Development) define an inference span named "operation model" with attributes including gen_ai.request.model, gen_ai.response.model, gen_ai.usage.input_tokens, gen_ai.usage.output_tokens, gen_ai.response.finish_reasons and, for streaming, gen_ai.response.time_to_first_chunk; retrieval and execute_tool spans describe steps of a larger workflow. [genai spans "Inference", "Retrievals", "Execute tool span"]
28. GenAI metrics include gen_ai.client.token.usage (histogram of input and output tokens; billable tokens if both are reported), gen_ai.client.operation.duration (required), and server metrics gen_ai.server.time_to_first_token (queueing plus prefill) and gen_ai.server.time_per_output_token, computed as (request duration − time to first token) / (output tokens after the first). [genai metrics]
29. Prompts, instructions and outputs are considered sensitive and often large; instrumentations should not capture them by default but offer an opt-in. Recording on spans suits cases where privacy rules do not apply or storage complies (e.g. pre-production); for production, storing content externally with separate access control is recommended. gen_ai.input.messages is flagged as likely to contain user/PII data. [genai spans "Capturing instructions, inputs, and outputs", note 16]
30. Breck et al.: to detect training/serving skew, log a sample of actual serving traffic; adding identifiers at serving time allows direct example-by-example comparison. [breck Monitor 3]
31. Breck et al.: training data, validation data and vocabulary files can contain sensitive user data; programming errors and system changes can leak PII; budget time for privacy controls. [breck Data 5]
32. Breck et al.: measure prediction bias on slices; zero bias on a slice does not show a model is good, but bias is a useful canary. [breck Monitor 7]
33. Shankar et al.: ML bugs were mostly bespoke (e.g. a corrupted imputation value, half the keys of a JSON feature missing), yet symptoms were similar, and isolating bugs was almost always some variant of slicing data by customer groups or data points. One participant said the closest thing to a strategy was a high degree of observability in every part of the pipeline, with low friction to query and look at specific examples. [shankar §5.1.3]
34. SRE chapter: monitoring serves ad hoc retrospective analysis (debugging) as well as alerting; white-box telemetry is essential for debugging — to tell a slow database from a slow network, you need both how fast the web server perceives the database and how fast the database believes itself to be. [sre "Why Monitor?", "Black-Box Versus White-Box"]
35. SRE chapter: high-resolution measurement is expensive to collect, store and analyse; sampling and bucketing on the server keeps cost down. It also advises keeping basic monitoring separate from profiling, log analysis and other inspection systems, with simple integration points. [sre "Choosing an Appropriate Resolution", "As Simple as Possible"]

## Equations

Rare-error capture under head sampling (standard probability; our formalisation; Dapper reports the rates but not this formula):

$$\Pr(\text{at least one sampled error trace})=1-(1-qp)^{R}$$

$R$: requests in the period; $q$: probability a request hits the rare error; $p$: sampling rate. Expected sampled error traces $=Rqp$.

Consistent versus independent sampling across $h$ services (our formalisation; consistency per otel trace sdk and dapper §4.6):

$$P_{\text{complete}}=\begin{cases}p & \text{one decision per trace id}\\ p^{h} & \text{each service decides alone}\end{cases}$$

Slice score (our choice, a two-proportion z statistic; not from a source):

$$z_s=\frac{\hat a_{\bar s}-\hat a_s}{\sqrt{\hat a_s(1-\hat a_s)/n_s+\hat a_{\bar s}(1-\hat a_{\bar s})/n_{\bar s}}}$$

$\hat a_s$, $n_s$: accuracy and row count in slice $s$; $\bar s$: all other rows.

Time per output token (definition from genai metrics):

$$\text{TPOT}=\frac{T_{\text{request}}-T_{\text{first token}}}{n_{\text{out}}-1}$$

## Worked example (example.py; synthetic, numpy + hashlib)

Four parts, all synthetic.
1. Prediction log of 40000 rows: country (5), device (3), client app version (4.1 95%, 4.2 5%), model version (v7/v8, 50/50), purchase amount, history score, label from a fixed logistic rule. Hidden bug: android clients on app 4.2 send the amount in cents (×100). Printed: overall accuracy 0.758 vs 0.766 for the same day without the bug; v7 0.756, v8 0.759 (model version is not the cause).
2. Slice search over 62 slices (single columns and pairs, ≥200 rows), ranked by z: device=android & app=4.2: 864 rows, accuracy 0.374, z = 23.6; app=4.2: 1925 rows, 0.580, z = 16.3; app=4.2 & model=v8: 974 rows, 0.579, z = 11.5; app=4.2 & model=v7: 951 rows, 0.580, z = 11.2. Logged feature values give the root cause: median logged amount 3152 in the slice vs 33 elsewhere.
3. Traces of 20000 requests through gateway, feature store, model server and post-processing; 3% feature-store cache misses add about 120 ms. End-to-end p50 29.5 ms, p99 161.2 ms. Mean span time, all vs slowest 1%: gateway 3.1/3.1, feature store 10.0/159.0, model server 18.2/18.3, post-process 2.0/2.1; cache misses are 100% of the slowest 1% (3.0% overall). One illustrative LLM request (fixed numbers): retrieval 85 ms, time to first token 410 ms, total 2650 ms, 141 output tokens → 16.0 ms per output token after the first.
4. Sampling with a rare error in 1 of 10000 requests. Busy service, 10,000,000 requests/day: rate 1/1 → 1000 expected error traces/day; 1/16 → 62.50; 1/1024 → 0.98, P(at least one) 0.623. Quiet service, 20,000/day: 1/1 → 2.00, P 0.865; 1/16 → 0.12, P 0.118; 1/1024 → 0.00, P 0.002. Four services at rate 1/16: complete traces kept 0.0609 with a shared trace-id hash (simulated, expected 0.0625) vs 0.000015 = (1/16)^4 if each decides alone.

Interpretation: the aggregate moved less than one point while one slice fell to 0.374; slicing found the slice, and logged feature values showed why. The p99 is driven by one span; the trace says where, the cache-miss attribute says why. A sampling rate that is fine for a busy service is useless for a quiet one, which is why Dapper moved to adaptive sampling. Sampling decisions must be shared across services or complete traces vanish.

## Exercises (with answers)

1. (Understanding) Monitoring vs observability: a p99 alarm fires. What does each telemetry type add? Answer: the metric says that the p99 rose and when; traces of slow requests say which span took the time (in the toy, the feature store, 159.0 ms vs 10.0 ms on average); logs or span attributes say why (cache miss, error text). Exemplars and trace ids on logs let you jump between them.
2. (Hand calculation) Rare error 1 in 5000 requests; service handles 200,000 requests a day; head sampling at 1/100. Expected sampled error traces per day and P(none)? Answer: R q p = 200000 × 0.0002 × 0.01 = 0.4; P(none) = (1 − 0.000002)^200000 ≈ e^−0.4 ≈ 0.670. To expect at least 5 a day need p ≥ 5/40 = 0.125, so 1/8.
3. (Boundary) A team samples independently in each of 3 services at 10%. Why are their traces broken, and what fixes it? Answer: complete traces = 0.1³ = 0.001, so most stored traces lack some spans; base the decision on the trace id (deterministic hash, as Dapper's collection stage and OpenTelemetry's TraceIdRatioBased do) or let children follow the parent's sampled flag (ParentBased), giving 10% complete traces.
4. (Transfer/privacy) An LLM support bot: what to record on each request, and what not by default? Answer: record model name requested and returned, input and output token counts, finish reason, durations and time to first token, per-step spans (retrieval, model call, tool call), trace id; do not capture prompt and response text by default (OpenTelemetry GenAI conventions: opt-in only, flagged as likely PII; external storage with separate access control in production); redact before export.
5. (Evidence judgment) Overall accuracy fell from 0.766 to 0.758. A colleague says this is noise. What would you check? Answer: run a slice search on the prediction log; in the toy, android & app 4.2 has 864 rows at 0.374 (z = 23.6); then compare logged feature values in the slice with the rest (median amount 3152 vs 33). Beware multiple comparisons across many slices and that a slice may just be under-represented in training (Shankar §5.1.3).

## Chinese terminology

| English | Chinese |
|---|---|
| observability | 可观测性 |
| ML observability | ML 可观测性 / 机器学习可观测性 |
| telemetry | 遥测数据 |
| metric / log / trace | 指标 / 日志 / 追踪（trace） |
| distributed trace / distributed tracing | 分布式追踪 |
| span | span（跨度），first use 跨度（span），then span |
| root span | 根 span |
| trace ID / span ID | trace ID / span ID |
| trace context / context propagation | 追踪上下文 / 上下文传播 |
| propagator, inject, extract | 传播器、注入、提取 |
| attribute / event / link | 属性 / 事件 / 链接 |
| resource | 资源（Resource） |
| exemplar | 示例点（exemplar） |
| cardinality | 基数 |
| sampling, sampling rate | 采样、采样率 |
| head sampling | 头部采样 |
| adaptive sampling | 自适应采样 |
| prediction log | 预测日志 |
| slice, slicing | 切片、切片分析 |
| root cause | 根本原因 |
| critical path | 关键路径 |
| time to first token | 首词元时间 |
| time per output token | 每输出词元时间 |
| token | 词元 |
| PII | 个人身份信息（PII） |
| redaction | 脱敏 |
| Collector | Collector（采集器） |
| semantic conventions | 语义约定 |

## Pitfalls for the writer

- Do not say OpenTelemetry has exactly three signals: the spec lists tracing, metrics, logs and baggage. "Three telemetry types" is the common framing; say baggage is a fourth signal for passing values.
- GenAI conventions are status Development, pinned at semconv v1.41.1; they later moved repositories (v1.42.0). Do not present them as stable or final.
- TraceIdRatioBased is deprecated in favour of ProbabilitySampler in spec v1.60.0; describe the consistency requirement, not a recommended product setting.
- Dapper numbers (1/1024, 16.3%, 426 bytes per span, >1 TB/day) are Google's 2010 environment, not general guidance.
- Dapper's ids were 64-bit; OpenTelemetry's TraceId is 16 bytes (128-bit), SpanId 8 bytes.
- The slice score, the sampling formula and the consistent-vs-independent comparison are our own calculations, not from a source.
- The toy LLM request uses fixed numbers to show the TPOT formula; it is not a measurement.
- Do not claim the Collector or any tool guarantees privacy; the spec says it can scrub personal information.
- Leave energy and carbon to `energy-efficiency`; leave alert design to `ml-monitoring`.
