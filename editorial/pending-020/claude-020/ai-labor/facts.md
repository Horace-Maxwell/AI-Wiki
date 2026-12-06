# ai-labor — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** AI and labor: task exposure, automation and the early evidence
- **Title (zh):** AI 与劳动：任务暴露度、自动化与早期证据
- **Description (en):** How researchers measure which jobs AI touches, what an "exposure" score does and does not mean, how the task framework separates displacement from new work, and what the first studies of employment and earnings after ChatGPT found, with their limits.
- **Description (zh):** 研究者如何衡量 AI 会触及哪些工作，“暴露度”分数说明什么、不说明什么，任务框架如何区分取代效应与新任务，以及 ChatGPT 之后第一批关于就业和收入的研究发现了什么、局限在哪里。
- **Kind:** `concept`. **Level:** `intermediate` (same vocabulary as `src/data/topic-guides.json`).
- **Contested topic.** Present positions as attributed positions; keep measured findings (Humlum & Vestergaard, Brynjolfsson/Chandar/Chen, Acemoglu & Restrepo's decomposition of past data) separate from exposure scores (which are assessments of technical potential, not outcomes) and from forecasts (the forecasts that appear here are only those quoted second-hand inside Humlum & Vestergaard's footnote 1; name them as such or leave them out). Nothing after 2026-09-04. No advice to individuals about careers.

## Scope

**This article answers:** what "exposure" of an occupation to AI means in the task-based literature (Eloundou et al.'s E0/E1/E2 rubric and α/β/ζ measures; Felten, Raj & Seamans's ability-based AIOE adapted to language modelling), what the headline exposure numbers are and exactly what they do not claim, how the task framework (Acemoglu & Restrepo) splits the effect of automation into productivity and displacement effects and adds reinstatement through new tasks, why "exposed" does not mean "displaced", and what the earliest administrative-data studies after ChatGPT found about employment and earnings (Denmark: precise nulls on earnings and hours; US payroll data: no economy-wide displacement but a relative decline for workers aged 22–25 in exposed occupations, described by its authors as descriptive, not causal).

**Neighbouring topics (do not duplicate; link):**
- Published, link: [Measuring AI value and ROI](/en/wiki/roi-measurement/) — holds the firm- and worker-level productivity experiments (Brynjolfsson, Li & Raymond customer support; Noy & Zhang writing experiment; Dell'Acqua et al. "jagged frontier") and the productivity-paradox/J-curve argument. This article only points there in one or two sentences and does not restate their numbers. [AI in customer support](/en/wiki/customer-support-ai/), [Code generation](/en/wiki/code-generation/), [Human–AI decision-making](/en/wiki/human-ai-teaming/), [Difference-in-differences](/en/wiki/difference-in-differences/) (the method behind the Danish study), [Limits of language models](/en/wiki/llm-limitations/).
- Batch-020 siblings, inline code only: `ai-societal-scenarios` (long-run scenarios and forecasts belong there), `ai-environment`, `ai-accountability`.

## Sources actually read (fetched 2026-12-05 with plain curl; text extracted with pdftotext)

| ID | Full reference and URL | What was read |
|---|---|---|
| `eloundou-gpts-are-gpts-2023-scoped-020` (new) | T. Eloundou, S. Manning, P. Mishkin, D. Rock, "GPTs are GPTs: An Early Look at the Labor Market Impact Potential of Large Language Models", arXiv:2303.10130v5 (21 Aug 2023; title page "Working paper", dated 22 August 2023). https://arxiv.org/abs/2303.10130v5 | Abstract; §1 introduction; §2.1–2.2 literature; §3.1–3.4 data, exposure rubric summary, α/β/ζ definitions, Table 2 (agreement), §3.4 limitations; §4 opening, §4.1 summary statistics with Table 3, §4.2 wages and employment (incl. Figs 3–4 captions), §4.3 skills, §4.4 job zones; §6.1–6.3 discussion; §7 conclusion. Not read: §4.4.1 onward in detail, §5 comparison tables (Tables 8–9 only located), appendices incl. full rubric A.1. The later journal version (Science, 2024) was not read; claim no venue. |
| `felten-raj-seamans-language-modelers-2023-scoped-020` (new) | E. Felten, M. Raj, R. Seamans, "How will Language Modelers like ChatGPT Affect Occupations and Industries?", arXiv:2303.01157v2 (draft dated 18 March 2023). https://arxiv.org/abs/2303.01157v2 | Abstract; §1; §2 (AIOE method, Eqs 1–2); §3 (language-modelling weights, Eq. 3, correlation 0.979 with original AIOE); §4.1–4.2 discussion of top-20 lists; §5 wages (708 matched occupations, 20 bins). Not read: the top-20 tables themselves in detail, §6, appendix list. The 2021 Strategic Management Journal AIOE paper was not read (only its description inside this paper). |
| `acemoglu-restrepo-automation-new-tasks-2019-scoped-020` (new) | D. Acemoglu, P. Restrepo, "Automation and New Tasks: How Technology Displaces and Reinstates Labor", NBER Working Paper 25684, March 2019 ("Prepared for Journal of Economic Perspectives"). https://www.nber.org/system/files/working_papers/w25684/w25684.pdf | Abstract; introduction (pp. 1–5); "Conceptual Framework", "Tasks and Production" (Eq. 1 and 2, pp. 5–8), "Technology and Labor Demand" incl. so-so technologies (pp. 8–10); empirical decomposition results for 1947–1987 and 1987–2017 (pp. 14–16); the paragraph on why productivity growth may be weak (p. 20). Not read: online appendix, data construction details, remaining sections. The published JEP article (pubs.aeaweb.org) returned HTTP 403 to a plain request and was not retried or worked around. |
| `humlum-vestergaard-still-waters-2025-scoped-020` (new) | A. Humlum, E. Vestergaard, "Still Waters, Rapid Currents: Early Labor Market Transformation under Generative AI", NBER Working Paper 33777, May 2025, revised March 2026 (previously circulated as "Large Language Models, Small Labor Market Effects"). https://www.nber.org/papers/w33777 (PDF read: https://www.nber.org/system/files/working_papers/w33777/w33777.pdf, sha256 eb5765a7…) | Title page, abstract, introduction pp. 1–5 incl. footnotes 1–2 (list of 11 occupations) and "Contributions to the Literature" opening. Not read: data, methods, results sections and tables in detail; all numbers below come from the abstract and introduction. |
| `brynjolfsson-chandar-chen-canaries-2026-scoped-020` (new) | E. Brynjolfsson, B. Chandar, R. Chen, "Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence", Stanford Digital Economy Lab working paper, version dated August 2026 (data through June 2026; updates the August 2025 version). https://digitaleconomy.stanford.edu/wp-content/uploads/2025/08/Canaries_BrynjolfssonChandarChen.pdf (sha256 c8d2e5c4…) | Abstract; introduction pp. 1–6 incl. footnotes 1–6, 10–12; §1.1 payroll data; §1.2 exposure measures; §2.1 Fact 1; opening of §2.2 Fact 2. Not read: figures, §§2.3–5, online appendix. **Version warning:** the URL path says 2025/08 but the file served on 2026-12-05 is the August 2026 update. It is inside the fact cutoff, but a later re-fetch may return another version; quote only the numbers listed here and say "August 2026 version". |

Not read and not cited: Frey & Osborne (2017), Webb (2020), Felten et al. (2021, SMJ), Autor et al., Acemoglu (2024/2025) "Simple macroeconomics of AI", Anthropic Economic Index reports, LBNL/BLS projections, Brynjolfsson–Mitchell–Rock (2018). Where a read paper mentions them, attribute as "X cites Y".

## Key claims (each with locator)

### What exposure means
1. Eloundou et al. define exposure as whether access to an LLM or LLM-powered system would cut the time a human needs for a task or work activity by at least 50% at equivalent quality. [eloundou §3.3]
2. Their rubric has three labels: E0 no exposure (little or no time saved, or quality drops); E1 direct exposure (an LLM via ChatGPT or the OpenAI Playground alone halves the time); E2 exposure only with additional software built on the LLM (image capabilities were labelled E3 and merged into E2 for analysis). "Equivalent quality" means a third party, usually the recipient, would not notice or care about LLM help. [eloundou §3.3 rubric box]
3. They state that exposure is a proxy for potential economic impact that does not distinguish labor-augmenting from labor-displacing effects. [eloundou §1]
4. They stress that the measure is an estimate of technical capacity; social, economic, regulatory and other factors mean technical feasibility does not guarantee productivity or automation outcomes. They make no prediction about development or adoption timelines. [eloundou abstract, §1, §7]
5. The 50% threshold is described by the authors as "somewhat arbitrary", chosen for ease of annotation; they expected real-world time savings to be lower than their estimates. [eloundou §3.3]
6. Three occupation measures: α = share of E1 tasks (lower bound); β = E1 + 0.5·E2 (the default in the paper); ζ = E1 + E2 (upper bound). Core O*NET tasks get twice the weight of supplemental tasks, weights summing to one within an occupation. [eloundou §3.3, Table 2–3 captions, Fig. 2 caption]
7. Data: O*NET 27.2 with 1,016 occupations, 19,265 tasks and 2,087 detailed work activities; employment and wages from BLS 2020–2021; covers mainly formal-economy US workers. [eloundou §3.1–3.2]
8. Labels came from the authors, experienced human annotators who had reviewed GPT model outputs, and an early version of GPT-4 given a lightly modified rubric as a prompt; the authors say no source should be treated as ground truth, and present human annotations as primary. [eloundou §3.3, §3.4.2]
9. Headline numbers (β, from the abstract and §4.1): about 80% of US workers are in occupations with at least 10% of tasks exposed; about 19% are in occupations where at least half (§4.1 says "over half") of tasks are exposed. About 15% of all worker tasks could be done significantly faster at the same quality with an LLM alone; with LLM-powered software, 47–56%. [eloundou abstract, §4.1]
10. Mean occupation-level exposure (Table 3): α 0.14 (human) / 0.14 (GPT-4); β 0.30 / 0.34; ζ 0.46 / 0.55. Using human annotations on existing language and code abilities alone, only about 3% of workers have over half their tasks exposed; with complementary tools, up to 49%. [eloundou Table 3, §1]
11. Higher-wage occupations tend to be more exposed (with many exceptions both ways), exposure shows little correlation with employment level, and exposure rises from Job Zone 1 to Job Zone 4 (share of workers in occupations with β > 50%: 0.00%, 6.11%, 10.57%, 34.5%, 26.45% for Job Zones 1–5). Science and critical-thinking skills are negatively associated with exposure; programming and writing positively. [eloundou §1, §4.2–4.4]
12. Limitations the authors list: annotators were not occupationally diverse; GPT-4 labels are sensitive to rubric wording; it is unclear whether jobs can be fully broken into tasks; annotators often did not know which occupation a work activity belonged to; the measure is forward-looking; US only. Disagreement clustered on tasks needing many people to change habits (meetings, negotiations), tasks with norms requiring human judgment (decisions, counselling), and tasks already automatable by existing technology (reservations). Not weighting tasks by importance yields odd results (e.g. barbers ranking fairly high). [eloundou §3.4.1–3.4.3, §4.1, §6.3]
13. Felten, Raj & Seamans's AIOE links 10 AI applications to 52 O*NET human abilities through a crowd-sourced relatedness matrix; an occupation's score weights ability-level exposure by the ability's prevalence and importance in that occupation. They use "exposure" to stay agnostic between substitution and augmentation. [felten §2, Eqs 1–2]
14. To target language modelling they set the weight of every application except language modelling to zero; the new scores correlate 0.979 with the original AIOE. Top exposed occupations include telemarketers and several post-secondary teachers; top industries include legal services and securities/commodities/investments; across 708 occupations matched to 2021 BLS wages, exposure correlates positively with wages. [felten §3, §4.1–4.2, §5, abstract]
15. Felten et al. use telemarketers to illustrate that the same exposure could mean augmentation (real-time prompts to a human) or substitution (bots); which happens depends on the occupation. [felten §4.1]

### The task framework: displacement, productivity, reinstatement
16. Acemoglu & Restrepo model production as a set of tasks allocated to capital or labor; automation lets capital take over tasks labor did (a displacement effect that shifts the "task content of production" against labor and always reduces the labor share), while new tasks in which labor has a comparative advantage create a reinstatement effect that raises labor share and labor demand. [ar abstract, intro pp. 2–3, framework pp. 5–8]
17. In their framework the effect of automation on labor demand equals a productivity effect plus a (negative) displacement effect, and there is no guarantee the productivity effect is larger; they write wage bill = value added × labor share. [ar pp. 8]
18. They argue that "so-so technologies" — automation with small productivity gains, e.g. automated customer service they judge low quality — are the ones that threaten employment and wages, and that the productivity gain is larger when the replaced labor was expensive relative to its productivity. [ar pp. 8–9, p. 20]
19. Their decomposition of US data: 1947–1987, displacement reduced labor demand by about 0.48% per year and reinstatement raised it by about 0.47% per year; 1987–2017, displacement was about 0.7% per year and reinstatement about 0.35% per year, task content shifted against labor by about 0.35% per year (about 10% cumulatively), and wage bill per capita grew 1.33% per year versus 2.5% earlier. In manufacturing, displacement reduced labor demand by about 1.1% per year (about 30% cumulatively). These are their estimates from industry data before generative AI. [ar pp. 14–16]
20. They give historical examples of new tasks (19th-century engineers, machinists, managers; software-era programming, database and security work) and cite Lin (2011) via their earlier paper: about half of 1980–2015 employment growth was in occupations whose titles or tasks changed. [ar pp. 2–3]

### Early evidence after ChatGPT (measured, with dates)
21. Humlum & Vestergaard link large Danish surveys of AI-chatbot adoption (latest round late 2024: about 25,000 workers in 7,000 workplaces, 11 highly exposed occupations) to administrative records through December 2024. [hv intro pp. 1–3, fn. 2]
22. Using difference-in-differences they estimate precise null effects on earnings and recorded hours at worker and workplace level, ruling out average effects larger than 2% two years after ChatGPT's launch; no significant effects in any of the 11 occupations. [hv abstract, p. 3]
23. Beneath the surface they report change: even without employer initiatives about 40% of workers had used chatbots at work; in workplaces combining encouraged use, enterprise tools and training, 93% had used them, 28% daily, and 19% reported saving over an hour a day (self-reports); 8% of users reported new tasks without employer initiatives, about 17% with them; 85% reported reallocating saved time to other tasks. [hv pp. 2–3]
24. Adopters were more likely to switch occupations (about 4% of a full-time equivalent more in their latest occupation by December 2024); switchers' earnings grew 12 percentage points faster, but they are too few to move average earnings. [hv pp. 3–4]
25. They replicate the decline in early-career employment in exposed occupations in Denmark but find it is not driven by firms adopting chatbots; workplaces encouraging use show no differential change in employment, wage bills, hiring or separations, including for early-career workers. [hv p. 4–5]
26. Brynjolfsson, Chandar & Chen (August 2026 version) use ADP payroll records for millions of US workers through June 2026 (balanced panel of 3.5–5 million employees per month) with Eloundou et al.'s GPT-4-based β exposure and the Anthropic Economic Index's automation/augmentation classification. [bcc abstract, §1.1–1.2]
27. Their facts: no evidence of widespread economy-wide displacement (average employment in the sample rose about 6% from November 2022 to June 2026, the most exposed quintile about 4%); employment of workers aged 22–25 in AI-exposed occupations stands 19% below where it would be had it kept pace with less-exposed peers, with no comparable gap for experienced workers; the gap works mainly through reduced hiring; declines concentrate where AI usage mainly substitutes for tasks, while complementary usage goes with flat or rising employment; adjustment is through employment, not base pay. [bcc abstract, pp. 2–3, §2.1–2.2]
28. The same paper reports that the gap was 15% at the July 2025 data vintage by the same descriptive measure (earlier versions headlined 13% and 16% from regressions with firm-level controls). [bcc p. 3]
29. The authors call these descriptive indicators, not causal estimates, and flag three concerns themselves: some divergent trends predate ChatGPT (around COVID-19), estimates attenuate when controlling for education, and the divergence is larger in the ADP sample than in national surveys; the ADP sample over-represents larger firms and higher-exposure occupations. [bcc abstract, pp. 3–6, §1.1]
30. The two studies are in tension on interpretation, not necessarily on facts: Humlum & Vestergaard reproduce the early-career decline in Denmark but find it unrelated to firm adoption; Brynjolfsson et al. note that adoption-based comparisons face their own problems (endogenous adoption, measurement, anticipation, general-equilibrium effects). Present this as an open question. [hv p. 4–5; bcc fn. 6]

Optional, one sentence at most, attributed: Humlum & Vestergaard's footnote 1 contrasts a prediction that AI could eliminate half of entry-level white-collar jobs within one to five years (attributed there to Amodei, 2025) with a prediction of under 0.07 percentage points extra annual TFP growth over ten years (attributed there to Acemoglu, 2025). These are forecasts quoted second-hand; the writer may omit them. [hv p. 1 fn. 1]

## Equations

$$E_o=\sum_{k} w_{ok}\,s_k,\qquad \sum_{k} w_{ok}=1$$
Occupation exposure: $w_{ok}$ is the weight of task $k$ in occupation $o$ (equal, core tasks doubled, or time shares), $s_k$ the task score. For β: E0 → 0, E1 → 1, E2 → 0.5; for α the E2 score is 0, for ζ it is 1. Plain reading: the exposure of a job is a weighted average of how exposed its tasks are, so the answer depends on the weights. (After Eloundou et al. §3.3.)

$$\text{wage bill}=\text{value added}\times\text{labour share}$$
Acemoglu & Restrepo's identity (p. 8): labor demand can fall even when output (value added) rises, if the labor share falls faster.

$$\frac{L_1}{L_0}=h\,c^{-\varepsilon}$$
Toy model used in example.py (ours, not from any source): $h$ = labor hours per unit of output after the change, relative to before; $c$ = unit cost after the change relative to before (price follows cost); $\varepsilon$ = price elasticity of demand for the occupation's output. Augmentation with exposed share $x$: $h=c=1-x/2$. Automation with machine cost $m$ per unit of replaced labor cost: $h=1-x$, $c=1-x+mx$. Plain reading: hours per unit fall, but cheaper output can sell more; which wins depends on $\varepsilon$ and on how much cheaper the machine is.

## Worked example (example.py; synthetic, deterministic, < 1 s)

All occupations, tasks, labels, costs and elasticities are invented. Part 3 uses seed 2023, which was not tuned. **Disclose in the article text:** after the first run, the claims clerk's task list was changed once so that the three weighting rules give different headline shares (the first version gave 50% under all three); Part 1 is a deliberately constructed illustration, not a typical case.

**Part 1 — weighting changes the score.** Three toy occupations (claims clerk, electrician, translator) with tasks labelled E0/E1/E2, core flags and time shares. Printed α / β / ζ:
- claims clerk: equal 0.400/0.500/0.600; core×2 0.375/0.438/0.500; time 0.500/0.550/0.600.
- electrician: equal 0.200/0.300/0.400; core×2 0.125/0.250/0.375; time 0.100/0.175/0.250.
- translator: equal 0.500/0.625/0.750; core×2 0.500/0.667/0.833; time 0.700/0.775/0.850.
- Workers (1,000 in all) in occupations with β ≥ 0.5: 500 (50%) with equal weights, 200 (20%) with core×2, 500 (50%) with time weights. Point: one label set, one threshold, and the headline share moves from 50% to 20% with the weighting rule.

**Part 2 — same exposure, opposite outcomes.** 40% of working time exposed. Change in labor demand by demand elasticity ε = 0.5 / 1.0 / 1.5 / 3.0:
- augmentation: −10.6% / +0.0% / +11.8% / +56.2%
- automation, machine cost 0.3: −29.3% / −16.7% / −1.8% / +60.8%
- automation, machine cost 0.9 ("so-so" in spirit): −38.8% / −37.5% / −36.2% / −32.2%
Point: exposure fixes neither the sign nor the size; a cheap substitute plus elastic demand can raise employment, an expensive substitute lowers it almost regardless of demand (echoing Acemoglu & Restrepo's so-so argument qualitatively; the numbers are ours).

**Part 3 — 400 synthetic occupations (seed 2023, not tuned).** Mean β 0.301; 70 occupations with β ≥ 0.5. Correlation between β and labor change −0.061. Top exposure quintile: 94 occupations (ties), 38 gain labor, 56 lose. Among them, automation cases that lose: 39 of 47; augmentation cases that lose: 17 of 47. Within automation, correlation(β, change) −0.412; within augmentation +0.367. Point: in this toy world, exposure predicts little on its own; what matters is whether exposed tasks are automated or augmented and how demand responds — the distinction the Brynjolfsson et al. paper tries to capture with usage data.

## Exercises (with answers)

1. **Understanding.** An occupation has a β exposure of 0.6. Does that mean 60% of its workers will lose their jobs? Answer: No. β is the weighted share of the occupation's tasks for which an LLM (fully for E1, half-counted for E2) could cut time by at least half at equal quality. It is a technical assessment, agnostic between augmentation and displacement, with no adoption timeline (Eloundou §1, §3.3, §7). Whether employment falls depends on adoption, costs, demand and new tasks (Acemoglu & Restrepo; Part 2 of the example).
2. **Hand calculation.** An occupation has four tasks: two core tasks labelled E1 and E0, two supplemental tasks labelled E2 and E2. Compute α, β, ζ with core tasks weighted twice. Answer: weights 2/6, 2/6, 1/6, 1/6. α = 2/6 = 0.333; β = 2/6 + 0.5·(2/6) = 0.5; ζ = 2/6 + 2/6 = 0.667. With equal weights: α = 0.25, β = 0.5, ζ = 0.75 — β happens to be the same here, α and ζ are not.
3. **Hand calculation (toy model).** 30% of working time is exposed and augmented (time halved). Demand elasticity ε = 2. By how much does labor demand change in the toy model? Answer: h = c = 1 − 0.15 = 0.85; L1/L0 = 0.85 × 0.85^(−2) = 0.85^(−1) ≈ 1.176, i.e. about +17.6%. With ε = 0.5: 0.85^(0.5) ≈ 0.922, about −7.8%.
4. **Evidence judgment / boundary.** A news story says "AI has not affected jobs: Danish earnings did not change." What does the Humlum & Vestergaard study actually support? Answer: precise null average effects on earnings and recorded hours for chatbot adopters in 11 exposed occupations through December 2024, ruling out effects above 2%; but they also document task reorganisation, new AI-related tasks and occupational switching, and the period is only two years after ChatGPT. It does not show that no effects will appear later, outside Denmark, or for other AI systems.
5. **Boundary / counterexample.** The US payroll paper finds employment of 22–25-year-olds in exposed occupations 19% below the kept-pace counterfactual. Can one conclude AI caused it? Answer: Not from that paper alone. Its authors call the facts descriptive; they note pre-ChatGPT divergence, attenuation when controlling for education, and a larger gap in the ADP sample than in national surveys. The Danish study finds a similar early-career decline that is not linked to firm adoption. Causal attribution is open.
6. **Transfer / method choice.** A ministry wants to know which occupations to watch. Which measure fits which question? Answer: task-based exposure scores (Eloundou's β, Felten's AIOE) are for ranking technical potential across occupations, cheaply and before adoption; usage data (e.g. the automation/augmentation classification the payroll paper uses) says how AI is actually used; linked administrative outcomes with a comparison group (difference-in-differences on adopters vs non-adopters, or exposure-based comparisons) are needed to measure effects. Each answers a different question; combine them and report the limits of each.

## Chinese terminology

| English | Chinese |
|---|---|
| exposure (to AI) | （AI）暴露度 |
| task-based framework | 任务框架 / 基于任务的框架 |
| task / detailed work activity (DWA) | 任务 / 详细工作活动 |
| occupation | 职业 |
| core / supplemental task | 核心任务 / 补充任务 |
| rubric | 评分标准 |
| annotator | 标注者 |
| automation | 自动化 |
| augmentation (complementary use) | 增强（互补性使用） |
| displacement effect | 取代效应 (not 替代效应, which is kept for the substitution effect below) |
| substitution effect (between tasks) | 替代效应 |
| productivity effect | 生产率效应 |
| reinstatement effect | 恢复效应（劳动回归效应） |
| new tasks | 新任务 |
| task content of production | 生产的任务构成 |
| labour share | 劳动份额 |
| wage bill | 工资总额 |
| so-so technologies | “平庸技术” |
| general-purpose technology | 通用目的技术 (as in roi-measurement zh) |
| labour demand | 劳动需求 |
| demand elasticity | 需求弹性 |
| early-career workers | 职业早期劳动者 |
| administrative records / payroll data | 行政记录 / 薪资数据 |
| difference-in-differences | 双重差分 (existing article) |
| occupational mobility | 职业流动 |
| Job Zone (O*NET) | 工作区间（Job Zone） |

Note for zh: use 取代效应 for displacement and keep 替代效应 only for the cross-task price substitution effect, to avoid confusion.

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain 2–3 sentence summary: AI changes tasks, not whole jobs; researchers score how many of a job's tasks AI could speed up ("exposure"); a high score is not a forecast of job loss. Toy illustration with the claims clerk. Point to roi-measurement for productivity experiments.
2. `theory` — (a) Eloundou rubric E0/E1/E2, the 50% time / equal-quality definition, α/β/ζ and core×2 weights, display equation 1, headline numbers with all hedges (claims 1–12). (b) Felten AIOE as a second method; ability-based, agnostic; 0.979 correlation; wages positive (13–15). (c) Task framework: displacement, productivity, reinstatement; wage-bill identity (equation 2); so-so technologies; decomposition numbers as estimates of past US data (16–20). (d) Why exposure ≠ displacement: synthesis.
3. `implementation` — the example: Parts 1–3 with the numbers above; toy equation 3 introduced here; say seed 2023 was not tuned; all synthetic.
4. `limitations` — exposure-score limits (subjective labels, GPT-4 sensitivity, task decomposition validity, threshold arbitrary, US only, technical feasibility ≠ adoption); early-evidence limits (short window, Denmark vs US, descriptive vs causal, sample composition, version changes of a working paper); the toy model ignores wages, general equilibrium, new tasks.
5. `exercises` — the six above (at least four required).
6. `research` — history and current evidence: task-model lineage cited in Eloundou §2.2 (Autor, Levy & Murnane 2003; Acemoglu & Autor 2011, as cited); Acemoglu & Restrepo 2019; exposure measures 2023 (Felten et al. March 2023; Eloundou et al. March–August 2023); early outcome studies 2025–2026 (Humlum & Vestergaard; Brynjolfsson, Chandar & Chen). Open questions: causal attribution, entry-level hiring, new-task creation, measuring use vs exposure. Next steps: roi-measurement, human-ai-teaming, customer-support-ai, code-generation, difference-in-differences; siblings `ai-societal-scenarios`, `ai-environment`.

## Reference-link definitions (for the writer)

- [eloundou]: https://arxiv.org/abs/2303.10130v5
- [felten]: https://arxiv.org/abs/2303.01157v2
- [ar]: https://www.nber.org/system/files/working_papers/w25684/w25684.pdf
- [hv]: https://www.nber.org/papers/w33777
- [bcc]: https://digitaleconomy.stanford.edu/wp-content/uploads/2025/08/Canaries_BrynjolfssonChandarChen.pdf

## Pitfalls for the writer

- Never write that X% of jobs "will be automated" or "are at risk": Eloundou's numbers are shares of workers in occupations with a given share of tasks *exposed* under a 50%-time-saving definition, and the authors disclaim timelines and outcomes.
- "About 19% of workers" refers to β ≥ 50% of tasks; "80%" to ≥ 10% of tasks. "15%" and "47–56%" are shares of *tasks*, not workers. Keep human vs GPT-4 annotation distinctions where quoted.
- Eloundou's annotators and authors include OpenAI staff; the paper is a working paper (v5). Don't call it peer-reviewed or name the journal.
- Acemoglu & Restrepo's numbers describe US industry data 1947–2017, before generative AI; they are not about LLMs.
- Humlum & Vestergaard numbers on usage, time savings and new tasks are survey self-reports; the null effects are on administrative earnings and hours. The NBER paper was revised in March 2026 and renamed; cite the revised version.
- The 19% figure in Brynjolfsson et al. is a descriptive "kept-pace" gap for ages 22–25 in the two most exposed quintiles relative to less exposed; not a causal effect, not a share of jobs lost. The paper's own level numbers: about −11% for 22–25s in the two most exposed quintiles vs about +10% in the three least exposed (Nov 2022–June 2026) [bcc p. 3] — use only if needed.
- The Anthropic Economic Index terms "automative/augmentative" are used inside the payroll paper; the paper itself now says "automation" and "complementary usage". Do not describe the index beyond that.
- Do not restate the roi-measurement experiments' numbers; link instead.
- The toy model (equation 3, Parts 2–3) is ours and very simplified: no wage changes, no new tasks, no general equilibrium. Say so.
- Do not give career advice.

## Checker corrections (independent check, 2026-12-06)

- Claim 30 / bcc fn. 6: the list of problems with adoption-based comparisons (endogenous adoption, poor measurement, anticipation, general-equilibrium effects) is given in the payroll paper as discussed in Chandar and Klein Teeselink (2026); the article now says Brynjolfsson et al. note this "citing other work".
- Scope wording: the payroll paper itself lists many contemporaneous studies, so the Danish and US papers are described as "early" administrative-data studies, not "the first".
- Claim 11: the Job Zone percentages (0.00%, 6.11%, 10.57%, 34.5%, 26.45%) use equal task weights (Eloundou §4.4 fn. 8), not the core-doubled weights; the article does not state a weighting for them.
- Claim 27: "operates through reduced hiring" is contrasted in the paper with increased separations, and "adjustment through employment" with base compensation; these are two separate facts and must not be merged.
