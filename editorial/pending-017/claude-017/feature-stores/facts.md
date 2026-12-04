# feature-stores — fact sheet (batch 017)

## Scope

**This article answers:** what a feature store is (a shared registry of feature definitions plus an offline store for history and an online store for low-latency serving); entities, feature views, feature services; point-in-time correct joins and why naive joins leak future information into training labels; TTL; event time vs created time (late corrections); materialisation from offline to online; feature freshness and staleness; push vs pull; batch vs near-real-time features; the Uber Michelangelo description (2017) and Feast (docs pinned at v0.66.0); limits (what a feature store does not do).

**Neighbouring topics (catalogue IDs):**
- `data-pipelines` (batch 017, unpublished): ingestion, validation, skew, backfills. Inline code.
- `ml-lifecycle`, `data-versioning`, `experiment-tracking`, `model-registry`, `training-pipelines`, `model-serving` (unpublished): inline code.
- `data-leakage`, `data-drift`, `ml-monitoring`, `roc-auc` (unpublished): inline code.
- Published and linkable: `sql-ai` (point-in-time features in SQLite; it owns the aliases "point-in-time join" and "时点连接"), `train-test-splits`, `model-evaluation`, `dataframes`, `logistic-regression`, `recommendation-systems`, `two-tower-models`, `gradient-boosting`, `vector-databases`, `git-reproducibility`, `online-learning`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `feast-docs-v0-66-0-scoped-017` | Feast documentation in the feast-dev/feast repository at tag v0.66.0 (commit 1d5be950cf718a674cb01eaf0fd0ad6f0a4c6335; release published 2026-08-21), raw Markdown files under `docs/`: `README.md` (what Feast is / is not), `getting-started/concepts/overview.md`, `concepts/point-in-time-joins.md` (whole file), `concepts/feature-view.md` (lines 1–120 and grep for TTL/validation), `concepts/feature-retrieval.md` (lines 1–60, 150–200), `concepts/data-ingestion.md` (lines 1–25, 86–103), `architecture/overview.md`, `architecture/push-vs-pull-model.md`, `architecture/write-patterns.md` (lines 1–67), `components/offline-store.md`, `components/online-store.md`. Images referenced in these pages were not viewed. Not read: reference docs, how-to guides, source code. |
| `uber-michelangelo-2017-scoped-017` | J. Hermann, M. Del Balso, "Meet Michelangelo: Uber's Machine Learning Platform", Uber Engineering blog, 5 Sep 2017. Read through the WebFetch tool (page converted to text and answered by a small model, so wording is paraphrased; no direct quotes are used): sections on the ML workflow, managing data (offline, online, shared feature store, DSL), and the UberEATS delivery-time use case. A direct fetch with curl was refused by the site (HTTP 406), so the page was not read in raw form. |
| `breck-data-validation-2019-scoped-017` | Shared with `data-pipelines` (see that row). For this topic: §4 training–serving skew incl. "time travel" (p. 6) and §6.2 feature-store migration case (p. 10). |
| `polyzotis-data-lifecycle-2018-scoped-017` | Shared with `data-pipelines`. For this topic: §3.2.2 label leakage into other features (p. 21); §5.1 check list for adding a feature, incl. availability at serving time (p. 24); §2.2 same preparation for serving data (pp. 19–20). |

Not read: Feast blog posts, Hopsworks/Tecton papers, Airbnb Zipline talks, later Michelangelo posts, Kaufman et al. on leakage.

## Key claims

1. Feast describes itself as an open-source feature store for defining, managing, validating and serving features for production ML; its two foundational components are an offline store (historical feature extraction for training) and an online store (low-latency serving). [Feast README]
2. Feast aims to make features consistently available for training and serving, to avoid data leakage via point-in-time correct feature sets so future feature values do not leak into training, and to decouple ML from data infrastructure. [Feast README]
3. Feast is not an ETL/ELT system, orchestrator, data warehouse or database; it does not fully solve dataset/label versioning, train/test splits, end-to-end lineage; it primarily addresses timestamped structured data. [Feast README]
4. Concepts: a project contains feature views; a feature view groups time-series features from one data source and usually relates to entities (join keys such as driver_id); features are registered as code in a version-controlled repository and stored in a registry; a feature service groups the features a model version needs. [Feast concepts/overview.md; feature-view.md; feature-retrieval.md]
5. Retrieval patterns: `get_historical_features` for training data and batch scoring; `get_online_features` for real-time prediction. [Feast concepts/overview.md; feature-retrieval.md]
6. Point-in-time join: feature values are time-series records; given an entity dataframe of (entity, timestamp) rows (with labels), Feast joins, for each row, the feature values as they were at that timestamp, scanning backward from the row's timestamp up to the TTL. TTL is relative to each row's timestamp, not to query time. [Feast point-in-time-joins.md]
7. In the doc's example, a row older than the earliest feature row gets no value, and a row 11 hours after the latest feature row falls outside the 2-hour TTL and also gets no value. [Feast point-in-time-joins.md]
8. By default the join constrains only the event timestamp; a created timestamp is used only to deduplicate rows with the same event timestamp, so a value backfilled or corrected after a row's timestamp can still be returned. `filter_by_created_timestamp=True` adds created_timestamp ≤ entity_timestamp, keeping backfilled values out of training and reproducing what the online store would have served (assuming created time reflects online availability). Not all offline stores support it. [Feast point-in-time-joins.md]
9. Offline stores build training datasets from time-series features and materialise features into the online store. [Feast components/offline-store.md]
10. Online store: values are loaded via materialisation; for each entity key only the latest feature values are stored, no history. [Feast components/online-store.md]
11. `materialize_incremental` fetches the latest values for all entities in the batch source and ingests them into the online store; it is typically scheduled (e.g. from Airflow). Batch ingestion is only needed for real-time models. [Feast concepts/data-ingestion.md]
12. Feast uses a push model: producers push values into the online store, keeping reads low-latency; strong consistency is not guaranteed out of the box. A pull model would call producers at request time, adding latency at least as long as the slowest call. [Feast architecture/push-vs-pull-model.md; README]
13. Asynchronous writes can leave online data stale; acceptable when freshness is not critical, but for high-stakes decisions (e.g. loan amounts) synchronous writes are advised. [Feast architecture/write-patterns.md]
14. Precomputing features so that serving is a lightweight database lookup is the recommended path for low latency. [Feast architecture/overview.md]
15. Michelangelo (Uber, 2017): a centralized Feature Store where teams create, manage and share canonical features; shared features need metadata (owner, description, SLA); models reference features by canonical name and the platform handles joins for training, batch and online prediction. About 10,000 features at the time. [Michelangelo, "Shared feature store"]
16. Offline: data in an HDFS data lake; scheduled Spark and Hive SQL jobs compute features. Online models cannot read HDFS, so features are precomputed and stored in Cassandra. [Michelangelo, "Offline", "Online"]
17. Batch precompute: features bulk-loaded from HDFS into Cassandra regularly, suitable for features updated every few hours or daily; the same data and batch pipeline serve training and serving. Example: a restaurant's average meal preparation time over the last seven days. [Michelangelo, "Online"]
18. Near-real-time compute: metrics to Kafka, aggregated by Samza streaming jobs, written to Cassandra and logged to HDFS for training; a backfill tool generates training data from historical logs. Example: average meal preparation time over the last hour. [Michelangelo, "Online"]
19. A Scala-subset DSL selects and transforms features; the same expressions run at training and prediction time. [Michelangelo, "Domain specific language"]
20. UberEATS delivery-time model used gradient-boosted trees with request features, batch features (7-day prep time) and near-real-time features (1-hour prep time). [Michelangelo, use case]
21. Breck et al.'s "time travel": a feature such as an ad's click count, computed for training by querying a database later, includes clicks that happened after serving, so training values exceed serving values. [Breck §4, p. 6]
22. Two Google teams used data validation (schema checks and drift detection on old vs new storage) to migrate features to new feature stores. [Breck §6.2, p. 10]
23. Leakage: a label must not leak into another feature; a model trained on it makes unrealistically accurate predictions but generalises poorly. [Polyzotis §3.2.2, p. 21]
24. Before adding a feature to a production pipeline, check that it is available at serving time, allowed, and worth the cost. [Polyzotis §5.1, p. 24]

## Equations

$$x(e,t)=v\big(e,\tau^\ast\big),\qquad \tau^\ast=\max\big\{\tau:\ \tau\le t,\ t-\tau\le \mathrm{TTL}\big\}$$

Symbols: e entity, t the row's timestamp (prediction time), τ the event timestamps of stored values for e, v(e, τ) the value recorded at τ. If no τ qualifies the feature is missing. (Formalisation of the Feast description.)

$$s(t)=t-k\left\lfloor t/k\right\rfloor$$

Symbols: k the refresh (materialisation) interval, t in whole days; s(t) the staleness (age) of the value the online store serves at time t when it is refreshed at multiples of k and features change daily. (Our model of a periodic refresh.)

## Worked example (example.py, numpy only, about 0.1 s)

Synthetic: 3,000 customers, 240 days; daily engagement score ~ N(base, 0.6²), base ~ N(5, 1); half the customers churn at a random day in [30, 240); score declines by up to 3 over the 21 days before churn; after churn the score is written as 0. Entity rows: 4 random prediction days per customer in [28, 226), kept only if the customer is still active; label = churn within the next 14 days. Features: latest score and its 7-day change. Train on rows with day < 150, test on day ≥ 150. Logistic regression.

Printed numbers:
- entity rows 9,349; positive rate 0.039.
- rows whose naive feature is the post-churn 0: 3,281 (100.0% of positives, 32.4% of negatives).
- Naive join (latest value per customer, i.e. what the online store holds): offline test AUC 0.926; live (point-in-time features) AUC 0.747.
- Point-in-time join: offline test AUC 0.906; live AUC 0.906 (identical by construction: training and serving see the same as-of values when the online store is fresh).
- Freshness (PIT model, refresh every k days): k=1 staleness 0.0 days AUC 0.906; k=3 1.0, 0.866; k=7 3.0, 0.828; k=14 6.6, 0.752; k=28 14.5, 0.647.
- TTL with k=14 refresh: TTL 7 days → 44.9% of test lookups return no value; TTL 14 → 0.0%.
- Readings: naive offline AUC overstates live AUC by 0.179; the naive model is also worse live (0.747 vs 0.906). Staleness of a week costs most of the gain from the 21-day decline signal.

## Exercises (with answers)

1. (Understanding) Why can't you build training data by reading the online store? — It keeps only the latest value per entity (Feast online-store doc). Joining those to old label rows gives every row today's value, including information from after the label time: the naive join in the example (offline AUC 0.926 vs live 0.747).
2. (Hand calculation) Feature rows for driver 7: 09:00 → 3, 10:00 → 5, 13:00 → 8. TTL 2 hours. Entity rows at 08:30, 10:30, 12:30, 16:00. What does a point-in-time join return? — 08:30: none (before first value). 10:30: 5 (latest ≤ 10:30 is 10:00, age 0.5 h). 12:30: latest ≤ 12:30 is 10:00, age 2.5 h > TTL → none. 16:00: latest is 13:00, age 3 h > TTL → none. A naive "latest" join would give 8 to all four.
3. (Boundary) A fraud team corrects yesterday's feature values today, overwriting with the same event timestamp but a new created timestamp. Does a point-in-time join on event time keep training honest? — Not by default: Feast's join filters only on event time and uses created time to pick the newest version, so the correction (unknown at prediction time) leaks into training. Filter on created_timestamp ≤ row timestamp (Feast's `filter_by_created_timestamp`) when the created time reflects when serving could see the value.
4. (Transfer/method choice) A feature "average prep time last hour" matters, but the online store is refreshed by a daily batch job. What do you do? — The daily refresh makes it up to a day stale (example: AUC falls with staleness). Compute it in a near-real-time path (stream aggregation pushed to the online store and logged for training, like Michelangelo's Kafka/Samza path), or drop it and use a daily feature that matches the refresh; set a TTL so stale values become missing rather than silently old.
5. (Evidence judgment) A vendor says its feature store "eliminates training–serving skew". What should you check? — Whether the same definition computes offline and online values (shared code or DSL), whether training uses point-in-time joins on the right timestamps, how fresh online values are relative to what training assumed, and whether serving logs are compared against offline values. Feast itself says it does not fully solve lineage, dataset versioning or data quality.

## Chinese terminology

| English | 中文 |
|---|---|
| feature store | 特征存储 |
| feature definition / registry | 特征定义 / 注册表 |
| offline store / online store | 离线存储 / 在线存储 |
| entity / join key | 实体 / 连接键 |
| feature view / feature service | 特征视图 / 特征服务 |
| entity dataframe | 实体数据表 |
| point-in-time join | 时点连接（与 `sql-ai` 一致） |
| point-in-time correct | 时点正确 |
| label leakage | 标签泄漏 |
| event timestamp / created timestamp | 事件时间戳 / 创建时间戳 |
| TTL (time to live) | 存活时间（TTL） |
| materialisation | 物化 |
| freshness / staleness | 新鲜度 / 陈旧度 |
| push model / pull model | 推送模式 / 拉取模式 |
| near-real-time features | 近实时特征 |
| backfill | 回填 |
| training–serving skew | 训练–服务偏差 |
| AUC | AUC |

## Pitfalls for the writer

- Michelangelo was read via a summarising fetch tool; paraphrase only, no quotes; numbers (about 10,000 features) as reported in 2017.
- Feast claims are as of v0.66.0 docs; features (e.g. `filter_by_created_timestamp`) may not exist in older versions; say "in the docs read here".
- "Feature store" is not defined by one standard; describe Feast and Michelangelo as two designs.
- The PIT offline = live equality in the example is by construction (fresh store, same code); it shows the offline estimate is honest, not that real systems achieve it automatically.
- AUC numbers are from one synthetic seed with ~ 0.04 positive rate; small differences (e.g. k=14 vs naive live) are not meaningful.
- Do not use the aliases "point-in-time join"/"时点连接" in data.json (owned by `sql-ai`).
