# energy-efficiency — fact sheet (batch 018)

## Scope

**This article answers:** how much energy training and running a model use, how that energy turns into carbon emissions, and which levers reduce either. Covered: energy = power × time × number of chips × PUE; what PUE measures and misses; carbon intensity of the grid (gross vs net accounting); measured vs estimated energy (TDP vs measured power; retroactive estimates that went wrong); the full development cost beyond the final run; embodied and idle emissions; inference energy at scale (per-request energy, idle power, batching); efficiency levers (model choice incl. sparse models, hardware, data centre, location and time, precision, batching) and their caveats, including the rebound worry stated in Patterson et al. fn. 22.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ai-cost-models` (money costs; it explicitly defers energy and emissions to this topic), `quantization`, `pruning`, `knowledge-distillation`, `mixed-precision`, `mixture-of-experts`, `edge-ai`, `mobile-inference` (phone power, thermal throttling), `gpu-memory`, `memory-bandwidth`, `inference-latency`, `batch-inference`, `dynamic-batching`, `continuous-batching`, `distributed-training`, `ml-monitoring`, `ml-observability`, `scaling-laws`, `compute-optimal-training`, `ai-hardware-history`, `gpu-computing`, `neural-architecture-search`.
- Unpublished, inline code only: `ai-environment` (wider environmental impacts: water, materials, society; batch 019/020).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `strubell-energy-nlp-2019-scoped-018` (new) | E. Strubell, A. Ganesh, A. McCallum, "Energy and Policy Considerations for Deep Learning in NLP", arXiv:1906.02243v1 (5 Jun 2019; arXiv comment: ACL 2019, Florence). 6-page PDF, pdftotext, read in full: abstract, §1 (Table 1), §2 methods (Eq. 1–2, Table 2), §2.1 models, §3, Table 3, §4.1–4.2 (Table 4), §5 conclusions, footnotes. References spot-checked only. |
| `patterson-carbon-training-2021-scoped-018` (new) | D. Patterson, J. Gonzalez, Q. Le, C. Liang, L.-M. Munguia, D. Rothchild, D. So, M. Texier, J. Dean, "Carbon Emissions and Large Neural Network Training", arXiv:2104.10350v3 (23 Apr 2021). 22-page PDF, pdftotext, read: abstract, §1, §2 (Tables 1–3, §§2.1–2.5), §3 (Table 4), §4.1–4.9, §5, footnotes 3–36, Appendix A, B, C, D. Not read: reference list beyond spot checks; figures only via captions. |
| `luccioni-bloom-carbon-2023-scoped-018` (new) | A. S. Luccioni, S. Viguier, A.-L. Ligozat, "Estimating the Carbon Footprint of BLOOM, a 176B Parameter Language Model", JMLR 24 (2023) 1–15 (submitted 1/23, published 6/23), CC BY 4.0; jmlr.org PDF, pdftotext, read pp. 1–12: abstract, §1–3 (Table 1), §4.1–4.4 (Tables 2–3, Figs. 2–3 captions), §5.1–5.3 (Tables 4–5), footnotes 1–3. Also skimmed arXiv:2211.02001v1 (3 Nov 2022) and compared key numbers: same figures; the JMLR Table 2 uses kW where v1 printed kWh. Not read: references. |

Not read: Lacoste et al. ML Emissions Calculator; CodeCarbon docs; Wu et al. "Sustainable AI"; Patterson et al. 2022 "will plateau, then shrink"; Kaack et al. 2022; Masanet et al. 2020; any grid-operator data. Statements about them are only as reported in the papers above.

## Key claims

1. Strubell et al. estimated training energy by sampling GPU power (nvidia-smi) and CPU power (Intel RAPL) while training each model for up to a day, then scaling to the published training time and hardware. [strubell §2]
2. Their formula: total power p_t = 1.58 · t · (p_c + p_r + g · p_g)/1000 kWh, where 1.58 is the 2018 global average PUE they used, and CO2e = 0.954 · p_t pounds, using the US EPA average of 0.954 lb CO2 per kWh. [strubell §2, Eq. 1–2]
3. Strubell Table 3: Transformer big on 8 P100s, 1515.43 W, 84 h → 201 kWh·PUE, 192 lb CO2e; the neural architecture search (NAS) estimate: 274,120 hours on 8 P100s → 656,347 kWh·PUE, 626,155 lb CO2e. TPU power and carbon were omitted for lack of public power data. [strubell Table 3]
4. Strubell's development case study: 4789 training jobs over 172 days, 9998 GPU-days (about 27 years), for one published model; tuning and R&D cost far more than a single training run. [strubell §4.2, Table 4]
5. Strubell recommendations: report training time and hyperparameter sensitivity; equitable compute access for academia; prioritise efficient hardware and algorithms (e.g. random or Bayesian search instead of grid search). [strubell §5]
6. Patterson et al.'s simplified footprint: (training energy + queries × energy per inference) × CO2e per kWh of the data centre; and for training, kWh = hours × number of processors × average power per processor × PUE / 1000, tCO2e = kWh × kg CO2e per kWh / 1000. [patterson §2, §2.5]
7. PUE is the data centre's energy overhead beyond what powers the computing equipment; 50% overhead means PUE 1.50. The US average was 1.58 in 2018 and 1.59 in 2020; the Google Iowa data centre used for Evolved Transformer had 1.11. [patterson §2.3]
8. Carbon intensity: US average 0.429 kg CO2e/kWh; the Iowa site's net figure after Google's 24/7 carbon-free energy matching was 0.080 (gross local grid 0.478 in December 2020). Gross = energy from the grid; net = after hourly, same-grid clean-energy purchases. [patterson §2.4, App. B, Table 1]
9. Measured power matters: Patterson et al. measured system power (memory, fans, host CPU, network) rather than TDP; TDP is a worst case. Theoretical performance/Watt exceeded measured by about 1.6× for TPUs and 3.5× for GPUs on average. [patterson App. A, §4.3]
10. The 2019 NAS estimate was too high: the search actually used a small proxy task. Correcting that alone gives about 18.7× lower (Appendix C); with the real hardware, PUE and grid it was 3.2 tCO2e, 88× below the 284 t estimate. [patterson §4.1, App. C–D]
11. Appendix D formula for the actual NAS: 6.8 days × 24 × 200 chips × 208 W × 1.10 / 1000 kWh × 0.431 kg/kWh = 3.2 tCO2e. [patterson App. D]
12. GPT-3 (estimated with OpenAI-measured values): 10,000 V100 GPUs, 14.8 days, 330 W, PUE 1.10, 1,287 MWh, 552 tCO2e at the US average 0.429. [patterson Table 4, §3, App. A]
13. Sparse mixture-of-experts: GShard-600B used 24 MWh and 4.3 net tCO2e; compared with dense GPT-3 it needed about 45× fewer processor-years, about 55× less energy and about 115× less gross CO2e. [patterson §3, Table 4]
14. Patterson et al. report that the choice of model, data centre and processor can change the footprint by up to about 100–1000×; location alone changes carbon-free energy share and CO2e about 5–10×. [patterson abstract, §4.5]
15. Inference: Patterson et al. cite NVIDIA's estimate that 80–90% of ML workload is inference and AWS's claim of 90%; with a 10/90 split, a model that doubles training energy can still lower total emissions if it cuts serving energy by 20%. Luccioni et al. note Meta reported inference as about one-third of its ML carbon footprint. [patterson §2; luccioni §4.4]
16. Time-shifting: Google deployed in 2020 a system that shifts non-urgent compute such as ML training to hours when carbon-free power is most plentiful. [patterson App. B fn. 33]
17. Rebound caveat (the only one in our sources): making training cheaper might lead more people to train the model and increase energy use; the authors judge this a better risk than inefficient models. [patterson fn. 22]
18. Patterson et al. evaluate operating emissions only, not manufacturing or recycling hardware. [patterson §1]
19. Calculators vs measurement: two online calculators differed from the measured gross CO2e by factors 0.53–1.64 and 0.91–2.42; measurement is preferred. [patterson §4.3]
20. BLOOM training: 1,082,990 GPU hours on A100 80GB GPUs (TDP 400 W), 433,196 kWh, French grid about 57 g CO2eq/kWh → 24.69 t dynamic emissions; the estimate uses TDP because real-time power was not tracked, GPU utilisation was near 100%, CPUs were ignored. [luccioni Table 1, §4.2]
21. BLOOM full estimate: embodied 11.2 t (servers and GPUs amortised over 6 years at 85% use), dynamic 24.69 t, idle 14.6 t, total 50.5 t; embodied ≈ 22%, idle ≈ 29%. [luccioni §4.1, §4.3, Table 3]
22. Idle measurement on the cluster: infrastructure 27 kW, idle 64 kW, dynamic 109 kW of 200 kW; only about 54% of power is attributable to running the code. PUE does not account for all infrastructure energy. [luccioni §4.3, Table 2]
23. BLOOM deployment: 16 A100 40GB GPUs on a cloud instance for about 18 days, 230,768 requests (average 558/hour) handled without batching, 914 kWh in total (GPU 75.3%, RAM 22.7%, CPU 2%); power 1252–2735 W, i.e. 78–171 W per GPU, far below TDP; about 0.28 kWh per 10 minutes even with almost no requests. [luccioni §4.4]
24. The authors attribute the low GPU load to unpredictable real-time requests that prevent batching, and note that about 75% of the instance's energy went to keeping the model in memory without use. [luccioni §4.4]
25. Comparison table: GPT-3 502 t (552 t with PUE), Gopher 352 t, OPT 70 t, BLOOM 25 t (30 t with PUE 1.2); the main reason BLOOM is lower is grid intensity (57 vs 231–429 g/kWh), even though BLOOM used more energy than OPT (433 vs 324 MWh). [luccioni §5.1, Table 4]
26. The whole BigScience workshop: 3.46 million GPU hours, 1,163 MWh, 66.29 t dynamic; intermediate models (35.8 t) exceeded the final model's 24.69 t; with embodied and idle about 123.82 t. [luccioni §5.2, Table 5]
27. Luccioni et al. recommend reporting energy, carbon intensity and PUE separately, plus R&D and evaluation emissions. [luccioni §5.3]

## Equations

Training or serving energy (Patterson §2.5 form):

$$E=\frac{t\cdot n\cdot \bar P\cdot \mathrm{PUE}}{1000}$$

$E$: energy in kWh; $t$: hours; $n$: number of chips; $\bar P$: average power per chip in watts (measured, or TDP as an upper bound); PUE: data-centre overhead factor (≥ 1).

Emissions:

$$C=E\cdot I$$

$C$: kg CO2e; $I$: carbon intensity of the electricity used, kg CO2e per kWh (gross grid or net after clean-energy matching — say which).

Energy per request:

$$e_{\text{req}}=\frac{E_{\text{period}}}{N_{\text{req}}}=\frac{P_{\text{idle}}\,T+\left(P_{\text{busy}}-P_{\text{idle}}\right)T_{\text{busy}}}{N_{\text{req}}}$$

$T$: length of the period; $T_{\text{busy}}$: time spent computing; $N_{\text{req}}$: requests served. (Our formalisation of the measured-energy-over-requests calculation.)

## Worked example (example.py)

Part 1 recomputes published numbers from stated inputs:
- Strubell Transformer big: 201.1 kWh × 0.954 = 191.9 lb (87.0 kg).
- Strubell NAS: 656,347 kWh → 626,155 lb = 284 t.
- Patterson actual NAS: 7,468 kWh × 0.431 = 3.22 t; ratio 88×.
- GPT-3: 1,289 MWh × 0.429 = 553 t (paper prints 1,287 MWh, 552 t; the gap comes from rounded inputs such as 14.8 days).
- BLOOM: 433,196 kWh × 0.057 = 24.69 t; × PUE 1.2 = 29.6 t (paper rounds to 30 t).
- BLOOM API: 914 kWh / 230,768 = 3.96 Wh per request (GPU share 2.98 Wh). Our division, not printed in the paper.

Part 2 (same chip energy as BLOOM, other data centres; PUE and intensity values are those quoted in the sources, the combinations are ours): PUE 1.58 & 0.429 → 684,450 kWh, 293.6 t; PUE 1.10 & 0.429 → 476,516 kWh, 204.4 t; PUE 1.10 & 0.057 → 27.2 t.

Part 3 (INVENTED daily intensity curve; 6-hour, 100 kW job, 600 kWh): start 18:00 → 239.2 kg; best start 07:00 → 106.9 kg; worst 17:00 → 241.9 kg; saving 55% vs 18:00; energy unchanged.

Part 4 (INVENTED server: idle 1.0 kW, busy 2.5 kW; batch time = fixed + per-query; 16-bit 0.40 + 0.020 b s, 8-bit 0.24 + 0.016 b s): busy energy per query 16-bit b=1 0.2917 Wh, b=8 0.0486, b=32 0.0226; 8-bit b=1 0.1778, b=8 0.0319, b=32 0.0163. Counting idle power at batch 1, 16-bit: 100 q/h → busy 1.2%, 10.18 Wh/query; 1000 q/h → 11.7%, 1.18 Wh; 5000 q/h → 58.3%, 0.38 Wh.

Interpretation: published numbers reproduce from four inputs; the grid factor dominates PUE in these examples (7.5× vs 1.44×); time-shifting cuts carbon, not energy; batching amortises fixed per-batch work (13× from b=1 to b=32 at 16-bit), lower precision helps less than batching here (by construction); at low traffic idle power dominates per-query energy, the pattern Luccioni et al. measured.

## Exercises (with answers)

1. (Understanding) Why can two runs that use the same kWh have emissions differing by 7×? Answer: emissions = energy × carbon intensity; BLOOM's 57 g/kWh vs GPT-3's 429 g/kWh is a 7.5× ratio. Location and time change intensity; PUE changes energy.
2. (Hand calculation) 64 GPUs, measured 300 W each, 10 days, PUE 1.2, grid 0.4 kg/kWh. Answer: E = 240 h × 64 × 300 × 1.2 / 1000 = 5,529.6 kWh; C = 2,211.8 kg ≈ 2.2 t. With TDP 400 W instead: 7,372.8 kWh, 2.95 t — 33% higher.
3. (Boundary) A team moves its job to the lowest-carbon hours and reports "we cut energy use by half". What is wrong? Answer: time-shifting changes intensity, not kWh (toy: 600 kWh either way, carbon 239 → 107 kg). Also net-vs-gross accounting and whether the clean supply is additional matter (Patterson App. B).
4. (Transfer / method choice) A chatbot gets 200 requests an hour on a dedicated multi-GPU server. Which lever first: 8-bit weights, bigger batches, or consolidating traffic/scaling down idle capacity? Answer: at low load idle power dominates (toy: 10.18 Wh/query at 100 q/h vs 0.29 Wh busy; BLOOM: ~0.28 kWh per 10 min with almost no requests); first raise utilisation (share the server, scale to zero, batch when latency allows), then precision. Measure before and after.
5. (Evidence judgment) A paper says its model's training "emitted 5 t CO2e". What do you ask? Answer: measured or TDP-based power? PUE included? Gross or net intensity, which grid and month? Final run only or including experiments (BLOOM: intermediate models exceeded the final run)? Embodied and idle included?

## Chinese terminology

| English | Chinese |
|---|---|
| energy efficiency | 能效 |
| energy consumption | 能耗（as in ai-cost-models zh） |
| power | 功率 |
| kilowatt-hour | 千瓦时 |
| Power Usage Effectiveness (PUE) | 电能使用效率（PUE） |
| carbon intensity (of the grid) | （电网）碳强度 |
| CO2 equivalent (CO2e) | 二氧化碳当量（CO2e） |
| gross / net emissions | 总排放 / 净排放 |
| carbon-free energy | 无碳能源 |
| thermal design power (TDP) | 热设计功耗（TDP）（as in mobile-inference zh） |
| embodied emissions | 隐含排放 |
| dynamic / idle consumption | 动态能耗 / 空闲能耗 |
| life cycle assessment | 生命周期评估 |
| neural architecture search | 神经架构搜索 |
| sparse mixture of experts | 稀疏混合专家 |
| time-shifting | 错峰调度（按时间转移） |
| batching | 批处理 |
| rebound effect | 反弹效应 |

## Pitfalls for the writer

- Strubell's 626,155 lb figure is for a hypothetical NAS on GPUs in an average US data centre with full-size runs; it was not the cost of training one model, and Patterson et al. say the press misattributed it. Do not call it "training a Transformer emits as much as five cars" etc.
- Patterson et al. are Google authors writing about Google's own data centres; net CO2e relies on Google's 24/7 matching accounting. Say so.
- BLOOM's training energy used TDP × GPU hours (an upper-bound proxy), not measurement; the deployment energy was measured with CodeCarbon.
- 3.96 Wh per request is our division of two published numbers for one 18-day, unbatched deployment; not a general figure for LLM queries.
- 80–90% inference share is NVIDIA's/AWS's claim cited by Patterson; Meta's one-third is cited by Luccioni. Present both; do not pick one as fact.
- The rebound point is one footnote's speculation; do not cite it as measured.
- Parts 3 and 4 of the example use invented numbers; they show directions, not magnitudes.
- Money costs belong to `ai-cost-models`; keep electricity prices out.
