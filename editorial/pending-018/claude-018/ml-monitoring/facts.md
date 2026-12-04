# ml-monitoring — fact sheet (batch 018)

## Scope

**This article answers:** what to watch once a model is serving real traffic, and how to turn those measurements into alerts people will act on. Layers: service health (latency, traffic, errors, saturation), data quality (schema, ranges, missing values, sentinel defaults), input and prediction distributions, model quality when labels arrive late, proxy signals (prediction bias, positive rate, staleness), alert thresholds and alert fatigue, dashboards versus pages, and ownership (on-call, tickets, SLOs). A toy service shows which signal catches which incident and how early, and how many false alarms each threshold costs.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-lifecycle` (stages, ML Test Score, retraining policies; its toy already compares retraining schedules and alarm-triggered retraining — do not repeat), `model-serving`, `inference-latency` (tail latency in depth), `data-pipelines` (schema checks and training–serving skew in depth), `feature-stores`, `model-registry`, `hypothesis-testing`, `multiple-testing`, `uncertainty-calibration`, `domain-adaptation`.
- Batch-018 siblings / later, inline code only: `data-drift` (the statistics of detecting P(x) changes: KS, MMD, PSI, multiple testing), `concept-drift` (P(y|x) changes, label shift), `ml-observability` (logging, tracing, debugging), `deployment-strategies`, `canary-shadow`, `model-rollback`, `ml-incident-response`, `slice-evaluation`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sre-monitoring-distributed-systems-scoped-018` (new) | Rob Ewaschuk (ed. Betsy Beyer), "Monitoring Distributed Systems", chapter 6 of Google's *Site Reliability Engineering* book, free online edition at sre.google (page footer: Copyright 2017 Google, Inc.; published by O'Reilly Media; CC BY-NC-ND 4.0). Fetched as HTML 2026-12-04, converted to text, read the whole chapter: intro, Definitions, Why Monitor?, Setting Reasonable Expectations, Symptoms Versus Causes (Table 6-1), Black-Box Versus White-Box, The Four Golden Signals, Worrying About Your Tail, Choosing an Appropriate Resolution, As Simple as Possible No Simpler, Tying These Principles Together, Monitoring for the Long Term (Bigtable and Gmail case studies), The Long Run, Conclusion, footnotes 22–25. Not read: other chapters (incl. ch. 4 SLOs and ch. 10 Practical Alerting), the [Hol14] reference. |
| `shankar-operationalizing-ml-2022-scoped-018` (new) | S. Shankar, R. Garcia, J. M. Hellerstein, A. G. Parameswaran, "Operationalizing Machine Learning: An Interview Study", arXiv:2209.09125v1 (16 Sep 2022), 20-page PDF, pdftotext, cited by section. Read: abstract, §1, §2, §3 (3.1–3.3), §4 (4.1–4.5 incl. 4.5.1–4.5.6), §5 opening and §5.1 (5.1.1–5.1.4). Not read: §5.2 onward (anti-patterns, tool stack), §6, appendices A–C (questions, transcripts, codes). |
| `breck-ml-test-score-2017-scoped-017` (reuse, unchanged row) | Google-hosted PDF re-downloaded 2026-12-04 and re-read: §V opening and Monitor 1–7 (pp. 6–7). (Row text records the batch-017 reading of pp. 1–8.) |
| `sculley-hidden-debt-2015-scoped-017` (reuse, unchanged row) | NeurIPS PDF re-downloaded 2026-12-04 and re-read: §7 "Dealing with Changes in the External World" (fixed thresholds; monitoring and testing: prediction bias, action limits, up-stream producers; automated response), p. 7. |

Not read (mentioned only as reported or not at all): Google SRE book chapters other than 6; Hollan "cardiac alarm management" [Hol14]; Polyzotis et al. data-management surveys; any vendor monitoring documentation.

## Key claims

1. The SRE chapter defines monitoring as collecting, processing, aggregating and displaying real-time quantitative data about a system (query counts and types, error counts, processing times, server lifetimes). [SRE "Definitions"]
2. It distinguishes white-box monitoring (internal metrics, logs, instrumented endpoints) from black-box monitoring (testing externally visible behaviour as a user would see it); black-box is symptom-oriented and catches active problems, white-box can also catch imminent problems and failures masked by retries. [SRE "Definitions", "Black-Box Versus White-Box"]
3. A dashboard is a prebuilt summary view of a service's core metrics; an alert is a notification meant to be read by a human, delivered as a ticket, an email alert or a page. [SRE "Definitions"]
4. Good monitoring answers two questions, what is broken (the symptom) and why (a possibly intermediate cause); in a layered system one team's symptom is another's cause. [SRE "Symptoms Versus Causes", Table 6-1, "Black-Box Versus White-Box"]
5. The four golden signals for a user-facing system are latency, traffic, errors and saturation; error latency should be tracked separately because a fast failure can make average latency look good. Errors include implicit failures (a success code with wrong content) and policy failures (slower than a committed response time). [SRE "The Four Golden Signals"]
6. Means hide tails: with 100 ms average latency at 1000 requests per second, 1% of requests can easily take 5 seconds; collecting request counts in roughly exponential latency buckets shows the distribution. [SRE "Worrying About Your Tail", fn. 23]
7. Paging a human is expensive; when pages come too often, people second-guess, skim or ignore them, sometimes missing a real page masked by noise. Alerts should not fire simply because something seems a bit weird. [SRE "Why Monitor?"]
8. Rules that page should be simple, predictable and reliable; rarely exercised alerting configuration and signals used by no dashboard or alert are candidates for removal. Google SRE avoids "magic" systems that learn thresholds or detect causality automatically (with simple rate-change rules as an exception). [SRE "Setting Reasonable Expectations", "As Simple as Possible"]
9. Every page should be actionable, need intelligence rather than a robotic response, and be about a novel problem; a person can react with urgency only a few times a day before becoming fatigued. Pages with rote, algorithmic responses are a red flag; they should be automated or their root cause fixed. [SRE "Tying These Principles Together", "Gmail" case]
10. Bigtable case: alerts tied to a mean-latency SLO fired so often that the team missed real user-facing problems; the team temporarily relaxed the SLO to 75th-percentile latency and disabled email alerts, which freed time for real fixes. [SRE "Bigtable SRE: A Tale of Over-Alerting"]
11. Email alerts have very limited value and become noise; a dashboard of ongoing subcritical problems is better. Page frequency (incidents per shift) is reviewed quarterly with management. [SRE "Conclusion", "The Long Run"]
12. Breck et al.: the standard approach is a constantly updated dashboard plus automatic alerts when metrics deviate significantly; for ML, monitor serving systems, training pipelines and input data; an ML-specific response is rolling back the learned model rather than the code. [Breck §V opening, p. 6]
13. Breck's monitoring tests: dependency changes notify the team (Monitor 1); data invariants hold in training and serving inputs, using the schema, with alert thresholds tuned for a useful balance of false positives and negatives (Monitor 2); training and serving features compute the same values, checked by logging serving traffic and comparing statistics such as min, max, mean and fraction missing (Monitor 3); models are not too stale, measured by model age and age of upstream tables (Monitor 4); numerical stability, e.g. first NaN or infinity (Monitor 5); computing performance regressions, dramatic or slow-leak (Monitor 6); prediction-quality regressions on served data (Monitor 7). [Breck §V, pp. 6–7]
14. Monitor 7: validation data are always older than serving data, and correct labels may not be known soon after serving. Options: measure prediction bias on slices (e.g. 90% of predictions of probability 0.9 should be positive); use immediate labels where they exist (e.g. ad clicks); have raters label a sample of logged serving inputs. Thresholds can be based on quality bounds at launch, and a responder should be notified when quality drifts outside them. [Breck Monitor 7, p. 7]
15. Sculley et al.: in a changing world, unit and end-to-end tests are insufficient; comprehensive live monitoring with automated response is needed. Starting points: prediction bias (predicted label distribution should match observed; a null model also passes, so it is a diagnostic, not proof of quality), action limits that fire alerts when hit, and monitoring of upstream producers with SLOs that propagate in both directions. [Sculley §7, p. 7]
16. Sculley et al.: manually set decision thresholds can become invalid when a model is updated on new data. [Sculley §7, p. 7]
17. Shankar et al. interviewed 18 ML engineers (2021–2022 academic year) across sectors such as autonomous vehicles, finance, ads and NLP; they describe four routine tasks, the last being monitoring and response (tracking live metrics with queries or dashboards, slicing sub-populations, patching with non-ML heuristics, adding live failures to the evaluation set). [Shankar abstract, §1, Table 1, §3.1, §4.1]
18. Participants continuously monitored features and predictions: bounds on values, completeness (fraction non-null), "common sense checks", and schema checks; one participant said nobody knows how to set the alert predicate values on top of the metrics. [Shankar §4.5.4]
19. Data errors form a spectrum: hard errors (swapped columns, impossible values such as negative age) give obviously bad predictions; soft errors (a few nulls) still give reasonable-looking predictions and are hard to catch; drift errors happen slowly as live data come from a seemingly different distribution. [Shankar §5.1.2]
20. False-positive alerts were the most commonly discussed pain point; engineers placed alerts on every input and output column, and with many metrics the chance that at least one fires is high. Alert fatigue led to silencing alerts and missing real drops; one participant estimated about 90% of alerts were not immediate. [Shankar §5.1.2 "Dealing with Alert Fatigue"]
21. The most frequent data issue reported was feedback delay: ground-truth labels arriving late, by unpredictable amounts; one participant said feedback was delayed by at least two weeks. Recommender systems with immediate clicks did not have this problem. [Shankar §5.1.2 "Creating Meaningful Data Alerts"]
22. Participants worried less about slow natural drift (frequent retraining handled it) than about "unnatural" drift: missing, incomplete or corrupted data causing sharp drops. None reported having solved the problem of alerts that are neither too noisy nor too quiet. [Shankar §5.1.2]
23. A common symptom of unnatural data drift was a large gap between offline validation accuracy and production accuracy right after deployment; isolating bugs was almost always some form of slicing data by customer groups. [Shankar §5.1.3]
24. Organisational practice: on-call rotations of one or two weeks with tickets and incident reports; a central queue of ML bugs; some organisations set SLOs for pipelines (e.g. 95% accuracy for an image classifier); keeping older or simpler fallback models; rule-based filter layers. [Shankar §4.5.2, §4.5.3, §4.5.6]
25. Product metrics (click-through, churn) were tied to model evaluation alongside ML metrics. [Shankar §4.4.4]
26. Retraining cadences ranged from hourly to every few months, and no participant reported a scientific procedure for choosing the cadence. [Shankar §4.5.1]

## Equations

Alarm rule (our formalisation of "deviates significantly from a reference band"; a z-score against reference days):

$$z_t=\frac{m_t-\bar m_{\text{ref}}}{s_{\text{ref}}},\qquad \text{alarm if } \lvert z_t\rvert>k$$

$m_t$: today's value of a metric; $\bar m_{\text{ref}}$, $s_{\text{ref}}$: its mean and standard deviation over clean reference days; $k$: threshold.

Expected false alarms per day with $M$ independent metrics, each with false-alarm probability $\alpha$ per day (standard probability, our calculation):

$$\mathbb E[\text{false alarms per day}]=M\alpha,\qquad \Pr(\text{at least one})=1-(1-\alpha)^{M}$$

For a normal metric, $\alpha=\Pr(\lvert Z\rvert>k)$ = 0.0455 (k=2), 0.0027 (k=3), 0.00006 (k=4). With M = 14: 0.64, 0.038, 0.0009 per day.

Delayed labels: the earliest day a quality drop starting on day $t_0$ can be seen is

$$t_{\text{seen}}\ \ge\ t_0+L$$

$L$: label delay in days.

Standard error of daily accuracy (reused from ml-lifecycle idea; our calculation): $\sqrt{a(1-a)/N}$ = sqrt(0.814 × 0.186 / 2000) = 0.0087; the measured reference daily sd is 0.0079.

## Worked example (example.py; synthetic)

A logistic-regression model (fitted with Newton steps on 10000 clean examples) serves 2000 requests a day. Features x1..x5 ~ N(0,1); true logit −0.5 + 2.0 x1 + 1.5 x2 + 0.3 x4 (x3, x5 irrelevant). 1% of values are missing on a normal day and are imputed with 0. Labels arrive 7 days late. 14 metrics are computed daily: p99 latency, error rate, missing rate and mean of each of the 5 features, predicted positive rate, accuracy. Alarm bands come from 30 clean reference days (mean and sd per metric). Five separate 60-day runs each inject one incident starting day 20:
- missing values: 40% of x2 arrive null (imputed 0);
- sentinel bug: 40% of x2 reach the model as −1 (labels still come from the true x2);
- benign drift: mean of x3 rises 0.04 per day;
- slow dependency: for 3 days, 5% of requests take an extra 300 ms;
- relationship change: x2 stops affecting the label.

Printed numbers to quote:
- reference accuracy 0.814 (daily sd 0.0079), positive rate 0.415, p99 latency 81 ms.
- Detection delay (days after start), |z|>3 / |z|>4:
  - missing values: missing x2 0 / 0; accuracy 8 / 13; nothing else.
  - sentinel bug: mean x2 0 / 0; positive rate 0 / 0; accuracy 7 / 7; missing x2 never; error rate 1 at |z|>3 (a false alarm; error rate is unaffected by the bug).
  - benign drift: mean x3 2 / 3; accuracy never.
  - slow dependency: p99 latency 0 / 0; at |z|>3 also mean x2 33 and accuracy 24 (false alarms, long after the 3-day incident).
  - relationship change: accuracy 7 / 7 only.
- Day 30 snapshots: missing values accuracy 0.783, positive rate 0.391, missing x2 0.400; sentinel bug accuracy 0.760, positive rate 0.303, mean x2 −0.409, missing x2 0.012; benign drift accuracy 0.826, mean x3 +0.38; slow dependency accuracy 0.809; relationship change accuracy 0.723, positive rate 0.401.
- False alarms on 365 clean days, 14 metrics: |z|>2: 0.82 a day, 207 of 365 days with at least one; |z|>3: 0.08 a day, 29 days; |z|>4: 0.00 a day, 0 days. Top metrics at |z|>3: mean x4 7, missing x3 4, accuracy 4, missing x4 3.

Interpretation for the writer: data-quality checks catch the null bug instantly but are blind to a sentinel value; distribution checks on the affected feature and the prediction positive rate catch the sentinel; the drift alarm on x3 is real but harmless (accuracy unaffected); latency catches only the service problem; the relationship change is invisible to every label-free signal and is seen exactly one label delay (7 days) later. Higher threshold: fewer false alarms (0.08 vs 0.82 a day) but slower detection of the moderate accuracy drop (13 vs 8 days). Observed false-alarm rates exceed the normal-theory 0.64 and 0.038 because bands are estimated from only 30 days and some metrics (counts, rates) are not normal — our explanation, not printed by the code.

## Exercises (with answers)

1. (Understanding) Why page on symptoms rather than causes? Answer: symptoms (user-visible latency, errors, wrong outputs) are what matter and are few; causes are many and one team's cause is another's symptom. Pages must be actionable and urgent; cause-oriented checks belong on dashboards to help debugging, except very definite, imminent causes (SRE "Tying These Principles Together").
2. (Hand calculation) A team monitors 50 features with two statistics each at |z|>3, assuming normal, independent metrics. Expected false alarms per day and chance of a quiet day? Answer: M = 100, α = 0.0027: 0.27 per day; P(no alarm) = 0.9973^100 ≈ 0.763, so about one day in four has at least one false alarm, roughly 99 false alarms a year. At |z|>2: 4.55 per day, P(quiet) = 0.9545^100 ≈ 0.0095.
3. (Boundary/counterexample) All input checks are green and the positive rate is stable; can the model still be failing? Answer: yes. If P(y|x) changes (relationship change in the toy), inputs and predictions look unchanged; only labels reveal the drop (accuracy 0.814 → 0.723, seen 7 days later). Sculley's prediction-bias check also needs observed labels.
4. (Transfer/method choice) A fraud model gets labels after 60 days (chargebacks). What to monitor and how to set alerts? Answer: page on service health; for quality, use leading proxies — data-quality checks per feature (missing, ranges, sentinel values), distribution checks on key features and on the score distribution and positive rate, model staleness (Breck Monitor 4); label a sample of recent traffic with human reviewers (Breck Monitor 7); track early partial labels; put distribution alarms on a dashboard or ticket queue rather than pages, and route only definite large deviations to a pager.
5. (Evidence judgment) A vendor dashboard shows a drift alert on 12 of 80 features this week. Should the on-call engineer roll back? Answer: not on that evidence alone. With 80 features many alerts are expected by chance (Shankar §5.1.2; multiple testing); check whether affected features matter to the model, whether predictions or proxy quality moved, and whether a pipeline change explains it; drift can be benign (toy: x3 drift, accuracy unchanged).

## Chinese terminology

| English | Chinese |
|---|---|
| monitoring | 监控 |
| model monitoring | 模型监控 |
| service health | 服务健康 |
| four golden signals | 四个黄金信号 |
| latency / traffic / errors / saturation | 延迟 / 流量 / 错误 / 饱和度 |
| tail latency, p99 | 尾延迟、p99 延迟 |
| white-box / black-box monitoring | 白盒监控 / 黑盒监控 |
| symptom / cause | 症状 / 原因 |
| data quality | 数据质量 |
| schema check | 模式检查 |
| missing value, imputation | 缺失值、填补 |
| sentinel value | 哨兵值 |
| input distribution / prediction distribution | 输入分布 / 预测分布 |
| label delay, feedback delay | 标签延迟、反馈延迟 |
| proxy metric | 代理指标 |
| prediction bias | 预测偏差 |
| training–serving skew | 训练–服务偏差 (as in ml-lifecycle zh) |
| staleness | 陈旧度 |
| alert, page, ticket | 告警、寻呼、工单 |
| alert fatigue | 告警疲劳 |
| false alarm / false positive | 误报 |
| threshold | 阈值 |
| dashboard | 仪表盘 |
| on-call | 值班 |
| service level objective (SLO) | 服务等级目标（SLO） |
| fallback model | 后备模型 |
| rollback | 回滚 |
| covariate shift | 协变量偏移 (as ml-lifecycle zh) |

## Pitfalls for the writer

- The SRE chapter is about distributed systems, not ML; do not claim it discusses models. Bigtable/Gmail are its examples.
- Shankar et al. is 18 interviews; frequencies ("most commonly discussed") are qualitative. "90% of alerts aren't immediate" is one participant's estimate.
- Breck/Sculley are Google-centric; Monitor tests are recommendations, not measured outcomes.
- The z-score band, the 14 metrics and all numbers in the toy are ours, synthetic, not from sources. The normal-theory false-alarm rates are our calculation.
- "Relationship change" is concept drift; name it, link `concept-drift` as inline code, do not teach it.
- The sentinel bug and missing-values bug are invented examples inspired by Shankar's soft errors (P6's corrupted imputation value; P18's missing JSON keys) — say they are illustrations.
- Do not repeat ml-lifecycle's retraining-cost toy.
