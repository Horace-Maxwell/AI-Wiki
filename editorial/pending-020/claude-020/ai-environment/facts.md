# ai-environment — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** Environmental impacts of AI: electricity, water, hardware and uncertainty
- **Title (zh):** AI 的环境影响：电力、水、硬件与不确定性
- **Description (en):** AI's footprint goes beyond the energy of one training run. Learn how data-centre electricity demand is estimated and projected, how AI uses water on site and at power plants, why manufacturing hardware can dominate emissions, when serving a model outweighs training it, and why every one of these numbers carries wide uncertainty.
- **Description (zh):** AI 的环境足迹不只是一次训练的耗电。本文介绍数据中心用电量如何估计和预测，AI 如何在现场和发电厂消耗水，为什么硬件制造的排放可能占大头，什么时候运行模型的能耗会超过训练，以及这些数字为什么都带着很大的不确定性。
- **Kind:** `concept`. **Level:** `intermediate`.
- **Contested topic.** Keep measured or reported values (IEA's 2024 estimate, Li et al.'s case-study inputs, Luccioni et al.'s measurements, company GHG reports cited by Gupta et al.) separate from projections (IEA scenarios to 2030/2035, Li et al.'s 2027 water projection). Attribute every number. Nothing after 2026-09-04.

## Scope

**This article answers:** the wider environmental picture of AI beyond the operating energy and carbon of training: (1) data-centre electricity demand at global scale and its scenario-based projection (IEA, April 2025); (2) water: withdrawal vs consumption, scope 1/2/3 water, how to estimate it, GPT-3 case study, and the carbon–water conflict in "when and where" (Li et al.); (3) embodied (manufacturing/"capex") emissions and lifecycle accounting, and why they grow in share as operation gets cleaner (Gupta et al.); (4) inference vs training: per-task inference energy and how many inferences equal the training energy (Luccioni, Jernite & Strubell); (5) uncertainty in all of these.

**Neighbouring topics (do not duplicate; link):**
- Published, link: [Energy and carbon of AI](/en/wiki/energy-efficiency/) — owns the operating-energy calculation (power × time × PUE), grid carbon intensity, the Strubell/Patterson/BLOOM training estimates and corrections, BLOOM's embodied 11.2 t and idle power, the 80–90% and one-third inference-share citations, and the efficiency levers. Do **not** restate those numbers; link there in one sentence ("for how to compute training energy and carbon, see …"). [AI cost models](/en/wiki/ai-cost-models/), [Inference latency and throughput](/en/wiki/inference-latency/), [GPU computing](/en/wiki/gpu-computing/), [Model quantization](/en/wiki/quantization/), [Knowledge distillation](/en/wiki/knowledge-distillation/), [Text-to-image generation](/en/wiki/text-to-image/) (image generation is the most energy-hungry task in Luccioni et al.).
- Batch-020 siblings, inline code only: `model-cards` (reporting energy/water in model cards), `ai-labor`, `ai-societal-scenarios`, `global-ai-governance`.

## Sources actually read (fetched 2026-12-05 with plain curl)

| ID | Full reference and URL | What was read |
|---|---|---|
| `iea-energy-and-ai-2025-scoped-020` (new) | International Energy Agency, "Energy and AI", special report, IEA, Paris, April 2025, licence CC BY 4.0. https://www.iea.org/reports/energy-and-ai | HTML of the Executive summary page (https://www.iea.org/reports/energy-and-ai/executive-summary), read in full; HTML of the chapter page "Energy demand from AI" (https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai), read: "What is a data centre?", "The outlook for energy demand from data centres", "Regional outlook" (text only; charts not read). Not read: the full PDF, methodology annex, other chapters including the water-related ones. |
| `li-thirsty-ai-water-2023-scoped-020` (new) | P. Li, J. Yang, M. A. Islam, S. Ren, "Making AI Less 'Thirsty': Uncovering and Addressing the Secret Water Footprint of AI Models", arXiv:2304.03271v5 (26 Mar 2025; first version 2023). https://arxiv.org/abs/2304.03271v5 | Whole paper read as pdftotext output: abstract, §1, §2.1 (withdrawal vs consumption), §2.2.1–2.2.3 (scope 1/2/3 water), §3.1–3.2 (operational and embodied water formulas), §3.3 case study with Table 1 (US-average and per-location rows; layout extraction checked against the formula), §3.3.2 inference, Fig. 2 caption, §4 recommendations, §5 conclusion. References skimmed only. Earlier versions (v1–v4) not read; their numbers differ and must not be used. |
| `gupta-chasing-carbon-2020-scoped-020` (new) | U. Gupta, Y. G. Kim, S. Lee, J. Tse, H.-H. S. Lee, G.-Y. Wei, D. Brooks, C.-J. Wu, "Chasing Carbon: The Elusive Environmental Footprint of Computing", arXiv:2011.02839v1 (28 Oct 2020; arXiv comment: to appear in IEEE HPCA 2021). https://arxiv.org/abs/2011.02839v1 | Abstract, §I introduction incl. contributions list and Figs 1–2 captions, §II.A (GHG Protocol scopes 1–3 for technology companies), §IV opening, §IV.A (Takeaway 7: Google 2018 and Facebook 2019 scope 3 vs scope 2), Fig. 11–12 captions, §IV.B Takeaways 8–9. Not read: §III mobile analysis in detail (only the contributions summary), §IV.B case study details, §V–VI, references. The HPCA proceedings version was not read. |
| `luccioni-power-hungry-2024-scoped-020` (new) | A. S. Luccioni, Y. Jernite, E. Strubell, "Power Hungry Processing: Watts Driving the Cost of AI Deployment?", ACM FAccT '24 (Rio de Janeiro, June 2024), arXiv:2311.16863v3 (15 Oct 2024), doi 10.1145/3630106.3658542. https://arxiv.org/abs/2311.16863v3 | Abstract, §1 introduction, §2 previous work, §3 methodology (multi-purpose models paragraph, hardware and measurement, totals), §4 opening, §4.1 task-specific analysis with Table 2 caption and text, §4.3 training vs inference with Table 5, §5 discussion takeaways. Not read: §4.2 in detail, Tables 3–4 numbers, appendix. |

Not read and not cited: LBNL "2024 United States Data Center Energy Usage Report" (Shehabi et al.; the PDF request returned HTTP 202 with an empty body and was not retried) — any LBNL number may appear only as "Li et al. cite the 2024 US data-centre report…"; Google/Microsoft/Meta sustainability reports (only as cited inside Li et al. or Gupta et al.); de Vries (2023); IEA's 2024 electricity report; any ISO/IEC standard.

## Key claims (each with locator)

### Electricity demand at global scale (IEA, April 2025)
1. IEA estimates data centres used around 415 TWh in 2024, about 1.5% of world electricity consumption; the US had 45%, China 25%, Europe 15%. [iea Executive summary]
2. Growth: around 12% per year since 2017 (executive summary) / over the last five years (chapter), more than four times faster than total electricity consumption. [iea ES; "Energy demand from AI"]
3. Base Case projection: around 945 TWh by 2030 (just under 3% of global electricity consumption in 2030; about 15% a year from 2024), around 1,200 TWh by 2035. Across sensitivity cases (Lift-Off, High Efficiency, Headwinds) the 2035 range is 700–1,700 TWh; in the High Efficiency case demand is 20% lower in 2035 than the Base Case. [iea ES; chapter]
4. IEA says there is substantial uncertainty both about data-centre consumption today and in the future, hence its scenario approach; its key modelling input is near-term industry projections of server shipments. [iea chapter "The outlook…"]
5. In the Base Case, electricity use by accelerated servers (mainly driven by AI) grows about 30% a year vs 9% for conventional servers; accelerated servers account for almost half of the net increase in data-centre consumption. [iea chapter]
6. Data centres account for around one-tenth of global electricity demand growth to 2030 (less than industrial motors, air conditioning or electric vehicles), but more than 20% of demand growth in advanced economies and are geographically concentrated (nearly half of US capacity in five regional clusters). [iea ES]
7. Inside a data centre, servers are on average around 60% of electricity; cooling ranges from about 7% (efficient hyperscale) to over 30% (less efficient enterprise). [iea chapter "What is a data centre?"]
8. Emissions from data-centre electricity: 180 Mt CO2 "today" to 300 Mt in the Base Case by 2035 and up to 500 Mt in Lift-Off, below 1.5% of energy-sector emissions; IEA's view is that fears that AI will accelerate climate change appear overstated, as do expectations that AI alone will solve it. Attribute this as IEA's assessment. [iea ES last sections]

### Water (Li et al., v5)
9. Water withdrawal = freshwater taken from ground or surface sources; water consumption = withdrawal minus discharge (evaporated, transpired, incorporated or otherwise removed); by default "water footprint" in the paper means consumption. [li §2.1]
10. Three scopes: on-site cooling (scope 1), off-site water for electricity generation (scope 2), supply-chain water for server manufacturing (scope 3). [li §2.2]
11. Cooling towers evaporate part of the water; with good water quality roughly 80% of withdrawal is evaporated; data centres can evaporate about 1–9 L per kWh of server energy (1 L/kWh as one company's annualised global figure; 9 L/kWh for a large commercial data centre in an Arizona summer), and on-site efficiency worsens in hot weather. Dry coolers use no on-site water but more cooling energy. [li §2.2.1]
12. Scope-2 water: the paper quotes US national averages of about 43.8 L/kWh withdrawal and 3.1 L/kWh consumption for electricity generation. [li §2.2.2]
13. Scope-3: chip fabrication needs ultrapure water; the paper calls scope-3 water "likely significant" but says data are limited, and excludes it from its case study. [li §2.2.3, §3.3]
14. Operational water formula: sum over time of energy × (on-site WUE + PUE × off-site water intensity); embodied water is amortised over server lifetime. [li §3.1–3.2]
15. GPT-3 case study (estimate, not measurement): training energy 1,287 MWh (taken from earlier work); with Microsoft's US-average PUE 1.17, on-site WUE 0.55 L/kWh and off-site 3.142 L/kWh, training consumes about 5.4 million L in total, 0.708 million L on site; the actual training location is not public, so the paper reports a range of locations (Table 1). [li §3.3.1, Table 1]
16. For inference they assume 0.004 kWh per medium-length request; US-average figures give about 16.9 mL per request, i.e. about 29.6 requests per 500 mL; across locations the paper summarises roughly 10–50 requests per 500 mL (Table 1 range 10.5 to 70.4). The authors call this conservative; other estimates of per-request energy for comparable models are higher (0.010–0.016 kWh). [li §1, §3.3.2, Table 1]
17. Projection (attributed): global AI demand could account for 4.2–6.6 billion m³ of water withdrawal in 2027 (more than 4–6 times Denmark's annual withdrawal or half the UK's); 0.38–0.60 billion m³ consumption. Based on an electricity estimate of 85–134 TWh for global AI in 2027 that the paper cites. [li abstract, §1]
18. Water and carbon efficiency are not aligned: in a five-day Virginia snapshot the hourly scope-2 carbon and water intensities had a Pearson correlation of only 0.06; to cut carbon one may "follow the sun", to cut water "unfollow the sun" (avoid hot hours). [li Fig. 2 caption, §4]
19. Recommendations: report water (scopes 1 and 2) in model cards or cloud dashboards; schedule training and inference by when and where water efficiency is better. [li §4]
20. Second-hand facts in Li et al. (attribute as "Li et al. cite"): one technology company's own data centres consumed over 23 billion L for on-site cooling in 2023, nearly 80% potable; the 2024 US data-centre energy report projects on-site US data-centre water consumption of about 150–280 billion L in 2028. [li §1]

### Embodied emissions and lifecycle (Gupta et al.)
21. Gupta et al. split computing's carbon footprint into opex-related (hardware use, operational energy) and capex-related (facility construction, chip manufacturing: materials, fabrication, packaging, assembly). [gupta §I]
22. GHG Protocol scopes for technology companies: scope 1 direct (fuels, refrigerants, chemicals and gases in fabs); scope 2 purchased energy; scope 3 the supply chain, including hardware manufacturing and construction. [gupta §II.A]
23. With renewable energy purchases, operational emissions fall while energy use grows; Facebook's Prineville data centre's energy use rose 2013–2019 while operational carbon fell to nearly zero by 2019. [gupta §I, Fig. 2]
24. Company reports: Google 2018 scope 3 about 21× scope 2 (14,000,000 vs 684,000 t CO2); Facebook 2019 about 23× (5,800,000 vs 252,000 t); capital goods were up to 48% of Facebook's 2019 scope 3. Gupta et al. note disclosure practices were changing, so reported scope 3 should be read as a lower bound. The passage does not say whether these scope-2 figures are location- or market-based (Fig. 11 plots both kinds); do not state which. [gupta §IV.A, Fig. 11–12]
25. For phones, manufacturing's share of life-cycle carbon rose from 49% (iPhone 3GS) to 86% (iPhone 11); amortising a Pixel 3's manufacturing carbon would require about three years of continuous MobileNet inference. [gupta §I contributions]
26. Takeaway: when hardware runs on renewable energy, manufacturing begins to dominate the footprint. [gupta §IV.B Takeaway 9]
27. Luccioni et al. note that embodied emissions are often left out because hardware makers are not transparent, and cite an estimate that embodied carbon is up to 50% of an LLM's footprint on Meta's cluster (second-hand). [luccioni-php §2]

### Inference vs training (Luccioni, Jernite & Strubell 2024)
28. They measured inference energy for 88 models on 10 tasks and 30 datasets, 1,000 queries per dataset, on one node of 8 NVIDIA A100 80GB GPUs on AWS us-west-2 (average 297.6 g CO2e/kWh), using Code Carbon; all experiments used 754.66 kWh and emitted 178.97 kg CO2e. [luccioni-php §1, §3]
29. Mean energy per 1,000 inferences ranged from about 0.002 kWh (text classification) to about 2.9 kWh (image generation), a factor of over 1,450; generative tasks used over 10 times more than discriminative ones; image generation about 60 times more than text generation (0.047 vs 2.9 kWh). [luccioni-php §4.1]
30. Multi-purpose (zero-shot) generative models used more energy than task-specific models for the same discriminative task, and the gap grows with output length. [luccioni-php §5]
31. Training + fine-tuning energy divided by energy per inference gives a "cost parity": about 205 million inferences for BLOOMz-560M to about 593 million for BLOOMz-7B (training energy 51,686 kWh + fine-tuning 7,571 kWh; 1.0×10⁻⁴ kWh per inference). They argue a popular deployed model could reach parity within weeks or months, but note BLOOMz is not deployed like ChatGPT; training-energy numbers come from the BLOOM paper and fine-tuning from BLOOMz logs. [luccioni-php §4.3 Table 5, §5]
32. They cite company figures: AWS 80–90% of ML cloud demand is inference; Meta (2021) about one third of its ML carbon footprint; Google (2022) 60% of ML energy for inference vs 40% for training — different companies, definitions and years (second-hand; the first two are already in energy-efficiency, so mention only the Google 60/40 figure if needed, attributed). [luccioni-php §1]

### Uncertainty (synthesis; each piece attributed above)
33. IEA: substantial uncertainty about today's consumption and the future; 2035 range spans more than a factor of two (700–1,700 TWh). [iea]
34. Li et al.: training location unknown, energy per request assumed, EWIF varies by source (3.14 vs 4.35 L/kWh for the US), scope 3 excluded, results differ several-fold by location. [li §3.3]
35. Gupta et al.: scope-3 disclosure changing; market- vs location-based scope 2 give different pictures. [gupta §IV]
36. Luccioni et al.: single hardware/region setup; inference energy depends on task, output length, model and batch; no standard methodology across tools. [luccioni-php §2–3, §5]

## Equations

$$W_{\mathrm{op}}=\sum_{t=1}^{T} e_t\left(\rho_{1,t}+\theta_t\,\rho_{2,t}\right)$$
Li et al.'s operational water consumption: $e_t$ = server (IT) energy in time slot $t$ (kWh); $\rho_{1,t}$ = on-site water use effectiveness (L/kWh); $\theta_t$ = PUE; $\rho_{2,t}$ = off-site electricity water intensity factor (EWIF, L/kWh). Plain reading: cooling water scales with server energy, power-plant water with total facility energy. [li §3.1]

$$W_{\mathrm{emb}}=\frac{T}{T_0}\,W$$
Embodied water: manufacturing water $W$ spread over the server lifetime $T_0$; a job lasting $T$ is charged its share. The same amortisation is used for embodied carbon in the example. [li §3.2]

$$N^{*}=\frac{E_{\mathrm{train}}+E_{\mathrm{finetune}}}{e_{\mathrm{inf}}}$$
Number of inferences whose total energy equals the energy of training and fine-tuning (Luccioni et al. Table 5: "cost parity"). Plain reading: after $N^*$ requests, serving has used as much energy as building the model.

## Worked example (example.py; deterministic, < 1 s)

Part 1 recomputes published figures from stated inputs; Parts 2–4 use invented numbers only. The two "sites" are invented: A has a solar-heavy grid (carbon dips at midday) and a hot afternoon (on-site WUE peaks around 15:00); B has a hydro grid (very low carbon, but high off-site water intensity 9.0 L/kWh, like hydro evaporation in Li et al.'s framework). Training and serving energy are spread evenly over the day in Part 2.

Prints:
- **Part 1:** GPT-3 training water with US-average inputs 5.439 million L, on-site 0.708 million L (matches Li et al. Table 1); 16.9 mL per request; 29.6 requests per 500 mL; BLOOMz-7B parity 593 million inferences (matches Table 5's 592,570,000).
- **Part 2 (invented model: 300 MWh training IT energy, 0.003 kWh per request, 2 million requests/day, PUE 1.2, 64 training servers for 30 days, 40 serving servers, 4.0 t CO2e embodied per server, 4-year life):** inference 6,000 kWh/day; inference energy equals training energy after 50.0 days.
  - Site A: CO2e train 127.8 t, inference 933.1 t, embodied 45.3 t; total 1106.2 t; embodied share 4%. Water: train 0.95 million L, inference 6.94 million L.
  - Site B: CO2e train 10.8 t, inference 78.8 t, embodied 45.3 t; total 134.9 t; embodied share 34%. Water: train 3.27 million L, inference 23.87 million L.
  - Reading: the clean grid cuts carbon about eightfold but raises water about 3.4-fold here (illustrative values); on the clean grid embodied emissions rise from 4% to 34% of the total — Gupta et al.'s pattern in miniature.
- **Part 3 (10-hour, 10 MWh job at site A):** lowest-carbon start 07:00 → 2.76 t CO2e, 35.5 thousand L water; lowest-water start 00:00 → 4.87 t, 26.0 thousand L. Carbon and water pick different hours ("follow" vs "unfollow the sun").
- **Part 4 (sensitivity, one-year CO2e):**
  - Site A, base 1106.2 t: train_mwh ×0.5/×2 → 1042.2/1234.0; kwh_per_request → 639.6/2039.2; requests_per_day → 639.6/2039.2; grid_scale → 575.7/2167.1; embodied_t_per_server → 1083.5/1151.4. All five together (each factor log-uniform between ½ and 2, 2,000 draws, seed 7, not tuned): 5th 437.0, median 1170.6, 95th 3339.2; 95th/5th = 7.6.
  - Site B, base 134.9 t: train_mwh → 129.5/145.7; kwh_per_request → 95.5/213.7; requests_per_day → 95.5/213.7; grid_scale → 90.1/224.5; embodied_t_per_server → 112.3/180.2. All five: 5th 71.7, median 145.9, 95th 329.9; 95th/5th = 4.6.
  - Reading: on the dirty grid the usage inputs dominate; on the clean grid embodied emissions matter almost as much as grid intensity. Plausible-looking factor-of-two uncertainties compound into a spread of about 5–8 times.

## Exercises (with answers)

1. **Understanding.** Why can a data centre's water consumption be much smaller than its water withdrawal, and which matters for a drought-stricken river basin? Answer: withdrawal counts all water taken; consumption only what is not returned (mainly evaporated). In cooling towers roughly 80% of withdrawal is evaporated (Li §2.2.1). Consumption reflects the loss to downstream users; withdrawal reflects competition for the source. Both matter; consumption is the default "footprint" in Li et al.
2. **Hand calculation.** A job uses 2,000 kWh of server energy in a data centre with PUE 1.25, on-site WUE 0.4 L/kWh, and EWIF 3.0 L/kWh. Compute on-site, off-site and total water consumption. Answer: on-site 2,000 × 0.4 = 800 L; off-site 2,000 × 1.25 × 3.0 = 7,500 L; total 8,300 L. Off-site dominates here; a data centre with zero on-site water use is not water-free.
3. **Hand calculation (parity).** A model took 20,000 kWh to train and 2,000 kWh to fine-tune; each inference uses 2×10⁻⁴ kWh. How many inferences until serving equals training+fine-tuning? At 5 million requests per day, how many days? Answer: 22,000 / 0.0002 = 110 million inferences; 110 / 5 = 22 days.
4. **Boundary / counterexample.** A provider buys renewable electricity and reports near-zero operational emissions. Is the model's footprint near zero? Answer: no. Market-based scope 2 may be near zero, but location-based emissions, scope-3 manufacturing and construction remain; Gupta et al. show that for Google and Facebook scope 3 was 21–23 times scope 2 in 2018/2019 reports, and Part 2 of the example shows embodied share rising to 34% on a clean grid. Water from cooling and from hydro or thermal generation also remains.
5. **Evidence judgment.** A headline says "AI will use 945 TWh by 2030". What is wrong with it? Answer: the 945 TWh is IEA's Base Case projection for all data centres, not AI alone; accelerated servers (mainly AI) account for almost half of the projected increase. It is one scenario among cases spanning 700–1,700 TWh by 2035, and IEA itself says today's consumption is uncertain.
6. **Transfer / method choice.** You must cut both carbon and water for a nightly batch training job. What do you need, and what can go wrong? Answer: hourly (or finer) grid carbon intensity and EWIF for candidate regions, plus on-site WUE as a function of weather; then schedule with both objectives (or a weighted cost). Li et al.'s Virginia snapshot shows only 0.06 correlation between hourly carbon and water intensities, and in the example the carbon-best start (07:00) uses about 37% more water than the water-best start (00:00) while emitting about 43% less carbon. Also check latency and data-residency constraints and that the shifted load does not add idle hardware (embodied cost).

Check of exercise 6 ratios: 35.5/26.0 = 1.365 → "about 37% more water"; 2.76/4.87 = 0.567 → "about 43% less carbon".

## Chinese terminology

| English | Chinese |
|---|---|
| data centre | 数据中心 |
| electricity demand / consumption | 用电需求 / 用电量 |
| terawatt-hour (TWh) | 太瓦时 |
| Base Case / sensitivity case | 基准情景 / 敏感性情景 |
| accelerated server | 加速服务器 |
| power usage effectiveness (PUE) | 电能使用效率（PUE） (as in energy-efficiency zh) |
| water usage effectiveness (WUE) | 用水效率（WUE） |
| electricity water intensity factor (EWIF) | 发电用水强度系数（EWIF） |
| water withdrawal / water consumption | 取水量 / 耗水量 |
| cooling tower | 冷却塔 |
| scope 1 / 2 / 3 | 范围一 / 范围二 / 范围三 |
| location-based / market-based | 基于位置 / 基于市场 |
| embodied emissions (embodied carbon) | 隐含排放（隐含碳） (as in energy-efficiency zh) |
| embodied water | 隐含水 |
| life-cycle assessment | 生命周期评估 |
| opex / capex | 运营相关 / 资本相关 |
| grid carbon intensity | 电网碳强度 |
| inference / training | 推理 / 训练 |
| cost parity (inference vs training) | 能耗持平点 |
| task-specific / multi-purpose model | 专用模型 / 多用途模型 |
| amortise | 分摊 |
| sensitivity analysis | 敏感性分析 |

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain 2–3 sentence summary: AI runs in data centres that draw electricity, evaporate water and are built from hardware whose manufacturing emits carbon; serving a popular model can outweigh training it; all these numbers are estimates with wide ranges. Point to energy-efficiency for the basic power × time × PUE calculation.
2. `theory` — (a) Electricity at system scale: IEA estimate and scenarios, AI's share via accelerated servers, local concentration (claims 1–8). (b) Water: withdrawal vs consumption, three scopes, formula (equation 1), GPT-3 case study as an estimate, carbon–water conflict (9–20). (c) Embodied emissions and lifecycle: opex vs capex, GHG scopes, Gupta's findings, amortisation (equation 2) (21–27). (d) Inference vs training: task differences and parity (equation 3) (28–32).
3. `implementation` — the example Parts 1–4 with the printed numbers; state invented sites and inputs; seed 7 not tuned.
4. `limitations` — uncertainty catalogue (33–36), plus: projections vs measurements; second-hand company figures; market- vs location-based accounting; scope 3 largely unreported; water stress depends on local basins, not litres alone; the toy ignores networking, storage, idle power, cooling-energy trade-offs and hardware utilisation.
5. `exercises` — the six above.
6. `research` — history: early focus on training energy (link energy-efficiency); 2020 Gupta et al. shift to embodied/lifecycle; 2023 Li et al. water; 2023–2024 Luccioni et al. inference; 2025 IEA system-level outlook. Open questions: standard reporting of water and embodied carbon (sibling `model-cards`), measuring deployed inference, grid integration. Next steps: energy-efficiency, ai-cost-models, inference-latency, quantization, knowledge-distillation.

## Reference-link definitions (for the writer)

- [iea]: https://www.iea.org/reports/energy-and-ai (executive summary: https://www.iea.org/reports/energy-and-ai/executive-summary; chapter: https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai — the writer may link the specific pages)
- [li]: https://arxiv.org/abs/2304.03271v5
- [gupta]: https://arxiv.org/abs/2011.02839v1
- [php]: https://arxiv.org/abs/2311.16863v3

## Pitfalls for the writer

- 415 TWh and 945 TWh are for **all data centres**, not AI only. 945 and 1,200 TWh are Base Case projections, not forecasts of certainty; give the 700–1,700 TWh range with them.
- IEA's "around 12% per year" is "since 2017" in the executive summary and "over the last five years" in the chapter; pick one and attribute.
- Li et al. v5 numbers differ from earlier versions widely quoted in the press (e.g. "a bottle per 20–50 questions"). Use only v5: about 5.4 million L total, 700,000 L on site for GPT-3 training in Microsoft's US data centres (US-average inputs), roughly 10–50 medium-length responses per 500 mL. These are estimates built on an assumed training energy, assumed per-request energy and published average efficiencies, not measurements of OpenAI's systems.
- Li et al.'s 2027 water numbers are projections built on another study's electricity projection.
- Gupta et al.'s scope 3 vs scope 2 ratios compare company-wide totals, including non-data-centre activities such as travel; the passage does not say whether scope 2 is location- or market-based. Do not call them "AI's footprint".
- Luccioni et al.'s parity numbers depend on BLOOM's training energy estimate and BLOOMz fine-tuning logs; their measurements are on one hardware/region setup with batch settings fixed.
- Do not restate the energy-efficiency article's training numbers (Strubell, Patterson, BLOOM 50.5 t etc.); link.
- Example: sites, profiles, embodied carbon per server and all Part 2–4 inputs are invented; say so next to the numbers. **Disclose in the article text:** after a first run the invented inputs were rescaled once so that server counts and energy use are mutually plausible (the first version had far too few servers for its energy, which made embodied emissions look negligible), and the PUE sensitivity was replaced by a grid-carbon multiplier because halving PUE below 1 is impossible. The seed 7 was not tuned. The 7.6× and 4.6× spreads come from the chosen ±2× ranges, not from data.
- No claims about specific companies beyond what the read papers report (and then attributed and dated).
- Write "USD" for money if any amount appears (IEA mentions investment amounts; avoid them, they are not needed).

## Checker corrections (independent check, 2026-12-06)

- Claim 15: in Li et al. v5 §3.3.1 the PUE (1.17) and on-site WUE (0.55 L/kWh) are Microsoft's reported US averages, but the off-site EWIF (3.142 L/kWh) comes from a separate EWIF dataset (their ref. [8]), not from Microsoft.
- Claim 16: the 0.010 kWh per request figure Li et al. cite is for Llama-3-70B, which they call a much smaller model; only Falcon-180B (about 0.016 kWh) is described as comparable in size to GPT-3. Both are on DGX H100 systems under response-time objectives. Li et al. also say actual inference water could be several times higher than their estimate.
- Claim 31: the "a few weeks or months" statement in Luccioni et al. §4.3 is about a service with ChatGPT-level usage (upward of 10 million users per day, one query each), not any popular model; §5 says only that parity "can be reached quickly for many popular models".
- Claim 36: Luccioni et al. ran inferences sequentially, without batching (§3.2), and kept code, hardware, datasets, batch size and library fixed (§5).
- Li et al. footnote 3: their scope-2 water figures are location-based throughout.
