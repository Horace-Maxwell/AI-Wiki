# application-failure-analysis — fact sheet (batch 019)

## Scope

**This article answers:** how and why deployed AI applications fail, and how to analyse a failure or a set of failures: failure taxonomies (Sculley et al.'s ML-specific technical debt; the hard → soft → drift spectrum and long tail of bugs from Shankar et al.'s interviews; the AI Incident Database as a shared catalogue), recurring causes (specification and label problems, distribution shift, feedback loops, integration and pipeline issues, interface and use problems, organisational factors), structured analysis methods (Failure Modes and Effects Analysis, likelihood × severity risk charts and the SMACTR internal audit of Raji et al. 2020), and short case summaries taken only from published wiki articles or read sources. A synthetic simulation shows a recommender whose own decisions shape its labels degrading over retraining rounds, and a fault-attribution exercise matches a log of failures against candidate causes.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-incident-response` (declaring incidents, roles, mitigation, blameless postmortems — do not repeat; this article is about analysing causes), `application-selection` (feedback loops and label bias at selection time; Paleyes et al. row), `ml-monitoring`, `data-drift`, `concept-drift`, `data-leakage`, `slice-evaluation`, `out-of-distribution`, `clinical-prediction` (Epic sepsis model case; Michigan deactivation), `customer-support-ai` (Moffatt v. Air Canada), `credit-modeling`, `autonomous-driving`, `model-rollback`, `implicit-feedback`, `contextual-bandits`, `off-policy-evaluation`, `ml-testing`.
- Batch-019 siblings, inline code only: `product-experimentation`, `roi-measurement`, `human-ai-teaming`, `build-buy-decisions`; batch-019 group E (unpublished): `ai-risk-management`, `responsible-ai`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `raji-internal-audit-2020-scoped-019` (new) | I. D. Raji, A. Smart, R. N. White, M. Mitchell, T. Gebru, B. Hutchinson, J. Smith-Loud, D. Theron, P. Barnes, "Closing the AI Accountability Gap: Defining an End-to-End Framework for Internal Algorithmic Auditing", FAT* '20 (Barcelona, 27–30 Jan 2020), ACM, 12 pp., doi 10.1145/3351095.3372873. Read arXiv:2001.00973v1 (3 Jan 2020) as pdftotext output: abstract, §1, §2 (2.1–2.4), §3 (3.1 aerospace incl. 3.1.1 checklists, 3.1.2 traceability, 3.1.3 FMEA; 3.2 medical devices; 3.3 finance; 3.4 discussion and challenges), §4 (4.1 governance process; 4.2 scoping; 4.3 mapping; 4.4 artifact collection; 4.5 testing incl. 4.5.1 adversarial testing and 4.5.2 ethical risk analysis chart; 4.6 reflection incl. 4.6.1–4.6.4), §5 limitations, §6 conclusion, captions of Figs. 1–2. Not read: the supplementary worked example and online templates; references beyond spot checks. |
| `ensign-runaway-feedback-2018-scoped-019` (new) | D. Ensign, S. A. Friedler, S. Neville, C. Scheidegger, S. Venkatasubramanian, "Runaway Feedback Loops in Predictive Policing", Proceedings of Machine Learning Research 81:1–12, 2018 (Conference on Fairness, Accountability, and Transparency). Read arXiv:1706.09847v3 (22 Dec 2017) as pdftotext: abstract, §1 (incl. 1.1), §2 and 2.1 (PredPol model), §3.1–3.5 (urn model, Assumptions 3.1–3.6, Lemmas 2–4, Eqs. 1–3 and interpretation, the fix in 3.5.1–3.5.2), §4.1–4.3, §5.1–5.2, §6 discussion and limitations, Figs. 1–2 captions. Not read: references; the code repository. |
| `sculley-hidden-debt-2015-scoped-017` (reuse, row unchanged) | NeurIPS 2015 PDF re-downloaded 2026-12-04; whole body pp. 1–8 re-read. Used: abstract; §2 (entanglement and CACE, correction cascades, undeclared consumers); §3 (unstable and underutilized data dependencies); §4 (direct and hidden feedback loops; randomization as mitigation); §5 (glue code, pipeline jungles, dead experimental codepaths incl. the Knight Capital example as Sculley reports it); §6 configuration debt; §7 (fixed thresholds, monitoring: prediction bias, action limits, up-stream producers); §8 (cultural debt); §9. |
| `shankar-operationalizing-ml-2022-scoped-018` (reuse, row unchanged) | arXiv 2209.09125v1 PDF re-downloaded 2026-12-04. Re-read: abstract, §1 opening, §5 opening and §5.1.1–5.1.4 (data leakage examples; hard → soft → drift; false-positive alerts and alert fatigue; feedback delays, unnatural and natural drift; long tail of bugs; "unpredictable bugs, predictable symptoms"; slicing to isolate bugs; multi-staged deployments). |
| `mcgregor-aiid-2021-scoped-018` (reuse, row unchanged) | arXiv 2011.08512v1 re-downloaded 2026-12-04 and read in full (6 pp.). |

Case summaries reused from published wiki articles (not cited as new sources; described with a link to the article): `clinical-prediction` (Wong et al. external validation of the Epic Sepsis Model; Finlayson et al.: Michigan deactivated its sepsis alert in April 2020), `customer-support-ai` (Moffatt v. Air Canada, 2024), `application-selection` (Booking.com proxy-metric finding as reported by Paleyes et al.).

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): fault-tree analysis and "five whys" sources (none read, so neither method is described); Lum & Isaac 2016 (named by Ensign only); Paleyes et al. (cited through the application-selection article only); the live AI Incident Database; any FMEA standard (Raji's description is the only one used); Leveson's STAMP work (named by Raji only).

## Key claims

1. Sculley et al. argue that developing and deploying ML systems is relatively fast and cheap, but maintaining them over time is difficult and expensive; they frame this as technical debt that "compounds silently". [Sculley §1]
2. Sculley et al. list ML-specific risk factors: boundary erosion, entanglement, hidden feedback loops, undeclared consumers, data dependencies, configuration issues, changes in the external world and system-level anti-patterns. [Sculley abstract]
3. CACE ("Changing Anything Changes Everything"): changing one input's distribution, adding or removing a feature, or changing hyper-parameters, sampling or thresholds can change how all other features are used. [Sculley §2]
4. Unstable data dependencies: an input signal owned by another team or produced by another model can change at any time; even a silent "improvement" (e.g. fixing a mis-calibration the model had fitted) can harm the consumer. A frozen, versioned copy is a mitigation with staleness costs. [Sculley §3]
5. Direct feedback loops: a model may directly influence the selection of its own future training data; mitigations include some randomization or isolating part of the data from the model's influence. Hidden loops: two systems influence each other through the world. Loops that act gradually are harder to detect. [Sculley §4]
6. Sculley et al. suggest monitoring prediction bias (distribution of predicted labels vs observed labels), action limits, and up-stream producers; manually set thresholds may become invalid after retraining. [Sculley §7]
7. Sculley et al. note that a mature system might be at most 5% ML code and at least 95% glue code, and give the Knight Capital loss of $465 million in 45 minutes, apparently from obsolete experimental codepaths, as an example of dead-codepath danger. [Sculley §5]
8. Cultural debt: teams should reward deleting features, reducing complexity, reproducibility, stability and monitoring as much as accuracy gains. [Sculley §8]
9. Shankar et al. interviewed 18 ML engineers across applications including chatbots, autonomous vehicles and finance. [Shankar abstract, §1]
10. Engineers described a spectrum of data errors: hard errors (obviously bad predictions, e.g. swapped columns or a negative age), soft errors (a few nulls, still plausible output) and drift errors (live data from a seemingly different distribution, slow). Different types need different responses. [Shankar §5.1.2]
11. False-positive alerts were the most commonly discussed pain point; they led to alert fatigue and silenced alerts. One participant said roughly 90% of alerts were not immediate. [Shankar §5.1.2]
12. The interviewees' data issues, from most to least frequent: feedback delays (labels arriving late, e.g. at least two weeks for one participant), unnatural data drift (missing, incomplete or corrupted data), natural data drift (largely handled by frequent retraining). [Shankar §5.1.2]
13. Most bugs described were bespoke and not shared across participants, but they showed similar symptoms, e.g. a large gap between offline validation accuracy and production accuracy right after deployment; isolation almost always meant slicing data by groups. [Shankar §5.1.3]
14. Data leakage cases reported include embedding models trained on the same split as a downstream model, too few labels for a subpopulation at training time, and ignoring feedback delay during training. [Shankar §5.1.1]
15. Ensign et al.: predictive policing systems that update on discovered incidents (crime observed where police were sent) are susceptible to runaway feedback loops in which police are repeatedly sent back to the same neighbourhoods regardless of the true crime rate. [Ensign abstract]
16. Batch-mode retraining is inappropriate under feedback: hiring algorithms only see outcomes of people hired; predictive policing only observes crime where it patrols. [Ensign §1]
17. In Ensign et al.'s urn model with two regions of crime rates 10% and 11%, the process settles on sending police to the 11% region with probability 1 (Lemma 4). [Ensign §3.3]
18. Reported incidents (not caused by deployment) attenuate but do not remove runaway feedback in their model. [Ensign abstract, §3.4, §4.2.2]
19. Their remedy filters inputs: discard discovered incidents with a probability tied to how likely police were sent there (a rejection-sampling variant of Horvitz–Thompson weighting); in their simulations with this filter the urn and a PredPol simulation appear to converge to the true rates. [Ensign §3.5, §4.3, §5.2]
20. Ensign et al. note the PredPol model predicts where incidents will be reported or discovered, not where crime happens; their key assumption that observed incidents track true rates is generous, and real reporting is noisy and skewed. [Ensign §2.1, §6]
21. McGregor: mature industries such as aviation collect real-world failures in incident databases; without a collective memory, companies repeat the same AI mistakes. The AI Incident Database launched with more than 1,000 incident reports; incident numbers join several reports (e.g. incident 3, 18 reports on the Boeing 737 MAX 8 crashes). [McGregor abstract, §3]
22. AIID users include product managers, risk officers, engineers and researchers; a search for "translate" returned 40 reports, including a mistranslated post that led to an arrest. The database deliberately avoids a single shared taxonomy; partners layer their own namespaced taxonomies. [McGregor §3]
23. Raji et al. distinguish auditing for system reliability from auditing for societal harm: a system can pass engineering QA while failing declared ethical expectations. [Raji §2]
24. External audits usually come after deployment and see only outputs (e.g. via an API); internal auditors can access intermediate models and training data. [Raji §1, §2.4]
25. Raji et al. describe Failure Modes and Effects Analysis (FMEA) as a systematic safety-engineering method for examining a design for foreseeable failures, preceded by mapping known issues through literature review and interviews; they say they know of no prior use of FMEA for ethical risks in production AI. [Raji §3.1.3]
26. SMACTR: five audit stages — Scoping, Mapping, Artifact Collection, Testing, Reflection — each producing documents. FMEA begins at Mapping; testing is prioritised by the FMEA. [Raji §4, §4.3, §4.5]
27. Their ethical risk analysis chart combines likelihood (estimated from failures during adversarial testing) and severity (from the social impact assessment and interviews) into high, mid or low priority. [Raji §4.5.2]
28. Raji et al. stress the gap between designers' mental models of a system and actual use, including distributional drift and foreseeable misuse; large gaps between intended and actual use have been found in criminal justice and web journalism. [Raji §4.6.1]
29. Raji et al. cite Leveson: each local decision can be correct in its limited context yet lead to failure when decisions interact. [Raji §4.3.2]
30. Internal audits have limits: auditors share organisational interests, and audits are one part of a wider system of checks. [Raji §5]

## Equations

1. Expected naive label under exposure (our notation, illustrating Sculley's direct loop and Ensign's point that observed incidents depend on deployment):
$$\mathbb E\big[\hat p_i^{\text{naive}}\big]=\frac{m_i}{n}\,p_i,\qquad \mathbb E\big[\hat p_i^{\text{exp}}\big]=p_i$$
$p_i$: true click (or event) rate of item $i$; $m_i$: number of sessions in which the system showed it; $n$: all sessions; $\hat p_i^{\text{naive}}=c_i/n$ counts clicks over all sessions; $\hat p_i^{\text{exp}}=c_i/m_i$ divides by exposure. Reading: the naive label multiplies quality by how often the system chose to look.

2. Attribution by symptoms (naive Bayes; our construction):
$$P(c\mid s)\;\propto\;P(c)\prod_{j}P(s_j\mid c)$$
$c$: candidate cause; $s=(s_1,\dots,s_J)$: recorded symptoms; $P(s_j\mid c)$: the analyst's table. Assumes symptoms independent given the cause.

3. Priority (our numeric simplification of Raji's likelihood × severity chart):
$$R_c=L_c\times S_c$$
$L_c$: share of failures attributed to cause $c$; $S_c$: mean severity (1–3) of those failures.

## Worked example (example.py, numpy only, < 1 s, seed 2019, all synthetic)

Part 1: 40 items, top 8 shown, 5000 sessions per round, 20 rounds, 20 repeated runs averaged; true click rates drift each round (random walk, sd 0.15 on the logit scale). A fair pilot (200 views per item) sets the first estimates. Three retraining rules: naive (label = clicks / all sessions, so unshown items get 0), corrected (clicks / views, unshown items keep old estimates), explore (10% of sessions see a random 8; clicks / views). Metric: expected clicks as a share of the best possible top 8 (exploration traffic counted).

Printed (share of achievable clicks at rounds 0, 1, 2, 5, 10, 20):
- naive 0.967 0.948 0.930 0.883 0.824 0.728; items ever in top 8: 8.0 of 40
- corrected 0.966 0.951 0.955 0.937 0.913 0.870; 15.2 of 40
- explore 0.924 0.917 0.916 0.925 0.922 0.924; 19.6 of 40
- naive label for p = 0.10 shown in 1000 of 5000 sessions: 0.020; never shown: 0.000.

Part 2: 400 synthetic failures, six causes (label/spec, shift, feedback, integration, interface, organisation), eight binary symptoms, the analyst's P(symptom | cause) table and priors (invented). Attribution accuracy: 1 symptom 0.302; 3 symptoms 0.460; all 8 symptoms 0.635. Most common confusion: integration logged as shift (13 cases). Priority table (true count, attributed count, mean severity, priority): shift 97/109/1.73/0.473; label/spec 80/77/2.16/0.415; integration 94/89/1.66/0.370; feedback 33/45/2.20/0.248; organisation 58/39/2.15/0.210; interface 38/41/1.90/0.195.

Design notes: the analyst uses the true symptom table (idealised); real tables are guesses. Priors, symptom probabilities and severities are invented. Runs are averaged over 20 repeats so no single seed was picked; the seed was not tuned. One label in the printout was changed after the first run ("items ever shown" → "items ever in top 8") because exploration traffic shows every item; no numbers changed.

## Exercises (with answers)

1. (Understanding) Why can a model that is retrained every week on its own logged outcomes get worse even if each retraining fits its data well? — Answer: the logs only contain outcomes for what the model chose; unshown items or unvisited regions get no positive labels, so the training data mix quality with exposure (Eq. 1). Each retrain confirms earlier choices (Sculley §4, Ensign §1). In the toy, the naive rule never changes its top 8 after round 0 and falls from 0.967 to 0.728 of achievable clicks as the world drifts.
2. (Hand calculation) An item with true click rate 0.12 is shown in 1500 of 6000 sessions. Naive label? Exposure-corrected expected label? A second item with rate 0.05 is shown in all 6000 sessions: which looks better to the naive rule? — Answer: naive 1500/6000 × 0.12 = 0.030; corrected 0.12; second item naive 0.05 (= corrected). The naive rule ranks the worse item first (0.05 > 0.030).
3. (Boundary) In the toy, does exploration always win? — Answer: no. At round 0 it earns 0.924 against 0.967 for the naive rule, because 10% of sessions see random items. It only pays off when the world changes or the initial estimates are poor; here it overtakes the naive rule between rounds 2 and 5 and the corrected rule between rounds 5 and 10. In a static world with a good pilot, exploration is a pure cost.
4. (Evidence judgment) A team's only failure record is "accuracy dropped". Can they say which cause it was? — Answer: rarely. In the toy, one symptom identifies the true cause in 30.2% of failures, little better than always guessing the commonest cause (25% prior). Recording whether the drop was sudden and coincided with an upstream change raises it to 46.0%; all eight symptoms to 63.5%. Integration bugs were most often mistaken for shift. This matches Shankar et al.'s report that bugs are bespoke but symptoms recur.
5. (Transfer / method choice) A city plans to send inspectors where past violations were found. Using the sources, what should the analysis check before launch? — Answer: whether violations are only recorded where inspectors go (discovered vs reported, Ensign §3); a plan for a randomised or reweighted share of inspections (Sculley §4; Ensign §3.5); an FMEA of foreseeable failures with likelihood and severity ranked (Raji §3.1.3, §4.5.2); and who is harmed by false positives and negatives (Raji §4.3).

## Chinese terminology

| English | 中文 |
|---|---|
| failure analysis | 失败分析 / 故障分析 |
| failure taxonomy | 失败分类法 |
| technical debt | 技术债 |
| entanglement; CACE | 纠缠；“牵一发而动全身”（CACE 原则） |
| unstable data dependency | 不稳定的数据依赖 |
| feedback loop (direct, hidden) | 反馈回路（直接、隐性） |
| runaway feedback loop | 失控的反馈回路 |
| discovered vs reported incidents | 发现的事件与报告的事件 |
| exposure | 曝光 |
| exploration | 探索 |
| distribution shift / data drift | 分布偏移 / 数据漂移 |
| hard, soft, drift errors | 硬错误、软错误、漂移错误 |
| alert fatigue | 告警疲劳 |
| feedback delay / label delay | 反馈延迟 / 标签延迟 |
| specification problem; proxy label | 规格问题；代理标签 |
| integration bug; pipeline | 集成缺陷；流水线 |
| incident database | 事故数据库 |
| Failure Modes and Effects Analysis (FMEA) | 失效模式与影响分析（FMEA） |
| likelihood × severity | 可能性 × 严重程度 |
| internal algorithmic audit | 内部算法审计 |
| SMACTR (Scoping, Mapping, Artifact Collection, Testing, Reflection) | SMACTR（界定范围、梳理、收集材料、测试、反思） |
| fault attribution | 故障归因 |
| symptom | 症状 |
| slice | 切片 |
| postmortem | 事后复盘 |

## Pitfalls for the writer

- Sculley's paper is a position paper from Google experience, not a measured study; Shankar's findings are qualitative (18 interviews). Do not turn them into frequencies.
- Ensign's results are inside an urn model under generous assumptions (incidents track true rates); "appear to converge" is their wording for the fix in simulation. Do not claim real policing data were corrected.
- The AIID count (more than 1,000 reports) is from the 2020 preprint; do not state current counts.
- FMEA and the risk chart are described by Raji et al. for ethical risk in an internal audit; the numeric product R = L × S and the symptom table are ours.
- Fault trees and five whys: no source read; do not describe them.
- Case summaries (sepsis, Air Canada, Booking.com) must stay within what the linked wiki articles say.
- Incident handling, roles and postmortems belong to ml-incident-response; only link.

## Checker corrections (independent AI check, 2026-12-04)

- Ensign et al. §1 names hiring, policing and loans as feedback examples; recommenders are not mentioned there. The article now attributes only the hiring example to Ensign et al. and presents the recommender as its own analogy.
- Ensign et al. §2.1 says PredPol predicts where incidents will be reported or discovered (not only discovered). Their §6 adds that without the assumption that incidents track true rates, their fix might not continue to work; the article now says so.
- Shankar et al. §5.1.3: several named participants (not most engineers) said they debugged without a systematic framework; slicing was almost always the method for isolating bugs. Wording corrected.
- Sculley et al. §2: CACE covers hyper-parameters, learning settings and convergence thresholds, not decision thresholds; the article now says "hyper-parameter". The §1 phrase "compounds silently" refers to hidden technical debt; the article now says so.
- Code note: the corrected rule, not only the explore rule, smooths each new estimate toward the old one with weight 50; the implementation text now says so. The 25% baseline in exercise 4 is the design prior (97 of 400 failures in the run).
