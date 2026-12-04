# data-pipelines — fact sheet (batch 017)

## Scope

**This article answers:** what an ML data pipeline does (ingest raw data, validate it, transform it into features, deliver it to training and to serving); batch versus streaming/near-real-time paths; schemas and data validation (single-batch checks, inter-batch checks, model unit tests), following Breck et al. (2019) and Polyzotis et al. (2018); training–serving skew (feature skew incl. "time travel", distribution skew, scoring/serving skew); why ML pipelines fail silently; idempotent reruns and backfills; lineage/provenance; the "pipeline jungle" anti-pattern and data dependencies (Sculley et al. 2015).

**Neighbouring topics (catalogue IDs):**
- `ml-lifecycle` (batch 017, in progress, unpublished): the whole lifecycle; here only data. Inline code.
- `feature-stores` (batch 017, unpublished): shared feature definitions, offline/online stores, point-in-time joins. Inline code.
- `data-versioning`, `experiment-tracking`, `model-registry`, `training-pipelines` (unpublished, later in batch 017): inline code.
- `data-leakage`, `data-drift`, `concept-drift`, `ml-monitoring`, `ml-testing`, `dataset-documentation`, `data-labeling` (unpublished): inline code.
- Published and linkable: `train-test-splits`, `model-evaluation`, `dataframes`, `data-formats`, `data-deduplication`, `sql-ai`, `git-reproducibility`, `domain-adaptation`, `sampling-bias`, `online-learning`, `logistic-regression`, `testing-numerical-code`, `debugging-models`, `kl-divergence`, `hypothesis-testing`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `breck-data-validation-2019-scoped-017` | E. Breck, N. Polyzotis, S. Roy, S. E. Whang, M. Zinkevich, "Data Validation for Machine Learning", Proceedings of the 2nd SysML Conference (now MLSys), Palo Alto, 2019 (stated on PDF p. 1). PDF from proceedings.mlsys.org, 14 pp., pdftotext. Read pp. 1–10 in full (abstract, §1 incl. Example 1.1, §2, §3 incl. Figs. 2–4 and schema life cycle, §4 training–serving skew and distribution distance incl. Fig. 5, §5 model unit testing, §6.1 incl. Fig. 6 and Table 1, §6.2 case studies, §7 related work) and appendix A start (p. 13, Fig. 7, feature type/presence/domain/life cycle). Not read: appendix B (Dirichlet-prior estimation), remainder of appendix A, references beyond scanning. |
| `polyzotis-data-lifecycle-2018-scoped-017` | N. Polyzotis, S. Roy, S. E. Whang, M. Zinkevich, "Data Lifecycle Challenges in Production Machine Learning: A Survey", SIGMOD Record 47(2), June 2018, pp. 17–28 (extends their SIGMOD 2017 tutorial, per p. 17 footnote). pdftotext. Read pp. 17–25: §1, §2 (personas, data lifecycle, Prepare/Validate/Clean/Serve incl. backfilling), §3 (sanity checks, feature-based analysis incl. training–serving skew, data lifecycle analysis incl. leakage and coarse/fine-grained provenance), §4 (validation and cleaning, alert trade-offs, alert categories), §5 opening and §5.1–5.3, §6 lessons, §7 conclusion. Not read: pp. 26–28 references. |
| `sculley-hidden-debt-2015-scoped-017` | D. Sculley et al., "Hidden Technical Debt in Machine Learning Systems", NIPS 2015 (pp. 2503–2511 per the reference list in Breck et al.). Proceedings PDF (papers.nips.cc), 9 pp., pdftotext. Read pp. 1–8 (§§1–8). Not read: §9 conclusions and references (p. 9). |
| `airflow-best-practices-2-10-5-scoped-017` | Apache Airflow documentation, "Best Practices", file `docs/apache-airflow/best-practices.rst` at git tag 2.10.5 (tag object points at commit b93c3db6b1641b0840bd15ac7d05bc58ff2cccbf, committed 2025-02-03). Read lines 30–65: "Writing a DAG" / "Creating a task" (tasks like database transactions; same outcome on every re-run; UPSERT instead of INSERT; read and write a specific partition; never `now()` for critical computation). Not read: the rest of the 1,111-line file. |

Not read (cite only as reported, or not at all): Baylor et al. 2017 TFX (KDD), Polyzotis et al. 2017 SIGMOD tutorial, Schelter et al. 2018 (Amazon data quality), Hynes et al. 2017 data linter, Goods, ProvDB, Zinkevich "Rules of ML", Breck et al. 2017 ML test score.

## Key claims

1. Breck et al. present a data validation system deployed as part of TFX, Google's end-to-end ML platform; hundreds of product teams use it to validate several petabytes of data per day (trillions of examples). [Breck abstract, p. 1; §1, p. 2]
2. Data errors can nullify gains in training algorithms; feedback loops (serving logs become training data) can amplify small errors, so errors should be caught early. [Breck abstract, §1, p. 1]
3. Example 1.1: a refactoring in the serving stack pins an integer feature to −1 for a slice of serving data (a failed RPC returns an error value); the model keeps predicting with lower accuracy; the logged serving data becomes next day's training data, and −1 is a valid int, so nothing looks wrong to the training code. [Breck §1, pp. 1–2]
4. ML pipelines often receive data in raw formats (tf.Example, CSV) that strip semantics; a very common source of data errors is bugs in code, producing structured errors (e.g. all rows in a slice get −1). [Breck §1, p. 2]
5. Relying on model-quality checks as a failsafe is weak: ML is resilient to noisy data, so errors on slices may cause only a small aggregate drop that is easily missed. [Breck §1, p. 2]
6. Alerts must be high-precision and actionable; on-call engineers ignore spammy or non-actionable alerts. [Breck §1, p. 2; Polyzotis §2.2, p. 20 and §4.1, p. 22]
7. Pipelines run continuously: each new batch (e.g. a day of data, not a mini-batch) triggers a new run of validation. [Breck §2, p. 3]
8. Three kinds of validation: single-batch (anomalies in one batch), inter-batch (training vs serving, or successive batches), and model testing (assumptions in training code not reflected in the data, e.g. taking a log of a feature that can be negative). [Breck §2, p. 4]
9. The schema codifies expectations per feature: type, presence (fraction of examples that have it), valency (number of values), domain; e.g. "age" 150 is an error in years but valid in days. Presence constraints catch features silently dropped by failed RPCs; domain constraints catch representation changes such as lower-cased country codes. [Breck §3, Fig. 2, pp. 4–5]
10. In ML pipelines "the data comes first": the system infers an initial schema from data, suggests updates (e.g. add a new value to a domain), and users review and commit the schema to version control like source code. [Breck §1, p. 3; §3 schema life cycle, p. 5]
11. Training–serving skew types: feature skew (a feature takes different values at training and serving, e.g. a feature added to one code path only; "time travel", where training data queries a non-static source later and sees clicks that happened after serving); distribution skew (e.g. flawed sampling of serving data into training data); scoring/serving skew (only served items get labels, a feedback loop). The most common cause is different code paths for offline training-data generation and online serving. [Breck §4, p. 6]
12. Detection: serving infrastructure logs a sample of serving data; feature skew is found by a key-join of training and serving batches followed by feature-wise comparison; distribution skew by a distance between distributions. [Breck §4, p. 6]
13. Chi-square tests are too sensitive at ML scale: replacing 10,000 of 100 million N(0,1) points by N(0,2) samples (0.01%) made the test reject at the 1% level in 7 of 10 trials. [Breck §4, Fig. 5, p. 7]
14. They use d∞(p, q) = max_i |p_i − q_i|: the largest change in probability of any value; easy to threshold ("allow changes up to 1% per value") and it names a culprit value (e.g. −1 from a failing backend). [Breck §4, p. 7]
15. Model unit tests: fuzz testing with synthetic data generated from the schema exposes training-code assumptions; >70% of pipelines defined at least one such test, run >80K times in a month, 6% of runs failing. [Breck §5, pp. 7–8; §6.1, p. 9]
16. Over >700 pipelines most schemas were edited, typically up to five times; in a 30-day window the most common anomalies were new feature columns (fired in 10% of pipelines), out-of-domain categorical values (6%) and missing feature columns (6%); most fired anomalies were fixed. [Breck §6.1, Fig. 6, Table 1, pp. 8–9]
17. Case studies: Google Play found features always missing in serving logs but present in training; removing this skew raised app install rate on the main landing page by 2% in an online A/B experiment. A video team found silently dropped features in two days where similar issues had taken months. Two teams used validation to migrate features to a new feature store. [Breck §6.2, pp. 9–10]
18. Polyzotis et al. describe the lifecycle: raw input data from databases, key-value stores and logs; Prepare turns it into features; Validate; Clean; Train/Evaluate; Serve; serving data is logged and fed back as training data. The same preparation must be applied to serving data. [Polyzotis §2.2, Figs. 1–2, pp. 18–20]
19. Backfilling: reflecting a data fix in all the input data so far. [Polyzotis §2.2 "Clean", p. 20; §2.1, p. 18]
20. Serving input typically arrives one example at a time under stringent latency constraints. [Polyzotis §2.2 "Serve", p. 20]
21. Sanity checks: ranges (latitude within [−90, 90]), expected categorical domain, presence (country code in 70% of examples), number of values (one age per person). [Polyzotis §3.1, p. 20]
22. Validation examples: "US" becoming "us" looks like a new country; a unit change (age from days to hours) or a disappearing feature; training usually does not crash but accuracy drops. [Polyzotis §4, p. 22]
23. Lifecycle/provenance analysis: identify feature dependencies, e.g. a label must not leak into another feature; coarse-grained tracking (dataset-level, e.g. Goods) vs fine-grained (feature-level, e.g. ProvDB, tightly coupled to a system). [Polyzotis §3.2.2, p. 21]
24. With large data, statistically significant changes may appear on every field, so chi-square tests alone are a poor alert. [Polyzotis §4.2, p. 23]
25. Sculley et al.: data dependencies cost more than code dependencies and are harder to detect; unstable inputs (owned by other teams or produced by other models) can change silently; versioned copies of signals help but bring staleness and maintenance costs. [Sculley §3, p. 3]
26. Only a small fraction of real ML systems is ML code (Fig. 1); pipeline jungles of scrapes, joins and sampling steps with intermediate files appear in data preparation and are costly to test and recover. [Sculley §5, pp. 4–5]
27. Configuration debt example: features logged incorrectly for some dates, unavailable before a date, computed differently before and after a logging change. [Sculley §6, p. 6]
28. Monitoring: upstream producers should be monitored and meet service-level objectives; data testing debt: input data should be tested like code. [Sculley §7, p. 7; §8, p. 7]
29. Airflow docs: treat a task like a database transaction (no incomplete results); since tasks can be retried, they should produce the same outcome on every re-run: use UPSERT not INSERT, read and write a specific partition rather than the latest data, and do not use `now()` in critical computation. [Airflow best-practices.rst at 2.10.5, "Creating a task"]

## Equations

$$d_\infty(p,q)=\max_{i\in S}\,\lvert p_i-q_i\rvert$$

Symbols: S is the set of values (or buckets) of a feature; p_i, q_i the share of value i in the two batches (e.g. training vs serving).

$$\operatorname{run}_d\big(\operatorname{run}_d(\mathcal{T})\big)=\operatorname{run}_d(\mathcal{T})$$

Symbols: 𝒯 is the output table; run_d recomputes partition d from fixed inputs and overwrites it. Idempotence means running twice leaves the same table as running once. (Our formalisation of the Airflow guidance, not a formula from the sources.)

## Worked example (example.py, numpy + stdlib, about 0.1 s)

Part 1 (schema validation; trip records as dicts; schema: trip_km float in [0, 200], city in {A, B, C}, fare float in [0, 500], all presence 1.0):
- day 1: 0 anomalies.
- day 2 (upstream switched km to metres): 1 anomaly — trip_km out of range in 99.8% of rows, median 6590.7.
- day 3: 3 anomalies — new column 'promo'; city out-of-domain values ['a','b','c'] in 10.0% of rows; missing column 'fare'.

Part 2 (training–serving skew; 20,000 synthetic trips; P(late) = σ(0.4(km − 10)); logistic regression trained on first 10,000):
- weights: km 0.392, intercept −3.923.
- test accuracy with offline features 0.817; with served features (25% of lookups return −1) 0.773.
- on the affected slice: 0.816 offline vs 0.643 served.
- key-join: 25.1% of keys differ.
- d∞ training vs served: 0.251 in bucket '<0'; healthy serving sample: 0.005 (bucket '0-5').

Part 3 (reruns, backfills, lineage; 5 daily partitions, 473 raw trips):
- append-only writer after one retry of day 3: 575 trips in table vs 473 raw.
- partition-overwrite writer after the same retry: 473.
- backfill with v2 (drops cancelled trips): 432 trips (41 cancelled removed); lineage per partition records input hash, code version and output hash (printed); re-running the backfill reproduces every output hash: True.

## Exercises (with answers)

1. (Understanding) Why can a model trained on corrupted data keep running instead of failing, and why does that make validation necessary? — Training code accepts any value of the right type (−1 is a valid int; metres are valid floats). ML is robust to noise, so accuracy drops a little, often only on a slice, while aggregate metrics look fine (Breck §1; Polyzotis §4). Only explicit data checks reveal it.
2. (Hand calculation) Training shares of a categorical feature: A 0.50, B 0.30, C 0.20. Serving shares: A 0.40, B 0.30, C 0.20, "−1" 0.10. Compute d∞ and the culprit; with a threshold of 0.05, does it alert? — Differences: A 0.10, B 0, C 0, −1 0.10 (training share 0). d∞ = 0.10; tie between A and −1 (the drop in A is caused by −1 taking its share). It alerts (0.10 > 0.05), and the culprit value −1 points at a failing lookup.
3. (Boundary) A chi-square test on 100 million rows rejects "same distribution" every day. Does that mean the data is broken? — No. With huge samples tiny, harmless differences are significant (Breck Fig. 5: 0.01% replaced, rejection in 7 of 10 trials; Polyzotis §4.2). Use an interpretable distance with a threshold the team chooses, such as d∞.
4. (Transfer/method choice) A daily job appends yesterday's aggregates to a table and is sometimes retried after timeouts. It also reads "the latest available" upstream table. What two changes make reruns and backfills safe? — Overwrite (or upsert) the partition for the run's own date instead of appending, and read the input partition for that date rather than the latest data, so a rerun or backfill gives the same output (Airflow best practices). Record input version and code version (lineage) so you know which outputs a fix must recompute.
5. (Evidence judgment) A team reports their new pipeline "has no training–serving skew" because offline validation accuracy matches last month's. Is that evidence enough? — No. Offline accuracy uses offline features on both sides. Skew is visible only by comparing logged serving features with offline recomputation for the same keys, and serving distributions with training ones (Breck §4); the Play case was found that way.

## Chinese terminology

| English | 中文 |
|---|---|
| data pipeline | 数据流水线 |
| ingestion | 数据摄取 |
| batch / streaming (near-real-time) | 批处理 / 流式（近实时） |
| schema | 模式（schema） |
| data validation | 数据校验 |
| anomaly / alert | 异常 / 告警 |
| presence / domain / valency | 出现率 / 取值域 / 值个数 |
| training–serving skew | 训练–服务偏差 |
| feature skew / distribution skew | 特征偏差 / 分布偏差 |
| time travel | 时间穿越 |
| key-join | 按键连接 |
| model unit test / fuzz testing | 模型单元测试 / 模糊测试 |
| idempotent | 幂等 |
| backfill | 回填 |
| partition | 分区 |
| lineage / provenance | 血缘 / 来源追踪 |
| pipeline jungle | 流水线丛林 |
| technical debt | 技术债 |
| data dependency | 数据依赖 |
| service-level objective | 服务等级目标 |
| upstream producer | 上游生产者 |

## Pitfalls for the writer

- TFX paper (Baylor et al. 2017) was not read; mention TFX only as Breck et al. describe it.
- Breck's production numbers (700 pipelines, Table 1 percentages, 2% install rate) are Google's reports, not general rates.
- The chi-square experiment is Breck's; our example does not reproduce it.
- "Backfill" as defined by Polyzotis: apply a fix to all input data so far; Breck mentions backfilling old batches after a semantic change. Do not attribute "idempotence" to Breck/Polyzotis; it comes from the Airflow docs.
- The idempotence equation is our formalisation.
- Example numbers are synthetic; the served-accuracy drop depends on the 25% failure rate we chose.
- Do not claim d∞ is the only or best distance; Breck use it for interpretability, and also mention a Dirichlet-prior estimation method (appendix B, not read).
