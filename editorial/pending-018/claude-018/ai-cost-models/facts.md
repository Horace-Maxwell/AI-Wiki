# ai-cost-models — fact sheet (batch 018)

## Scope

**This article answers:** how to estimate, on the back of an envelope, what it costs to train and to serve a model. Training: compute $C\approx6ND$ FLOPs, converted to accelerator-hours through peak throughput and utilization (MFU as defined in PaLM), then to money with a price per hour. Choosing model size and token count for a fixed budget (Chinchilla) only as far as it changes cost. Serving: cost per million tokens from throughput and hourly price, why batching lowers it, and how KV-cache memory caps the batch. Ownership: total cost of ownership (capital and operating costs), utilization, and renting versus buying. All prices are invented example values.

**Neighbouring topics (catalogue IDs):**
- Published, link: `scaling-laws` (fitting loss curves), `compute-optimal-training` (the allocation problem in depth, including inference budgets; do not repeat its derivation), `kv-cache`, `gpu-memory`, `memory-bandwidth`, `inference-latency` (roofline latency, TTFT/TPOT), `continuous-batching`, `batch-inference`, `distributed-training`, `data-parallelism`, `tensor-parallelism`, `pipeline-parallelism`, `mixed-precision`, `model-serving`, `quantization`, `gpu-computing`, `ai-hardware-history`.
- Later topic, inline code only: `energy-efficiency` (energy and carbon; leave them there).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `scaling-kaplan-2020-v1` (reuse, unchanged row) | arXiv 2001.08361v1 PDF (30 pp.), pdftotext. Read §1.1 summary equations 1.1–1.3, §1.3 Notation, p. 6 (C ≈ 6NBS; PF-day = 8.64e19 FLOPs), §2.1 (eqs. 2.1–2.2, Table 1, C ≈ 6N per training token, context term neglected when d_model ≫ n_ctx/12), §2.2–2.3, §3 opening, the sentence defining C = 6NBS in §3.1, eq. 5.4–5.5 context. |
| `scaling-hoffmann-2022-v1` (reuse, unchanged row) | arXiv 2203.15556v1 PDF (36 pp.), pdftotext. Read abstract, §1 (incl. Table 1), §3 opening and §§3.1–3.4 (incl. Tables 2–3, eqs. 1–4), §4 opening (Chinchilla 70B, 1.4T tokens, same FLOPs as Gopher; smaller inference cost), §4.1 first paragraphs, Appendix D.2 (eq. 10 values E = 1.69, A = 406.4, B = 410.7, α = 0.34, β = 0.28), Appendix F (FLOPs computation, Table A4, 6.3e23 vs 5.76e23 for Gopher). Not read: §4.2 evaluations, other appendices. |
| `chowdhery-palm-2022-scoped-018` (new) | arXiv 2204.02311v1 PDF (83 pp.), pdftotext. Read table of contents, §4.1 Training Efficiency (HFU vs MFU, Table 3), the sentence before §4.1 on cross-pod overlap, Appendix B Compute Usage (MFU formula, worked MFU numbers, Table 21, chip-hours). Environmental figures in Appendix B read but not used (left to `energy-efficiency`). Not read: §§1–3 beyond the TOC and opening, §4 before 4.1, §§5–14, other appendices. |
| `context-pagedattention-v1` (reuse, unchanged row) | arXiv 2309.06180v1 PDF (16 pp.), pdftotext. Read abstract, §1 (Fig. 1 memory layout: ~65% weights, ~30% KV cache for a 13B model on a 40 GB A100), §2.1–2.3 (prompt vs generation phase, memory-bound decoding, batching amortises weight movement), §3 opening ("Large KV cache": 800 KB per token for OPT-13B, up to 1.6 GB per 2048-token request) and §3.1 opening. Not read: §4 onward. |
| `barroso-datacenter-computer-2018-scoped-018` (new) | L. A. Barroso, U. Hölzle, P. Ranganathan, The Datacenter as a Computer: Designing Warehouse-Scale Machines, 3rd ed., Morgan & Claypool 2018/2019 (Springer reprint 2022, DOI 10.1007/978-3-031-01761-2), 201-page PDF from Springer, pdftotext. Read chapter 6 "Modeling Costs" in full (§§6.1–6.6, pp. 129–137) and front matter. Not read: other chapters. |

## Key claims

1. Kaplan et al. define N as non-embedding parameters, N ≈ 12 n_layer d_model² for their standard shape. [kaplan eq. 2.1]
2. A forward pass costs about 2N + 2 n_layer n_ctx d_model add-multiply operations per token; the factor 2 comes from multiply-accumulate. [kaplan eq. 2.2, Table 1]
3. Counting the backward pass as about twice the forward, training costs C ≈ 6N FLOPs per token; context-dependent terms are dropped when d_model ≫ n_ctx/12. Total training compute is C = 6NBS (B batch size in tokens, S steps), i.e. 6ND. [kaplan §2.1, §3.1, §1.3]
4. Kaplan et al. quote compute in PF-days: one PF-day = 10^15 × 24 × 3600 = 8.64e19 FLOPs. [kaplan §1.3 Notation, p. 6]
5. Hoffmann et al. count all FLOPs including embeddings (Appendix F); their count differs from 6ND by a ratio between 0.99 and 1.10 for six models from 73M to 6.8B parameters (Table A4), and they judge the difference too small to affect the analysis. For Gopher their count gives 6.3e23 versus 5.76e23 in Rae et al. [hoffmann App. F, Table A4]
6. Hoffmann et al. find that model size and training tokens should grow in equal proportion with compute: a = 0.50/0.49/0.46 and b = 0.50/0.51/0.54 for Approaches 1/2/3, against Kaplan's 0.73 and 0.27. [hoffmann §3, Table 2]
7. Their Table 3 (Approach 1) lists compute-optimal tokens and FLOPs per model size: 1B → 20.2B tokens, 1.21e20 FLOPs; 10B → 205.1B, 1.23e22; 67B → 1.5T, 5.76e23 (one Gopher budget); 175B → 3.7T; 1T → 21.2T. [hoffmann Table 3]
8. Approach 3 fits L(N, D) = E + A/N^α + B/D^β with E = 1.69, A = 406.4, B = 410.7, α = 0.34, β = 0.28, and gives N_opt = G (C/6)^a, D_opt = G^−1 (C/6)^b with G = (αA/(βB))^(1/(α+β)), a = β/(α+β), b = α/(α+β), under FLOPs ≈ 6ND. [hoffmann eq. 2, eq. 4, App. D.2 eq. 10]
9. For the Gopher budget (5.76e23 FLOPs) the paper projects an optimal size between 40B and 70B; Approach 3 (Figure 4) projects 40B. Chinchilla was trained at 70B parameters on 1.4T tokens with the same compute as Gopher (280B, 300B tokens). [hoffmann §3.3 Fig. 4 caption, §4, Table 1]
10. Hoffmann et al. note Chinchilla's smaller size reduces inference cost and memory footprint, and that fine-tuning and inference make up substantial compute. [hoffmann abstract, §1, §4]
11. Hardware FLOPs utilization (HFU) estimates observed hardware FLOPs over peak; it is implementation-dependent (e.g. rematerialization adds hardware FLOPs) and measured inconsistently. [palm §4.1]
12. Model FLOPs utilization (MFU) is observed throughput in tokens per second divided by the theoretical maximum throughput at peak FLOPs, counting only the forward and backward passes and not rematerialization. [palm §4.1, App. B]
13. MFU formula: with P the total peak matmul FLOP/s, the theoretical maximum throughput is R = P / (6N + 12LHQT) tokens/s, where 12LHQT is the self-attention matmul term (L layers, H heads, Q head dimension, T sequence length); MFU = observed tokens/s ÷ R. [palm App. B]
14. Reported MFUs: GPT-3 21.3% (V100), Gopher 30.8% (4096 TPU v3), Megatron-Turing NLG 30.2% (2240 A100), PaLM 540B 46.2% with attention and 45.7% without (6144 TPU v4). PaLM's HFU was 57.8%. [palm Table 3, §4.1]
15. PaLM 540B: 238.3K tokens/s at batch size 2048; MFU = 238.3e3 × 6 × 540e9 / (275e12 × 6144) = 45.7%; TPU v4 peak 275 TFLOP/s; MT-NLG: 312 TFLOP/s A100 peak, 65.43K tokens/s on 2240 GPUs → 29.7%. [palm App. B]
16. PaLM 540B was trained to 780 billion tokens with 2.56e24 training FLOPs (3.28 TFLOPs per token including attention; 4.10 including rematerialization). It ran on 6144 TPU v4 chips for 1200 hours and 3072 chips for 336 hours, including some downtime and repeated steps; the reported FLOPs exclude development, evictions and other inefficiencies. [palm App. B, Table 21]
17. LLM generation has a prompt (prefill) phase that parallelises well and a token-by-token generation phase that is memory-bound and underuses GPU compute; batching requests amortises the cost of moving weights. [vllm §2.1, §2.3]
18. For a 13B model on a 40 GB A100, about 65% of memory holds weights and close to 30% the KV cache. [vllm §1, Fig. 1]
19. KV cache per token for OPT-13B = 2 (key and value) × 5120 (hidden) × 40 (layers) × 2 bytes (FP16) ≈ 800 KB; a 2048-token sequence needs up to 1.6 GB; even with all memory given to KV cache, only a few tens of requests fit. Throughput is thus memory-bound. [vllm §3 "Large KV cache"]
20. TCO = data center depreciation + data center opex + server depreciation + server opex; capex is paid up front and depreciated, opex recurs (electricity, repairs, staff). [barroso §6 intro]
21. Servers are typically depreciated over 3–4 years; financing cost is added at a cost-of-capital rate (7–12% typical; 8% in their examples). [barroso §6.1]
22. In case study A (a $5,000 server in 2018), server capital costs dominate TCO (server amortization 61.9%; 64% of monthly cost related to server purchase and maintenance). With a cheaper, higher-power server and dearer electricity (case B), data center costs rise to 44% and energy to 19%. [barroso §6.3, Figs. 6.1–6.2]
23. Real data centers are rarely full; data center costs per server scale inversely with occupancy; a half-full data center raises the example server's 3-year TCO from $6,310 to $8,981. Cost per unit of useful work (e.g. per transaction) doubles if traffic halves. [barroso §6.4–6.5]
24. Renting: on-demand instances cost far more per hour than an owned server over three years ($19,972 vs about $8,000 in their example) but suit short or bursty needs; a 3-year commitment brought the cost to $8,987, about 45% of on-demand, competitive with owning. On-demand prices are high partly because the provider's on-demand pool runs well below 100% utilization; at 25% utilization the cost per hour is four times a baseload instance. [barroso §6.6]

## Equations

Training compute (Kaplan §2.1; Hoffmann eq. 4 constraint):

$$C\approx 6ND$$

$C$: training FLOPs; $N$: parameters; $D$: training tokens.

Accelerator-hours from utilization (definition of MFU rearranged; our formalisation):

$$H=\frac{C}{P_{\text{peak}}\cdot \text{MFU}\cdot 3600}$$

$H$: accelerator-hours; $P_{\text{peak}}$: peak FLOP/s per accelerator.

MFU (PaLM App. B, attention term dropped):

$$\text{MFU}=\frac{\text{tokens/s}\times 6N}{P}$$

$P$: total peak FLOP/s of all accelerators.

Serving cost per million tokens (our formalisation):

$$\text{cost per }10^6\text{ tokens}=\frac{\text{price per hour}}{3600\cdot \text{tokens/s}\cdot u}\times 10^6$$

$u$: fraction of paid hours with traffic.

Decode throughput, memory-bound toy model (our model; memory-bound decoding per vLLM §2.1; 2N forward FLOPs per token per Kaplan eq. 2.2):

$$\text{tokens/s}=\frac{b}{\max\left(\dfrac{W+b\,L\,k}{\text{BW}},\ \dfrac{2Nb}{P_{\text{peak}}}\right)}$$

$b$: batch; $W$: weight bytes; $L$: context tokens per sequence; $k$: KV bytes per token; BW: memory bandwidth.

Rent-versus-buy break-even utilization (our formalisation of Barroso §6.6 reasoning):

$$u^{*}=\frac{\text{owned cost per month}}{\text{rental price per hour}\times 730}$$

## Worked example (example.py; prices invented)

1. 6ND: GPT-3 175B × 300B → 3.15e23; Gopher 280B × 300B → 5.04e23 (paper's own count 5.76e23 / 6.3e23); Chinchilla 70B × 1.4T → 5.88e23; PaLM 540B × 780B → 2.53e24 (Table 21: 2.56e24 with attention). Hoffmann Table 3 vs 6ND: 1B: D/N 20.2, 1.21e20 vs 1.21e20; 10B: 20.5, 1.23e22 vs 1.23e22; 67B: 22.4, listed 5.76e23 vs 6.03e23 (1.5T is rounded).
2. PaLM MFU without attention 0.457. Chip-hours needed at that MFU 5.59e6; chip-hours reported 8.40e6; implied end-to-end utilization 0.304 (our calculation; reported hours include downtime and repeated steps).
3. 7B × 140B tokens = 5.88e21 FLOPs on an invented 400 TFLOP/s accelerator at an invented $2.50/hour: MFU 0.20 → 20417 accelerator-hours, 3.3 days on 256, $51042; 0.35 → 11667, 1.9 days, $29167; 0.50 → 8167, 1.3 days, $20417.
4. Chinchilla fit with the printed coefficients: a = 0.452, b = 0.548. C = 1e21: N_opt 1.82B, D_opt 91.4B, D/N 50.1, loss 2.329. C = 1e23: 14.60B, 1141.7B, 78.2, 2.005. C = 5.76e23: 32.19B, 2982.3B, 92.6, 1.931. Same C with N × 0.25 (8.0B): loss 1.954; × 4 (128.8B): 1.953. Note: the paper's Figure 4 projects 40B and Table 2 gives a = 0.46; the rounded printed coefficients reproduce neither exactly (our observation; the code cannot say why).
5. Serving 13B FP16 (26 GB weights; KV 819 KB per token — the vLLM paper's "800 KB" is 800 KiB) on an invented 80 GB, 2.0 TB/s, 400 TFLOP/s accelerator: context 1024 → 0.84 GB per sequence, at most 64 sequences; context 2048 → 1.68 GB, at most 32. Tokens/s and $ per 1M tokens at 100% / 40% busy: batch 1: 75, 9.32/23.30; batch 8: 489, 1.42/3.55; batch 32: 1211, 0.57/1.43; batch 64: 1606, 0.43/1.08. (Every sequence held at full context; prefill not modelled.)
6. Buy vs rent (invented): $250,000 8-accelerator server, 4-year straight-line, 8% interest on the full price, maintenance 5% of capex per year, $3,000/month hosting and power → $10917 per month; rent 8 × $2.50 = $20.00 per server-hour. Break-even 74.8% of hours used. Owned cost per used server-hour: 30% → $49.85, 60% → $24.92, 90% → $16.62 (vs $20.00). At 90% use owning is ahead by $106720 after 48 months.

## Exercises (with answers)

1. (Understanding) Why does MFU not count rematerialization, and why can HFU exceed MFU? Answer: MFU measures useful work toward tokens trained; recomputed activations trade compute for memory and are implementation-dependent, so counting them would reward wasted FLOPs. PaLM: HFU 57.8% vs MFU 46.2%.
2. (Hand calculation) A 3B model on 60B tokens, invented accelerator 200 TFLOP/s peak, MFU 0.4, $1.50 per hour (invented). Answer: C = 6 × 3e9 × 6e10 = 1.08e21; H = 1.08e21 / (2e14 × 0.4 × 3600) = 1.08e21 / 2.88e17 = 3750 accelerator-hours; $5625; on 64 accelerators ≈ 58.6 hours (2.4 days).
3. (Boundary) Someone uses 6ND for a 1B model with 32k-token context. Why can this underestimate? Answer: 6N drops the context term 2 n_layer n_ctx d_model per forward pass (Kaplan); it is small only when d_model ≫ n_ctx/12. With n_ctx = 32768, n_ctx/12 ≈ 2731, larger than d_model = 2048 for a model of that width, so attention FLOPs are no longer negligible. Also MFU, downtime and failed runs are outside 6ND.
4. (Hand calculation, serving) Price $4.00/hour (invented), throughput 2000 tokens/s, busy 50% of paid hours. Cost per million tokens? Answer: 4 / (3600 × 2000 × 0.5) × 1e6 = $1.11.
5. (Transfer/method choice) A team needs 8 accelerators for six weeks of experiments, then rarely. Buy or rent? Answer: rent; owning pays off only with high sustained utilization (74.8% in the toy) over the depreciation period; idle owned hardware costs the same. Barroso §6.6: on-demand suits short or bursty needs; long commitments approach owned cost.

## Chinese terminology

| English | Chinese |
|---|---|
| cost model | 成本模型 |
| FLOPs (count) / FLOP/s | 浮点运算次数 / 每秒浮点运算次数 |
| training compute | 训练计算量 |
| parameters / tokens | 参数 / 词元 |
| forward / backward pass | 前向传播 / 反向传播 |
| accelerator-hours, GPU-hours | 加速器小时、GPU 小时 |
| peak throughput | 峰值算力 |
| model FLOPs utilization (MFU) | 模型浮点运算利用率（MFU） |
| hardware FLOPs utilization (HFU) | 硬件浮点运算利用率（HFU） |
| rematerialization | 重计算 |
| compute-optimal | 计算最优 |
| serving cost | 推理服务成本 |
| throughput | 吞吐量 |
| batch size | 批大小 |
| KV cache | KV 缓存 |
| memory bandwidth | 内存带宽 |
| memory-bound | 受内存带宽限制 |
| prefill / decode | 预填充 / 解码 |
| total cost of ownership (TCO) | 总拥有成本（TCO） |
| capital expense / operating expense | 资本支出 / 运营支出 |
| depreciation | 折旧 |
| utilization | 利用率 |
| on-demand / committed | 按需 / 承诺使用 |
| break-even | 盈亏平衡 |

## Pitfalls for the writer

- Every price is invented; say so next to each number. The "example accelerator" is not a real product; its peak and bandwidth are round invented values. Real numbers quoted are only those from the papers (TPU v4 275 TFLOP/s, A100 312 TFLOP/s, PaLM throughput, Barroso's 2018 example dollars, which are their example values from 2018, not current quotes).
- "20 tokens per parameter" is a reading of Approach 1's Table 3, not a law; Approach 3 favours more tokens per parameter.
- 6ND counts model FLOPs only; real runs add attention terms, failures, restarts, evaluations and idle time. The 0.304 end-to-end figure is our calculation from PaLM's reported hours, which the paper says include downtime and repeated steps.
- Serving toy ignores prefill, variable lengths, KV fragmentation (vLLM's actual subject) and quantization; it is a teaching model.
- Do not discuss energy or carbon (PaLM App. B has them) — leave to `energy-efficiency`.
- The buy/rent toy uses simple interest on the full price (like Barroso's interest-only loan) and ignores resale value, staff and software costs.
