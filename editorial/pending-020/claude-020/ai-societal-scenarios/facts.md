# ai-societal-scenarios — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** AI societal scenarios: expert forecasts, risk categories and uncertainty
- **Title (zh):** AI 社会情景：专家预测、风险类别与不确定性
- **Description (en):** How researchers try to think ahead about advanced AI and society: what large expert surveys actually measured and why their numbers move with question wording, how the 2025 International AI Safety Report sorts risks into malicious use, malfunctions and systemic risks while stressing uncertainty, and how the "AI as normal technology" view reads the same evidence differently.
- **Description (zh):** 研究者如何预先思考先进 AI 对社会的影响：大型专家调查到底测量了什么、为什么数字会随问法变化；2025 年《国际 AI 安全报告》怎样把风险分为恶意使用、故障和系统性风险，并强调不确定性；“AI 是普通技术”的观点又如何用不同方式解读同样的证据。
- **Kind:** `concept`. **Level:** `intermediate` (vocabulary of `src/data/topic-guides.json`).
- **Contested topic (batch-020 rule).** Every forecast, probability and judgment below is attributed to a named source and dated. The article makes no prediction of its own and does not say which position is right. Separate three kinds of statement: (1) what a survey measured (stated beliefs of respondents, autumn 2023); (2) what a synthesis report assesses (evidence published before 5 December 2024); (3) worldviews and arguments (Narayanan & Kapoor, April 2025). Nothing after 2026-09-04 (all sources are dated January 2024 – October 2025).

## Scope

**This article answers:** what "scenario" and "forecast" thinking about AI and society looks like in practice; how one large expert survey (Grace et al., fielded October 2023) elicited and aggregated forecasts of AI milestones, what its headline numbers mean and the caveats its authors give (framing effects, response rate, experts not being forecasters); how the International AI Safety Report (January 2025) organises risks (malicious use, malfunctions, systemic risks), what it says about the range of possible capability trajectories and the "evidence dilemma"; and how the "AI as normal technology" essay (Narayanan & Kapoor, April 2025) argues for slow, decades-long diffusion and against probability forecasting of catastrophic risks. A synthetic example shows how elicitation framing and aggregation choices move a headline "median year".

**Neighbouring topics (do not duplicate; link):**
- Published, link: [Misuse and dual use](/en/wiki/misuse-dual-use/) — malicious use, marginal risk, uplift studies, release decisions; this article only names "malicious use" as one IASR category and links there. [AI risk management](/en/wiki/ai-risk-management/) — registers, likelihood × impact matrices, NIST AI RMF; link for risk-management machinery. [Scaling laws](/en/wiki/scaling-laws/) — link when mentioning compute/data scaling trends; do not explain scaling laws here. [Benchmark design](/en/wiki/benchmark-design/) — link when mentioning construct validity of benchmarks. [Measuring AI value and ROI](/en/wiki/roi-measurement/) — productivity evidence, general-purpose technologies. [Human–AI decision-making](/en/wiki/human-ai-teaming/) — automation bias (IASR mentions it under passive loss of control). [Uncertainty calibration](/en/wiki/uncertainty-calibration/) — optional link when discussing how to judge probability forecasts.
- Batch-020 siblings, inline code only (not yet published): `ai-labor` (labour-market evidence and exposure scores belong there), `ai-environment`, `global-ai-governance` (summits, international bodies), `alignment-problem` (misalignment, loss of control mechanisms), `artificial-general-intelligence` (definitions of AGI and HLMI-like concepts), `ai-open-problems`.

## Sources actually read (fetched 2026-12-05 with plain curl; PDFs read as `pdftotext -layout` output)

| ID | Full reference and URL | What was read |
|---|---|---|
| `grace-thousands-ai-authors-2024-scoped-020` (new) | K. Grace, H. Stewart, J. F. Sandkühler, S. Thomas, B. Weinstein-Raun, J. Brauner, R. C. Korzekwa, "Thousands of AI Authors on the Future of AI", preprint dated January 2024; arXiv:2401.02843 version 3 (posted 8 Oct 2025; v1 5 Jan 2024, v2 30 Apr 2024). https://arxiv.org/abs/2401.02843v3 (PDF sha256 8a440d9f5c24…) | Abstract; §1; §2; Fig. 1 caption; §3.1, §3.1.1; §3.2.1–3.2.5 incl. footnote 1; §3.3; §4.1–4.3 (text, Table 2 caption); §5.2.1–5.2.3; §6.1–6.5 incl. footnote 6. Not read: §3.4–3.5, §4.4–4.6, appendices A–F (demographics, tables, response-bias analysis), figure contents beyond captions. Venue of a later journal version not checked; cite as arXiv v3. |
| `bengio-international-ai-safety-report-2025-scoped-020` (new) | Y. Bengio (Chair), S. Mindermann (scientific lead), D. Privitera (lead writer) et al., "International AI Safety Report" (The International Scientific Report on the Safety of Advanced AI), January 2025, DSIT research series 2025/001, © Crown 2025, Open Government Licence v3.0; arXiv:2501.17805v1 (29 Jan 2025). https://arxiv.org/abs/2501.17805v1 (PDF sha256 668704691a2b…, 298 pp.) | PDF pp. 1–28: contributors, disclaimer, contents, "About this report" (p. 10), Chair's note on o3 (pp. 11–12), Key findings (pp. 13–14), Executive Summary pp. 15–20 (purpose; Section 1 capabilities; Section 2 risks incl. the three categories and all bullet summaries up to copyright), Introduction (pp. 25–28). §1.3 "Capabilities in coming years" pp. 46–60 (key information box, key definitions, §1.3.1 opening, §1.3.2 opening, "Will the invention of novel approaches…", "Policy challenges"). §2.1.1 key information (p. 62). §2.2.3 Loss of control key information, definitions and opening (pp. 100–101). §2.3 note on "systemic risks" and §2.3.1 key information (p. 110). Not read: everything else (most of §1.1–1.2, §2.1.2–2.1.4 bodies, §2.2.1–2.2.2, rest of §2.2.3, §2.3.2–2.4, §3, Conclusion, references). The later 2026 edition of the report and its key updates were not read and are not cited. |
| `narayanan-kapoor-normal-technology-2025-scoped-020` (new) | A. Narayanan, S. Kapoor, "AI as Normal Technology: An alternative to the vision of AI as a potential superintelligence", Knight First Amendment Institute at Columbia University, essay series 25-09; web page dated April 15, 2025 (the page's "Cite as" line gives Apr. 14, 2025). https://knightcolumbia.org/content/ai-as-normal-technology | HTML essay read as tag-stripped text: introduction and "note to readers"; Part I in full (diffusion in safety-critical areas; diffusion limited by human/organisational change; external world as speed limit; benchmarks and construct validity; forecasting milestones; "Economic impacts are likely to be gradual"; speed limits to methods incl. Turing test and Dartmouth remarks); opening of Part II (intelligence vs capability and power, Figs 3–5 captions); opening of Part IV ("The challenge of policy making under uncertainty", first five paragraphs); "Final Thoughts"; "Cite as" line. Not read: rest of Part II, Part III (risks) body, rest of Part IV, footnotes beyond footnote 1. The PDF version was not downloaded. |

Also consulted for orientation only (not cited here): none. No Obsidian notes used for this topic.

Not read and not cited: the 2016 and 2022 ESPAI papers, Karger et al. 2023, Tetlock 2005, AI 2027 or other narrative scenarios, Metaculus pages, the Interim (May 2024) and 2026 editions of the International AI Safety Report, Bostrom. Where a read source mentions them, attribute as "X cites Y" or leave out.

## Key claims (each with locator)

### A. What a large expert survey measured (Grace et al.)
1. The 2023 Expert Survey on Progress in AI (ESPAI) received 2,778 responses from researchers who had published in 2022 at NeurIPS, ICML, ICLR, AAAI, IJCAI or JMLR; the authors call it the largest survey of AI researchers to their knowledge. [grace abstract, §1, §6.3]
2. Fielding: invitations went to 20,066 emails in October 2023 (1,607 bounced, leaving 18,459); the survey closed 24 October 2023; response rate 15%. A reward of USD 50 (or an equivalent charity donation) was offered to all participants after a pilot. [grace §6.3–6.4]
3. It is the third survey in a series (2016, 2022); the 2023 edition added four venues and had about four times as many participants as 2022. [grace §2]
4. Most questions went to random subsets of participants, so most questions have far fewer than 2,778 answers (e.g., HLMI n = 1,714; FAOL n = 774). [grace §2, §3.2.1–3.2.2, §6.4]
5. Timing questions were asked in two framings, each participant receiving one: **fixed-probabilities** (years until 10%, 50%, 90% chance) and **fixed-years** (probability within, usually, 10, 20 and 50 years; the HLMI question used 40 instead of 50). [grace §2, §3.3, §6.2, footnote 6]
6. Aggregation: a gamma cumulative distribution function was fitted to each respondent's three year–probability pairs, and the aggregate is the mean of these individual distributions; the two framings were combined with equal weight. [grace §2, §3.1, §3.3]
7. Figure 1's intervals (25%–75%) show the aggregate of uncertainty expressed by participants, not estimation (sampling) uncertainty. [grace Fig. 1 caption]
8. "Feasible" for the 39 tasks meant one of the best-resourced labs could implement it in under a year if it chose to. The aggregate gave at least a 50% chance within ten years for most tasks (text: "all but four"; it then lists six tasks expected to take longer than ten years, e.g. installing electrical wiring in a new home, 17 years; proving publishable mathematical theorems, 22 years; a Millennium-Prize-type problem, 27 years). [grace §3.1] — note the four/six inconsistency inside the paper; quote the six named examples only if needed.
9. For the 32 tasks repeated from 2022, the aggregate 50% year moved earlier for 21 and later for 11; on average 1.0 year earlier (SD 2.0). [grace §3.1.1]
10. **HLMI** was defined as unaided machines accomplishing every task better and more cheaply than human workers ("think feasibility, not adoption"), with respondents told to assume scientific activity continues without major negative disruption. Aggregate: 10% by 2027, 50% by 2047; in the 2022 survey 2029 and 2060. Between 2016 and 2022 the 50% year moved only from 2061 to 2060. [grace abstract, §3.2.1, footnote 1]
11. **FAOL** (full automation of labour: every occupation fully automatable) aggregate: 10% by 2037, 50% by 2116 (2164 in 2022). [grace abstract, §3.2.2]
12. The 50% dates for FAOL have been more than sixty years later than for HLMI in all three surveys (about 70 years in 2023), although the two concepts are close. The authors say they do not know why; if both name the same event, the gap "would seem to be a framing effect", but the question blocks also differ (only HLMI carried the no-disruption assumption; FAOL was preceded by questions about four specific occupations), and respondents may read FAOL as requiring adoption or physical manipulation. [grace §3.2.2–3.2.3]
13. Framing effect: for HLMI, the 50% year was 34 years ahead for fixed-years respondents and 17 years ahead for fixed-probabilities respondents (twice as far). This effect had been seen before; the authors "do not know if one framing is more accurate". [grace §3.3]
14. Respondents disagree and know it: asked how much they disagree with the typical AI researcher about when HLMI will exist (n = 671), 44% said "not much", 46% "a moderate amount", 10% "a lot". [grace §3.2.5]
15. Concern about eleven scenarios over the next thirty years (n = 1,345): every scenario was rated substantial or extreme concern by more than 30%; the highest were spread of false information such as deepfakes (86%), manipulation of large-scale public opinion trends (79%), dangerous groups making powerful tools such as engineered viruses (73%), authoritarian rulers using AI to control populations (73%), and AI worsening economic inequality (71%). The authors note that a rating cannot tell whether a scenario is judged likely, severe or both. [grace §4.1]
16. Long-run value of HLMI: 68.3% thought good outcomes more likely than bad; 57.8% gave at least 5% to extremely bad outcomes (e.g. human extinction); median 5% (mean 9%); 38% gave at least 10%. Among net optimists 48.4% gave ≥5% to extremely bad outcomes; among net pessimists 58.6% gave ≥5% to extremely good ones. [grace §4.2]
17. On three differently worded extinction/disempowerment questions, between 41.2% and 51.4% of respondents gave more than 10%, depending on wording (each respondent saw only one wording). [grace §4.3] — the abstract instead says "between 37.8% and 51.4%… at least a 10% chance"; if quoted, use the §4.3 body figures and say "depending on how the question was worded".
18. The authors' own caveats: forecasting is hard and subject-matter experts have performed poorly in other studies; their respondents have no known special forecasting skill; wide disagreement limits how many can be right; framing effects suggest even aggregate answers are not an accurate guide; still, they argue AI researchers' guesses are one useful input among others (hardware trends, capability trends, economic analyses, forecasters). [grace §1, §5.2.1]
19. Participation: 15% response rate, described as typical for large expert surveys; participation bias is possible; they looked for response bias and report none large. The sample change from 2022 (two venues → six) could affect comparisons; the NeurIPS/ICML subset looked similar to the full sample. [grace §5.2.2–5.2.3]

### B. A synthesis report's risk categories and stated uncertainty (International AI Safety Report, January 2025)
20. The first full International AI Safety Report followed an interim report (May 2024); 96 AI experts contributed, including an Expert Advisory Panel nominated by 30 countries, the OECD, the EU and the UN; chaired by Yoshua Bengio. Nations at the Bletchley Park AI Safety Summit (November 2023) agreed to support it; it was to be presented at the AI Action Summit in Paris (February 2025). [iasr pp. 2, 10, 25]
21. It "does not recommend specific policies", is a synthesis of existing research, and does not represent the views of the governments that supported it; it considered evidence published before 5 December 2024 and notes that not all sources are peer-reviewed. [iasr p. 6 disclaimer, p. 10, pp. 25–26]
22. Its scope is **general-purpose AI** (AI that can perform or be adapted to a wide variety of tasks), which it distinguishes from AGI: the term AGI "lacks a universal definition" and typically refers to a potential future AI equalling or surpassing human performance on all or almost all cognitive tasks. [iasr p. 27]
23. Risks are classified into three categories, each containing risks that have already materialised and risks that might in the next few years: **malicious use** (harm to individuals through fake content; manipulation of public opinion; cyber offence; biological and chemical attacks), **malfunctions** (reliability issues; bias; loss of control) and **systemic risks** (labour market; global AI R&D divide; market concentration and single points of failure; environment; privacy; copyright). A separate section treats open-weight models. [iasr pp. 7, 17–20]
24. "Systemic risks" here means broader societal risks of deployment beyond individual models' capabilities, not the EU AI Act's use of the term. [iasr p. 110 note]
25. Evidence quality is uneven and stated as such: e.g., reports of harm from AI-generated fake content are common but reliable statistics on frequency are lacking; evidence on prevalence and effectiveness of AI-enabled opinion manipulation remains limited. [iasr pp. 18, 62]
26. Capability trajectories: further advances "could be anything from slow to extremely rapid"; the report says both expert opinion and available evidence support slow, rapid and extremely rapid trajectories, and experts disagree about whether further scaling will overcome current limitations. [iasr p. 13, p. 16, p. 46]
27. Trend estimates it reports for cutting-edge models (approximate, recent years): pre-training compute about 4× per year, dataset size about 2.5× per year, algorithmic efficiency about 3× per year (higher uncertainty), hardware efficiency about 1.3× per year. "If recent trends continue", by end-2026 some models would use roughly 100× the training compute of 2023's most compute-intensive models and about 10,000× by 2030; the report adds that scaling at today's pace is more likely to become infeasible after the 2020s because of data, chip, capital and energy bottlenecks. [iasr p. 46; p. 16–17]
28. Sudden large and broad algorithmic improvements are described as rare and hard to forecast from past trends, "but cannot be ruled out"; evidence is "highly limited". [iasr §1.3 "Will the invention of novel approaches…", p. 60]
29. On emerging risks, experts interpret the evidence differently: "some think that such risks are decades away, while others think" general-purpose AI could lead to societal-scale harm within the next few years. [iasr p. 13]
30. Loss of control is defined as hypothetical future scenarios in which AI systems operate outside anyone's control with no clear path to regaining it. The report states broad consensus that current general-purpose AI lacks the capabilities to pose this risk, while expert opinion on likelihood within the next several years ranges from implausible to likely. [iasr p. 19, p. 100]
31. The **evidence dilemma**: policymakers must often weigh benefits and risks without much scientific evidence; acting early on limited evidence may prove ineffective or unnecessary, but waiting could leave society unprepared. Early-warning systems and risk-management frameworks are cited as ways companies and governments try to reduce this dilemma. [iasr p. 14]
32. The Chair's note says that after the writing period an OpenAI model (o3) showed markedly stronger test results, so the report's risk assessments "should be read with the understanding" that capabilities had advanced; there was no evidence yet about its real-world impacts. [iasr pp. 11–12]
33. The report's closing key finding: the future of general-purpose AI is uncertain, with very positive and very negative outcomes possible even in the near future, and societies' and governments' decisions will determine the path ("AI does not happen to us"). [iasr p. 14]

### C. A contrasting worldview (Narayanan & Kapoor, April 2025)
34. They describe "AI as normal technology" as three things at once: a description of current AI, a prediction about the foreseeable future, and a prescription; it contrasts with utopian and dystopian views that treat AI like a separate, potentially superintelligent species. They say they describe what they view as the median outcome and do not quantify probabilities. [nk introduction]
35. They separate invention (new methods), innovation (products and applications), adoption (a person or firm deciding to use it) and diffusion (the society-wide process), and argue that transformative economic and societal impacts will be slow, on a timescale of decades, as with electricity and other general-purpose technologies. [nk introduction, Part I]
36. They argue that benchmarks measure progress in methods, not real-world usefulness ("construct validity"), and that forecasting questions defined by narrow skills such as exam performance say little about impact. [nk Part I "Benchmarks do not measure real-world utility"]
37. They argue that the "goalpost of AGI" moves as automation changes which tasks are economically valuable, and that intelligence is not well defined or measurable on one scale; they prefer to analyse capability and power. [nk Part I "Economic impacts are likely to be gradual"; Part II opening]
38. On policy under uncertainty, they argue that compromise between the "superintelligence" and "normal technology" worldviews is unlikely to work, favour resilience and reducing uncertainty, and argue that probability estimates of catastrophic AI risk lack meaningful epistemic foundations. They say they "deemphasize probability forecasting". [nk Part IV opening; Final Thoughts]
39. They describe their essay as stating a worldview rather than defending a proposition point by point. [nk "A note to readers"]

### D. How to read these together (synthesis for the writer, each piece attributed)
40. The three sources answer different questions: a survey records stated beliefs of a population at one time (Grace); a synthesis report grades evidence and lists risk categories without forecasting a single path (IASR); an essay proposes a worldview and a different set of indicators (adoption intensity, diffusion) (Narayanan & Kapoor). The article should present them side by side, not rank them.

## Equations

$$G(t)=\frac{1}{n}\sum_{i=1}^{n}F_i(t)$$
Aggregate ("mixture") forecast used in the survey and in the example: $F_i(t)$ is respondent $i$'s fitted probability that the milestone is reached within $t$ years, $n$ the number of respondents. The headline "50% year" is the $t$ where $G(t)=0.5$. Plain reading: average everyone's probability curves, then read off where the average curve crosses one half. (Grace §3.1 describes averaging fitted gamma distributions; the example fits log-normals instead.)

$$F_i(t)=\Phi\!\left(\frac{\ln t-\mu_i}{s_i}\right)$$
Log-normal curve fitted in the example (our choice; the survey fitted gamma distributions): $\Phi$ is the standard normal cumulative distribution function, $e^{\mu_i}$ the respondent's median number of years, $s_i>0$ the spread. The example fits $\mu_i,s_i$ by least squares through the respondent's three (years, probability) answers. Plain reading: each person's answers are smoothed into one S-shaped curve.

## Worked example (example.py; synthetic, deterministic, about 0.5 s)

All 600 "respondents" and their beliefs are invented (seed 7, set once before the first run and not tuned; the code was not changed after seeing results). It is not the survey's data and forecasts nothing. Each respondent privately believes "years until a milestone" is log-normal (median around 25 years, wide spread). The example elicits answers in two framings, rounds them like people do, fits a curve per respondent and averages the curves.

Printed numbers (all from example.stdout.txt):
- **Part 1 (true beliefs, no elicitation error):** mixture of all 600 beliefs: median 22.8 years, 25%–75% range 11.5 to 45.1; median of the 600 individual medians 23.3 years; only 30.5% of respondents have their own median within 5 years of the mixture median; individual medians span 10.0 to 52.9 years (10th–90th percentile).
- **Part 2 (random half per framing, answers rounded — whole years, or probabilities to 5% clipped to 1–99%):** fixed-probabilities half median 22.4 (11.3 to 45.0); fixed-years half median 23.2 (11.7 to 45.8); both halves with equal weight 22.8 (11.5 to 45.4). Point: rounding and the choice of three fixed years alone move the halves by less than one year here.
- **Part 3 (assumed bias: fixed-years respondents state p^1.5 instead of p):** fixed-years half median 29.8 (16.0 to 58.7); combined 26.1 (13.4 to 51.6); ratio of half medians 1.33. Point: a response bias in one framing shifts the combined headline by about three years; the bias is an assumption chosen only to point the same way as the effect Grace et al. report, and its size is invented (their reported HLMI ratio was 34 vs 17 years, i.e. 2×; do not compare the numbers).
- **Part 4 (spread vs sampling uncertainty, Part 3 data, 300 bootstrap resamples):** bootstrap 90% interval of the combined median 25.1 to 27.2 years (width 2.1); 25%–75% range of the combined distribution 13.4 to 51.6 years (width 38.3). Point: the wide interval is disagreement and individual uncertainty, not imprecision of the estimate — this mirrors Grace's Fig. 1 caption.
- **Disclose in the article:** synthetic data; log-normal instead of gamma; the p^1.5 bias is assumed; seed 7 chosen before the first run.

## Exercises (with answers)

1. **Understanding.** A headline says "AI researchers predict human-level AI by 2047." What did the survey actually report? Answer: the aggregate (mean of fitted individual distributions) of 1,714 respondents' answers gave a 50% chance of HLMI by 2047, defined as unaided machines doing every task better and more cheaply than human workers, about feasibility not adoption, assuming science continues without major disruption (Grace §3.2.1). It is a 50% point of an averaged belief distribution, not a consensus date: the same survey gave 10% by 2027, a 2116 median for full automation of labour, and a 17-vs-34-year split by framing (§3.2.2, §3.3).
2. **Hand calculation.** Two respondents. At t = 20 years respondent A's curve gives 0.8 and respondent B's gives 0.2; A's own median is 10 years and B's is 40 years. What is the mixture probability at 20 years, and is 20 years the mixture median? Compare with the average of the two medians. Answer: G(20) = (0.8 + 0.2)/2 = 0.5, so 20 years is the mixture median. The average of the medians is (10 + 40)/2 = 25 years. Averaging curves and averaging medians are different summaries and can give different headline numbers.
3. **Evidence judgment.** In the survey, 86% rated "spread of false information e.g. deepfakes" a substantial or extreme concern. Does this show it is the most likely harm? Answer: No. The authors note that concern ratings cannot separate likelihood from severity (Grace §4.1); the question asked about concern over the next thirty years among 1,345 respondents. The IASR separately says reliable statistics on the frequency of harm from fake content are lacking (IASR p. 18, p. 62).
4. **Boundary / counterexample.** HLMI (all tasks) and FAOL (all occupations) sound almost identical, yet the 50% years differ by about 70 years. Give two explanations the authors themselves consider. Answer: a framing effect if both name the same event; differences in the question blocks (only HLMI assumed no major disruption; FAOL followed questions about specific occupations); readers interpreting FAOL as needing adoption or physical manipulation (Grace §3.2.3). The authors say they do not know which explains the gap.
5. **Method choice / transfer.** A ministry asks: "When will AI transform our labour market, and what should we watch?" Which of the three sources' approaches fit which part? Answer: an expert survey gives a distribution of stated beliefs and shows disagreement, but is sensitive to wording (Grace §5.2.1). A synthesis such as the IASR lists risk categories, grades evidence and frames plausible trajectories from slow to extremely rapid without choosing one, and points to early-warning indicators and the evidence dilemma (IASR pp. 13–14, 46). Narayanan & Kapoor would track adoption intensity and diffusion rather than benchmarks, and emphasise resilience over probability estimates (NK Part I, Part IV). A sound plan uses several and states which question each answers.
6. **Example reading.** In Part 4 of the example, why is the bootstrap interval (2.1 years wide) so much narrower than the 25–75% range (38.3 years wide)? Answer: the bootstrap measures how much the combined median would move if we sampled other respondents from the same synthetic population; the 25–75% range describes how spread out the averaged beliefs are. A precise estimate of an average belief can coexist with very wide disagreement (cf. Grace Fig. 1 caption).

## Chinese terminology

| English | Chinese |
|---|---|
| scenario | 情景 |
| forecast / prediction | 预测 |
| expert survey | 专家调查 |
| elicitation | 意见征询（引出概率） |
| framing effect | 框架效应 |
| fixed-years framing | 固定年份问法 |
| fixed-probabilities framing | 固定概率问法 |
| aggregate forecast / mixture | 汇总预测 / 混合分布 |
| response rate | 回复率 |
| participation (non-response) bias | 参与偏差（无应答偏差） |
| high-level machine intelligence (HLMI) | 高水平机器智能（HLMI） |
| full automation of labour (FAOL) | 劳动的完全自动化（FAOL） |
| feasibility vs adoption | 技术可行 vs 实际采用 |
| general-purpose AI | 通用型 AI（the IASR term; keep distinct from 通用人工智能 = AGI） |
| artificial general intelligence (AGI) | 通用人工智能（AGI） |
| malicious use | 恶意使用 (as in misuse-dual-use zh) |
| malfunctions | 故障 |
| systemic risks | 系统性风险 |
| loss of control | 失控 |
| evidence dilemma | 证据困境 |
| early warning system | 预警机制 |
| inference scaling | 推理阶段扩展（推理计算扩展） |
| diffusion (of technology) | 扩散 |
| adoption | 采用 |
| construct validity | 构念效度 (as in benchmark-design zh) |
| resilience | 韧性 |
| normal technology | 普通技术 |
| superintelligence | 超级智能 |
| bootstrap | Bootstrap 重采样 (as in the bootstrap zh article) |

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain summary (2–3 sentences): nobody can observe the future of AI and society, so researchers use structured tools — surveys of expert beliefs, synthesis reports that grade evidence, and explicit worldviews — and each gives a different kind of answer. Use the HLMI 2047 headline and the 17-vs-34-year framing split as the hook. State the article makes no forecast. Link misuse-dual-use and ai-risk-management.
2. `theory` — (a) Survey method: sample, framings, gamma fit, averaging, display equation 1 with plain reading; headline numbers (claims 1–17) with all caveats; HLMI vs FAOL gap. (b) IASR: scope (general-purpose AI vs AGI), three risk categories (claim 23), evidence grading, trajectories slow/rapid/extremely rapid and trend estimates (26–28), loss of control as hypothetical with disagreement (30), evidence dilemma (31). (c) Normal-technology worldview (34–39). Present (a)–(c) as different kinds of evidence (40).
3. `implementation` — The synthetic example, display equation 2, Parts 1–4 with the numbers; disclosures (synthetic, log-normal vs gamma, assumed bias, seed 7 untuned).
4. `limitations` — Survey limits (experts not forecasters, framing sensitivity, 15% response rate, subsets per question, wording-dependent extinction numbers, internal inconsistencies to be careful with); synthesis limits (evidence cut-off 5 Dec 2024, overtaken by o3 per Chair's note, uneven evidence, not policy advice); worldview limits (a stated worldview, not tested predictions; median outcome without probabilities). Example limits.
5. `exercises` — the six above.
6. `research` — Timeline: ESPAI 2016 → 2022 → 2023 survey (fielded Oct 2023, preprint Jan 2024, v3 Oct 2025); Bletchley Park Nov 2023 → interim report May 2024 → full report Jan 2025; Narayanan & Kapoor April 2025. Open questions named in the sources: how to measure progress reliably, risk thresholds, access to information (IASR p. 14 list); how informative aggregate forecasts are (Grace §5.2.1); measuring adoption and diffusion (NK). Next reading: `ai-labor`, `alignment-problem`, `global-ai-governance`, `artificial-general-intelligence` as inline code; scaling-laws, benchmark-design as links.

## Reference-link definitions (for the writer)

- [grace]: https://arxiv.org/abs/2401.02843v3
- [iasr]: https://arxiv.org/abs/2501.17805v1
- [nk]: https://knightcolumbia.org/content/ai-as-normal-technology

## Pitfalls for the writer

- Never write "experts predict X by year Y" without the definition, the "50% chance in the aggregate" wording, the survey date (autumn 2023), and the framing caveat. Never call it a consensus.
- HLMI ≠ AGI ≠ general-purpose AI. HLMI is the survey's defined term; IASR's general-purpose AI already exists by its definition; AGI is undefined per IASR. Do not mix them.
- Grace's abstract and body disagree on two details (extinction-share range 37.8% vs 41.2% lower bound; "all but four" vs six tasks beyond ten years). Prefer body figures with locators or omit.
- Do not present the IASR as making forecasts or recommending policy; it says it does not. Its compute numbers are conditional on "if recent trends continue". The 2026 edition was not read; say nothing about it.
- The IASR's "systemic risks" is not the EU AI Act's "systemic risk".
- Narayanan & Kapoor's essay is a worldview; their statements are predictions and prescriptions they state with uncertainty. Attribute every claim ("they argue"). Do not state that diffusion "will" be slow.
- In the example, the bias p^1.5 is invented; do not suggest it estimates the real framing effect. The example forecasts nothing about real AI.
- Money: write "USD 50", not a dollar sign.
- No advice to individuals, no own predictions, nothing after 2026-09-04.
