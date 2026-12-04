# application-selection — fact sheet (batch 019)

## Scope

**This article answers:** how to decide whether machine learning fits a problem, and where. The questions: is there a decision that a better prediction would change; what each kind of error costs; whether data and trustworthy labels exist; whether a simple rule or heuristic already does most of the job; what feedback loops the system will create; how success will be measured before launch; and the reasons ML projects commonly stall or fail. A synthetic invoice-review example turns these questions into an expected-value comparison of no review, a rule, two models and an oracle under a review budget, and shows how the answer flips with error costs and budget.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-lifecycle` (stages after the decision to build), `cost-sensitive-learning` and `bayesian-decision-theory` (action thresholds from a loss table; do not re-derive at length), `model-evaluation` (baselines, uncertainty), `ml-monitoring`, `concept-drift`, `data-labeling`, `data-leakage`, `randomized-experiments` (A/B tests), `ai-cost-models` (compute bills), `calibration-metrics`, `imbalanced-learning`.
- Batch-019 siblings, unpublished, inline code only: `product-experimentation`, `roi-measurement`, `build-buy-decisions`, `application-failure-analysis`, `human-ai-teaming`, `fraud-detection`.

## Kind and level

`engineering`, level `beginner` (high-school arithmetic; expected values only).

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `google-rules-of-ml` (reuse, unchanged row) | Martin Zinkevich, "Rules of Machine Learning: Best Practices for ML Engineering", Google for Developers page, fetched 2026-12-04 (page footer "Last updated 2025-08-25 UTC"). HTML converted to text and read in full: terminology, overview, Before Machine Learning (Rules 1–3), Phase I (Rules 4–15), Phase II (Rules 16–37 incl. training–serving skew), Phase III (Rules 38–43), related work, appendix. Cited by rule number. |
| `paleyes-deploying-ml-2022-scoped-019` (new) | Paleyes, Urma, Lawrence, "Challenges in Deploying Machine Learning: a Survey of Case Studies", ACM Computing Surveys 2022 (doi 10.1145/3533378), arXiv:2011.09926v3 (19 May 2022; arXiv comment: v3 accepted to ACM Computing Surveys, v2 at a NeurIPS 2020 workshop). pdftotext, read pp. 1–22 (§§1–10, Table 1, footnotes). Not read: reference list beyond spot checks. Cited by section. |
| `amershi-se4ml-2019-scoped-019` (new) | Amershi, Begel, Bird, DeLine, Gall, Kamar, Nagappan, Nushi, Zimmermann, "Software Engineering for Machine Learning: A Case Study", ICSE 2019 Software Engineering in Practice track (venue and best-paper award from the Microsoft Research publication page, fetched 2026-12-04). Microsoft-hosted 10-page PDF read in full text, §§I–IX (Fig. 1 and 3 captions; Table II partly garbled in extraction, so only its prose description is used). Not read: references. |
| `sculley-hidden-debt-2015-scoped-017` (reuse, unchanged row) | NeurIPS 2015 PDF re-downloaded 2026-12-04; re-read §1, §2 opening (ML is used exactly when behaviour cannot be written as software logic without external data), §4 feedback loops, §5 glue code (5%/95%), §9 conclusions. |

## Key claims

1. Machine learning is needed exactly where the desired behaviour cannot be expressed as software logic without depending on external data. [sculley §2]
2. Zinkevich's first rule says not to be afraid to launch a product without ML: ML needs data, and a heuristic may get you half of the gain ML would give. [google-rules-of-ml Rule #1]
3. Rule #1's examples of heuristics: rank apps by install rate, filter publishers that sent spam before, use human editing, rank contacts by recency. [google-rules-of-ml Rule #1]
4. Rule #2: design and implement metrics first; track as much as possible in the current system, partly to get historical data now. [google-rules-of-ml Rule #2]
5. Rule #3: a simple heuristic can ship a product, but a complex heuristic becomes unmaintainable; once there is data and a basic idea of the goal, move to ML. [google-rules-of-ml Rule #3]
6. Rule #4: keep the first model simple and get the infrastructure right; the simple model supplies baseline metrics and behaviour for testing more complex ones; some teams aim for a "neutral" first launch. [google-rules-of-ml Rule #4]
7. The overview says most problems are engineering problems and most gains come from good features rather than algorithms; adding complexity slows future releases. [google-rules-of-ml Overview]
8. Rule #7: existing heuristics can be used as a pre-filter, as a feature, by mining their raw inputs, or by modifying the label. [google-rules-of-ml Rule #7]
9. Rule #13: the first objective should be simple, observable and attributable to the system's action (was this link clicked?); indirect effects (next-day visits) make good metrics but poor first objectives; user happiness needs proxies and human judgement. [google-rules-of-ml Rule #13]
10. Rule #25: when choosing models, what you do with the prediction matters more than predictive power; e.g. for a spam cut-off, the precision of what is let through. [google-rules-of-ml Rule #25]
11. Rule #39: if a simple heuristic does better on all launch metrics than a sophisticated model, choose the heuristic; launch decisions weigh several metrics (the example: a lower logistic loss and more installs, but 5% fewer daily active users, so no launch). [google-rules-of-ml Rule #39]
12. Rule #34: a filter only gets feedback on what it lets through, which biases its training data; holding out about 1% of traffic from filtering gives cleaner labels. [google-rules-of-ml Rule #34]
13. Training–serving skew can come from a feedback loop between model and algorithm (training–serving skew section); positional features create feedback loops (Rule #36); identical short-term behaviour need not mean identical long-term behaviour (Rule #28). [google-rules-of-ml]
14. Sculley et al. distinguish direct feedback loops (a model selects its own future training data) and hidden ones (two systems influence each other through the world). [sculley §4]
15. Developing and deploying ML is relatively fast and cheap, but maintaining it is difficult and expensive; a mature system may be at most 5% ML code and at least 95% glue code. [sculley §1, §5]
16. Sculley et al.: research solutions that give a tiny accuracy gain for a large increase in complexity are rarely wise. [sculley §9]
17. Amershi et al. describe a nine-stage workflow whose first stage, model requirements, decides which features are feasible to build with ML, which are useful, and what models fit. [amershi §II.B]
18. The workflow is non-linear with many feedback loops; evaluation and monitoring can loop back to any earlier stage. [amershi §II.B, Fig. 1 caption]
19. Amershi et al. interviewed 14 people and surveyed 4,195 members of internal AI/ML mailing lists; 551 responded (13.6%). [amershi §III]
20. Data availability, collection, cleaning and management was the top-ranked challenge regardless of respondents' AI experience. [amershi §V.G]
21. They name three differences from other software: data is harder to discover, manage and version; customising and reusing models needs ML skills; models are hard to keep modular (entanglement, non-monotonic error). [amershi Abstract, §VII]
22. Amershi et al.'s limits: one company, self-selected informants, self-reported data. [amershi §VIII]
23. Paleyes et al. map reported challenges to four stages (data management, model learning, model verification, model deployment) and find challenges at every stage. [paleyes §2, §10]
24. They explicitly leave requirements formulation out of scope (footnote 2), and they do not rank challenges by severity. [paleyes §2]
25. Labels are often missing; experts are scarce (e.g. medical images); volumes can be huge (a 1 GB/s link can carry up to 1.5 million packets per second). [paleyes §3.3]
26. Simple models are often chosen in practice; Airbnb's search team simplified a complex deep model to one hidden layer of 32 ReLU units after failed deployment attempts. [paleyes §4.1]
27. Booking.com found, after deploying 150 models, that better model performance did not always mean more business value, partly because proxy metrics (clicks) did not convert to the business metric (conversion). [paleyes §5.1]
28. Business reports cited by Paleyes et al.: Algorithmia found most companies took 8 to 90 days to deploy a model and 18% longer; IDC surveyed 2,473 organisations and found a significant portion of AI deployments fail, citing lack of expertise, data bias and high costs. These are second-hand industry surveys. [paleyes §1]
29. Cross-cutting concerns include ethics, law, end-user trust and security; Sepsis Watch built trust through early engagement, and a diagnosis tool in rural Chinese clinics was hard to use because its interface ignored the setting. [paleyes §7, §7.3]
30. Paleyes et al. note a shortage of published deployment experience reports. [paleyes §10]

## Equations

$$V(\pi)=C_{\text{miss}}\,\mathrm{TP}_{\pi}(k)-C_{\text{rev}}\,k-C_{\text{run},\pi}$$

$V(\pi)$: weekly net value of selection policy $\pi$ compared with doing no review; $\mathrm{TP}_\pi(k)$: errors caught per week when $\pi$ picks $k$ cases to review; $C_{\text{miss}}$: cost of an error that is not caught; $C_{\text{rev}}$: cost of one review; $C_{\text{run},\pi}$: weekly cost of building and running the policy (zero for a rule here). Ours.

$$\text{review case } i \iff p_i\,C_{\text{miss}}>C_{\text{rev}}\iff p_i>\frac{C_{\text{rev}}}{C_{\text{miss}}}$$

Without a budget, review a case when its expected saved loss beats the review cost. Standard expected-cost reasoning (see `cost-sensitive-learning`).

$$C_{\text{miss}}^{*}=\frac{C_{\text{run}}}{\mathrm{TP}_{\text{model}}(k)-\mathrm{TP}_{\text{rule}}(k)}$$

Break-even miss cost above which the model's extra catches pay for its running cost. Ours.

## Worked example (example.py, numpy, seed 1903, ~1.3 s)

Synthetic accounts-payable team: 2,000 invoices a week, budget of 100 manual reviews, costs (invented) review 40, missed error 600, model running cost 1,500 per week. True error probability is a logistic function of log amount, new vendor, manual entry, line count, weekend and a vendor×manual interaction. Policies: random review, "amount rule" (review the 100 largest), logistic model trained on 3,000 randomly audited history invoices (all labelled), logistic model trained on all history using only errors the amount rule happened to find (loop labels), oracle. 50 test weeks.

Printed numbers to quote:
- base rate 0.028; history errors 1116, found by amount rule 132 (0.12 of all).
- errors/week 56.2.
- caught/week and net value/week: random 2.70 / −2380; amount rule 6.62 / −28; model (loop labels) 7.68 / −892; model (audit labels) 19.84 / 6404; oracle 56.16 / 29696.
- model − rule: mean 13.22 per week, sd 3.96, se over 50 weeks 0.56; break-even miss cost 113.
- miss-cost table (rule value, model value, best): 100: −3338, −3516, no review; 300: −2014, 452, model; 600: −28, 6404, model; 1500: 5930, 24260, model.
- budget table (rule, model, difference): k=0: 0, 0, 0; 25: 2.40, 8.60, 6.20; 100: 6.62, 19.84, 13.22; 400: 20.68, 36.22, 15.54; 2000: 56.16, 56.16, 0.
- mean predicted risk 0.0282 vs actual 0.0281.
- thresholds: miss cost 300 → p > 0.133, 67 invoices/week; 600 → 0.067, 189; 1500 → 0.027, 546.

Readings: the model only adds value when the budget lets it change which invoices are reviewed; at 100 the rule barely breaks even; labels gathered by the rule teach a model to copy the rule; at miss cost 100 no review beats both.

## Exercises

1. (Understanding) Why is the model's gain over the rule exactly zero at k = 0 and at k = 2000? Answer: at k = 0 nothing is reviewed under either policy; at k = 2000 every invoice is reviewed under both. A prediction has value only when it changes an action; the ranking matters only when the budget forces a choice.
2. (Hand calculation) A model catches 10 more errors per week than the rule, costs 2,000 per week to run, and a missed error costs 150. Is it worth it? Break-even? Answer: ΔV = 150×10 − 2000 = −500 per week, so no. Break-even miss cost = 2000/10 = 200.
3. (Boundary/counterexample) A team trains on every historical invoice, labelling an invoice as an error only if a reviewer found one. Offline the model "confirms" that large invoices are risky. What went wrong? Answer: only large invoices were ever reviewed (the amount rule), so errors elsewhere were recorded as clean; 132 of 1116 errors were found. The model learns the old rule's blind spot: 7.68 catches per week vs 6.62 for the rule and 19.84 for the audit-trained model. Fix: a small random audit or holdout (Zinkevich Rule #34 does this for filters).
4. (Transfer/method choice) A warehouse wants ML to choose which returned parcels to inspect. List what to establish before training anything. Answer: the decision and its capacity (how many inspections), the cost of an unneeded inspection and of a missed bad return, the base rate, whether labels exist without the current rule biasing them, a simple rule baseline and its measured value, the success metric and threshold fixed in advance (e.g. extra catches per week with a standard error small enough to tell within weeks), the running cost, and a plan for feedback loops and drift.

## Chinese terminology

| English | Chinese |
|---|---|
| application selection | 应用选择 |
| decision | 决策 |
| base rate | 基础比率 |
| review budget | 审核预算 |
| expected value | 期望价值 |
| heuristic / rule | 启发式规则 / 规则 |
| baseline | 基线 |
| label | 标签 |
| selective labels / feedback loop | 选择性标签 / 反馈回路 |
| proxy metric | 代理指标 |
| business metric | 业务指标 |
| oracle | 理想预言器（oracle） |
| break-even | 盈亏平衡 |
| training–serving skew | 训练–服务偏差 |
| technical debt | 技术债 |
| glue code | 胶水代码 |
| holdout | 留出样本 |
| calibrated | 校准 |

## Pitfalls for the writer

- Paleyes et al. exclude requirements formulation; do not cite them as a study of "whether to use ML". Use them for downstream failure modes only.
- The IDC and Algorithmia figures are business reports quoted by Paleyes et al., not their own findings; do not state a "failure rate of ML projects".
- Zinkevich's page is one engineer's distilled Google practice, not a controlled study; "50% of the way" is a rule of thumb.
- Amershi et al. is one company and self-reported.
- All example costs are invented; the oracle is an upper bound, not achievable.
- The break-even formula and V(π) are ours.

## Checker corrections (independent check, 2026-12-04)

- Claim 25: Paleyes et al. §3.3 give three factors for lack of labelled data: limited access to experts, absence of high-variance data, and sheer volume. "Labels are often missing" is the problem these factors explain, not one of the three.
- Claim 20 / Amershi Table II: re-read with a layout-preserving extraction. The experience ranking uses 308 respondents (caption: N=308, three buckets at the 33rd and 67th percentiles of years of AI experience); data availability, collection, cleaning and management ranks first in all three buckets. The 551 figure is the number of survey respondents.
- Claim 2: the rules page names Martin Zinkevich as author and presents the rules as Google's best practices; it does not describe him further. The article no longer calls him a "Google engineer" or the rules "widely read", and the 50% line is framed as his rule of thumb.
- Claim 15: the 5%/95% glue-code figure is stated in the context of systems built around general-purpose ML packages (Sculley §5); the article now says so.
