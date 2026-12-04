# training-pipelines — fact sheet (batch 017)

## Scope

**This article answers:** what a training pipeline is (an automated, repeatable workflow that turns data and code into a validated model); how its steps form a directed acyclic graph (ingest → validate data → transform → train → evaluate → compare with the production baseline → push); how caching lets a rerun skip steps whose inputs did not change, and which steps rerun after a data change versus a code change; what continuous training means and which triggers start a run (Google Cloud's MLOps page); how TFX organised these components at Google (Baylor et al., KDD 2017: data validation, transformation exported with the model, warm-starting, model validation against a baseline, user attitudes to validation); how Kubeflow Pipelines expresses components, pipelines, runs, triggers and caching (docs at a pinned commit); and which tests the ML Test Score asks of a pipeline (reproducible training, integration test, validation before serving). A toy DAG runner with content-hash caching shows six runs.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-lifecycle` (stages, MLOps levels, retraining policy cost trade-off), `data-pipelines` (data validation, training–serving skew, backfills and lineage of data), `feature-stores`, `git-reproducibility`, `random-seeds`, `hyperparameter-search`, `model-evaluation`, `train-test-splits`, `early-stopping` (not needed), `transfer-learning` (warm-starting is related).
- Unpublished, inline code: `model-registry` (sibling: where pushed versions are recorded and promoted), `experiment-tracking`, `data-versioning`, `ml-ci-cd` (CI/CD of the pipeline code itself), `ml-testing`, `ml-monitoring`, `data-drift`, `concept-drift`, `canary-shadow`, `model-serving`, `ml-containers`, `distributed-training`, `checkpoint-recovery`, `data-leakage`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `baylor-tfx-kdd-2017-scoped-017` (new) | D. Baylor, E. Breck, H.-T. Cheng, N. Fiedel, C. Y. Foo, Z. Haque, S. Haykal, M. Ispir, V. Jain, L. Koc, C. Y. Koo, L. Lew, C. Mewald, A. N. Modi, N. Polyzotis, S. Ramesh, S. Roy, S. E. Whang, M. Wicke, J. Wilkiewicz, X. Zhang, M. Zinkevich, "TFX: A TensorFlow-Based Production-Scale Machine Learning Platform", KDD 2017 Applied Data Science, pp. 1387–1395, DOI 10.1145/3097983.3098021. Google-hosted 9-page PDF, pdftotext. Read pp. 1387–1394 in full: abstract, §1, §2.1–2.2, §3.1–3.3 with Fig. 2 caption, §4.1–4.2, §5.1–5.5, §6.1–6.2, §7, §8. Fig. 1's box labels are garbled in the text layer (only the caption was read); references on p. 1395 only spot-checked. |
| `kubeflow-pipelines-docs-2026-09-scoped-017` (new) | Kubeflow Pipelines documentation source in kubeflow/website at commit 4eeb2ddf4a7179860454e252cf40176264916894 (2026-09-02, the last commit before the cutoff), under `content/en/docs/components/pipelines/`. Read in full: `overview.md` (45 lines), `concepts/pipeline.md` (132), `concepts/component.md` (179), `concepts/graph.md` (29), `concepts/step.md` (18), `concepts/run.md` (31), `concepts/run-trigger.md` (21), `user-guides/core-functions/caching.md` (99; last changed 2024-11-19), `user-guides/components/compose-components-into-pipelines.md` (215). Not read: control-flow, artifacts, IR YAML, installation, legacy-v1 pages (incl. the v1 caching page), the KFP SDK reference and source code. KFP was not run. |
| `google-cloud-mlops-ct-scoped-017` (reused, row identical to src/data/sources.ts) | Google Cloud Architecture Center page, "Last reviewed 2024-08-28 UTC", fetched 2026-12-03 and read in full as HTML text. Used here: DevOps vs MLOps (CD delivers a training pipeline; CT unique to ML), level 0 (manual), level 1 characteristics (orchestrated steps, CT in production, experimental-operational symmetry, modular containerised components, pipeline deployment), data and model validation, metadata management (artifact pointers let a failed pipeline resume from the most recent step), triggers, challenges, level 2 (stages, CI tests, CD list). Figures not viewed. |
| `breck-ml-test-score-2017-scoped-017` (reused, row identical) | Google-hosted PDF (10 pp., created 15 Dec 2017), pdftotext. Re-read for this topic: §I (training as compilation from code and data); §IV Infra 1 (reproducible training; sources of nondeterminism), Infra 2 (unit-test model specs, e.g. one gradient step on random data; restore from checkpoint), Infra 3 (full pipeline integration test), Infra 4 (automated bless/veto before serving); §III Model 4 (staleness and age-versus-quality curve) and Model 5 (simple baseline). Not re-read: §II, §V–VIII. |

Not read (do not cite): TFX open-source documentation, Apache Beam/Airflow docs (Airflow is a data-pipelines source not read by me), Vertex AI Pipelines docs, Sculley 2015 (not re-read for this topic), Zinkevich's Rules of ML (cited by TFX as [24]).

## Key claims

1. Baylor et al. say orchestration of learner, data and model analysis and serving is often done ad hoc with glue code and custom scripts by individual teams, leading to duplicated effort and fragile systems with high technical debt. [TFX abstract, p. 1387]
2. They report that integrating the components into one platform (TFX) let them standardise components, simplify configuration, and reduce time to production from the order of months to weeks (their own report). [TFX abstract]
3. Platform challenges listed: one platform for many learning tasks; continuous training and serving over evolving data (e.g. a moving window over the latest n days of a log stream); human-in-the-loop interfaces; production-level reliability and scalability. [TFX §1, p. 1387]
4. Most ML pipelines are set up as workflows or dependency graphs that execute operations in a defined sequence; training over new data re-executes the same workflow; TFX supports continuation strategies combining data visitation (static or a rolling range of directories) and warm-starting. [TFX §2.2, p. 1388]
5. Model validation must be coupled with data validation to stop bad but validated models: training data that accidentally includes the label gives a good-looking model that passes validation but fails in production where the label is absent. [TFX §2.2, p. 1388]
6. Integrating analysis, transformation and training guarantees the same transformations at training and serving, preventing one form of training–serving skew; TFX exports data transformations as part of the trained model. [TFX §2.2, p. 1389; §3.2, p. 1390]
7. TFX data validation checks datasets against a versioned schema (features present, types, presence, valency, domains), reports anomalies with suggested fixes, and treats data errors like code bugs that can be filed and tracked; the authors note users switch off data checks that raise many hard-to-understand alerts. [TFX §3, §3.3, pp. 1389–1391]
8. Warm-starting initialises a subset of parameters (e.g. embeddings of sparse features) from the previous model version, offsetting the trade-off between model quality and freshness when training sets have O(100B) examples and training takes hours or days. [TFX §4.1, p. 1391]
9. Users find it easier to first train a simple model and then experiment; a tuner can optimise hyperparameters. [TFX §4.2, p. 1392]
10. Evaluation (human-facing) uses offline proxy metrics on held-out data to decide whether to start an A/B test; validation (machine-facing) checks that a continuously updated model is safe to serve (canary) and compares prediction quality against a fixed threshold and against a baseline such as the current production model; failing models are not pushed and teams are alerted. [TFX §5.2–5.3, p. 1392]
11. Validation in continuous training faces a tension: too conservative and users tire of alerts; too loose and unexpected changes slip through. Most bugs they saw caused dramatic changes catchable with loose thresholds, with a stated selection bias. [TFX §5.3, p. 1393]
12. Metrics on slices (e.g. Country = US) help avoid serving models that trade small-slice quality for overall quality. [TFX §5.4, p. 1393]
13. No product team asked for validation when it was first built, and few activated it; after a real production issue that validation could have prevented, teams became eager, and the authors planned to enable validation by default. [TFX §5.5, p. 1393]
14. Google Play case: the ranking model is trained continuously as fresh data arrive (typical training set hundreds of billions of examples; new models daily); data validation found features always missing from serving logs but present in training, and removing this skew improved the app install rate on the main landing page by 2% in an A/B test; model validation against the production model prevented pushing partially trained models after system failures; warm-starting let Play push fresh high-quality models frequently. [TFX §7, pp. 1394]
15. Kubeflow Pipelines (KFP) is a platform for building and deploying portable, scalable ML workflows using containers on Kubernetes; users author components and pipelines in the Python SDK, compile them to an intermediate representation (IR) YAML, and submit them to a KFP-conformant backend (open-source KFP or Vertex AI Pipelines). [KFP overview.md]
16. A pipeline composes components into a computational directed acyclic graph (DAG); each component execution corresponds to a single container execution that may create ML artifacts. [KFP overview.md]
17. Tasks that exchange data run in dependency order; tasks without data exchange run in parallel by default; `.after()` imposes order without data exchange. [KFP compose page l. 85–96; pipeline.md l. 97]
18. The pipeline function is compiled, not executed: calling it does not run the steps. [KFP pipeline.md l. 99]
19. A component packages code, dependencies, a base image and an input/output specification; components cannot share in-memory data, so they pass small values as parameters and large data (datasets, models) as artifacts. [KFP component.md]
20. A step is one execution of a component; components may execute several times in loops or conditionally. [KFP step.md]
21. A run is a single execution of a pipeline; runs form an immutable log and are designed to be self-contained for reproducibility. A recurring run repeats a pipeline with fixed parameters on a run trigger, optionally limiting concurrent runs. [KFP run.md]
22. Run triggers are periodic (interval-based) or cron. [KFP run-trigger.md]
23. KFP caching reuses a component's outputs when it is executed again with the same inputs and parameters and the output is still available; caching is on by default; it can be disabled per task (`set_caching_options(False)`), overridden for a whole run at submission, or disabled by default at compile time with a flag or environment variable. [KFP caching.md l. 13–77]
24. Google Cloud's level 1 automates the pipeline to perform continuous training (CT) on fresh data with live triggers; the same pipeline runs in experimentation and production (experimental-operational symmetry); components should be modular and ideally containerised; what is deployed is the whole training pipeline, not just a model. [GCP level 1 characteristics]
25. In level 1, data validation runs before training: schema skews stop the pipeline for investigation; value skews (significant statistical change) trigger retraining; model validation compares the new model with the current one, checks segments and serving compatibility before promotion. [GCP data and model validation]
26. The ML metadata store records pipeline and component versions, start/end times, executor, parameters, pointers to artifacts (letting a failed pipeline resume from the most recent step without re-executing completed steps), a pointer to the previous model, and evaluation metrics. [GCP metadata management]
27. Triggers: on demand, on a schedule, on availability of new training data, on model performance degradation, on significant changes in data distributions; frequency also depends on how fast patterns change and on retraining cost. [GCP ML pipeline triggers]
28. Level 2 adds CI/CD for the pipeline itself: CI tests include unit tests of feature logic and model methods, training convergence, no NaN values, expected artifacts per component and integration between components; CD includes compatibility checks, prediction-service tests, load tests, data validation, performance targets, and deployment that is automated to test, semi-automated to pre-production and manual to production. [GCP level 2 CI and CD]
29. Breck Infra 1: training twice on the same data should ideally give identical models; nondeterminism comes from random seeds, initialisation order and multithreaded/distributed data ordering. Infra 3: a regularly run automated integration test should exercise the full pipeline (data, features, training, verification, deployment). [Breck §IV, pp. 4–5]
30. Breck Infra 2 suggests unit tests such as training one gradient step on random input and restoring from a checkpoint after a mid-training crash; Model 4 suggests measuring an age-versus-quality curve to know tolerable staleness. [Breck §IV Infra 2, p. 4; §III Model 4, p. 3]

## Equations

Symbols: step s with code version code_s, parameters params_s and parent step parent(s); H a cryptographic hash (SHA-256 in the example); c_s the compute cost of step s; θ quality floor; ε required gain; b the production (baseline) model; μ, σ the training-split mean and standard deviation.

$$k_s=H\big(s,\ \mathrm{code}_s,\ \mathrm{params}_s,\ k_{\mathrm{parent}(s)}\big),\qquad k_{\mathrm{ingest}}=H\big(\mathrm{ingest},\ \mathrm{code},\ \mathrm{params},\ H(\mathrm{data})\big)$$

$$\mathrm{cost}(\text{run})=\sum_{s:\ k_s\notin\text{cache}}c_s$$

$$\text{push } c\iff \mathrm{acc}(c)\ge\theta\ \ \text{and}\ \ \mathrm{acc}(c)\ge\mathrm{acc}(b)+\epsilon$$

$$z=\frac{x-\mu_{\text{train}}}{\sigma_{\text{train}}}$$

The cache key, cost and gate are the example's own definitions, modelled on the sources' descriptions (KFP: reuse when inputs and parameters match; TFX/GCP: compare with a threshold and the current model). The standardisation uses training-split statistics only and travels with the model.

## Worked example (example.py, numpy + stdlib, ~0.1 s)

Synthetic data: three inputs; label from 3(x0 + (1 − drift) x1 − 0.5 x2 + 0.8 x0 x1) with logistic noise; 3000 rows per snapshot, 70% train / 30% holdout (900 rows). Steps in a chain: ingest (cost 3), validate (1, fails if any |x| > 10 or NaN), transform (2, standardise with training-split statistics, stats exported with the model), train (10, L2 logistic regression, features "linear" or "interaction"), evaluate (2, holdout accuracy), gate (1, compare with production on the same holdout; floor 0.70, ε = 0). A step's key hashes its name, code version, parameters and its parent's key; ingest also hashes the raw data. The gate's key also includes the current production model's key. Push happens if the gate passes and the candidate differs from production. Full cost of one uncached run: 19 units.

Printed numbers to quote:
- r1 first run: all six steps run; candidate 0.852 vs production none → PUSH; cost 19.
- r2 nothing changed: five steps cached, gate reruns (production changed after r1); candidate 0.852 vs production 0.852 → same model; cost 1.
- r3 train code changed (v2, interaction feature): ingest, validate, transform cached; train, evaluate, gate run; 0.888 vs 0.852 → PUSH; cost 13.
- r4 new data snapshot (drift 0.6): all run; 0.854 vs production 0.822 → PUSH; cost 19.
- r5 bad data snapshot (x2 in units ×100): ingest runs, validate FAILED (|x| max 333 > 10), later steps skipped; nothing pushed, production stays r4; cost 4.
- r6 regularisation ×1000 (λ 1e-3 → 1.0) on snap2: ingest/validate/transform cached (from r4); train/evaluate/gate run; 0.826 vs 0.854 → BLOCKED; cost 13.
- Totals: 69 compute units with caching vs 114 if every step always reran (6 × 19). Production model comes from r4.

Readings: a code change at the train step reruns only train and its descendants (13 of 19 units); a data change reruns everything. Caching works across non-consecutive runs (r6 reuses r4's upstream outputs). Caching is only safe if the key includes every input: the gate's input includes the production model, so it reran in r2. Validation stopped the bad snapshot before any training cost; the gate stopped a worse model. Savings: 114 − 69 = 45 units (39%).

## Exercises (with answers)

1. **Understanding.** In r2 nothing about data or code changed, yet the gate step reran. Why is that correct? — The gate's inputs include the current production model. After r1 pushed, production changed from "none" to r1's model, so the gate's key changed. Reusing the old cached decision ("no production model, floor passed, push") would have been wrong. A cache key must cover every input that can change the output (KFP: reuse only with the same inputs and parameters).
2. **Hand calculation.** Costs are ingest 3, validate 1, transform 2, train 10, evaluate 2, gate 1. (i) What does a run cost if only the transform step's code changes (data cached)? (ii) Verify the 69-unit total. — (i) transform + train + evaluate + gate = 2 + 10 + 2 + 1 = 15. (ii) 19 + 1 + 13 + 19 + 4 + 13 = 69; without caching 6 × 19 = 114; saving 45 units, about 39%.
3. **Boundary / counterexample.** When does content-hash caching return a wrong answer? — When the key misses an input: a developer edits the training code but the key uses a version string that was not bumped; a step reads "the latest table" or the current time, which the key does not capture; a step is nondeterministic, so a cached output is one draw among many (Breck Infra 1). KFP lets you disable caching per task for such steps; keys built from code content and data hashes reduce the first two risks.
4. **Transfer / method choice.** Pick triggers for (a) a fraud model whose labels arrive 60 days late while transactions stream daily, and (b) an image classifier that receives new labelled batches irregularly. — (a) Performance degradation cannot be measured quickly; use a schedule matched to the measured staleness curve (Breck Model 4) plus a data-distribution trigger on inputs (GCP's fifth trigger), with validation to stop schema skews. (b) "On availability of new training data" fits; add on-demand runs after code changes (and CI for the pipeline code, level 2).
5. **Evidence judgment.** r4 pushed a candidate at 0.854 against production 0.822 on a 900-row holdout. Is the gain trustworthy, and is ε = 0 a sensible gate? — se of one accuracy near 0.84 on 900 rows is √(0.84 × 0.16/900) ≈ 0.012; the 0.032 gain is about 2.6 such units, and both models are scored on the same rows, so the gain is likely real here. With ε = 0, a candidate that is equal up to noise can still replace production, causing churn; teams often require a small positive margin or a significance test, and TFX notes the tension between alert fatigue and missed regressions. r6's drop of 0.028 would be blocked under any reasonable ε.

## Chinese terminology

| English | 中文 |
|---|---|
| training pipeline | 训练流水线 |
| directed acyclic graph (DAG) | 有向无环图（DAG） |
| step / component / task | 步骤 / 组件 / 任务 |
| orchestrator / orchestration | 编排器 / 编排 |
| artifact | 产物 |
| parameter (pipeline input) | 参数 |
| run / recurring run | 运行 / 周期运行 |
| run trigger (periodic, cron) | 运行触发器（周期型、cron 型） |
| caching / cache key | 缓存 / 缓存键 |
| content hash | 内容哈希 |
| continuous training (CT) | 持续训练 |
| data validation / schema skew / value skew | 数据校验 / 模式偏差 / 取值偏差 |
| model validation / baseline | 模型校验 / 基线 |
| push (to serving) | 推送（到服务端） |
| warm-starting | 热启动 |
| training–serving skew | 训练–服务偏差 |
| experimental-operational symmetry | 实验与生产对称 |
| intermediate representation (IR) YAML | 中间表示（IR）YAML |
| metadata store | 元数据存储 |
| integration test | 集成测试 |

## Pitfalls for the writer

- TFX numbers (months to weeks, 2%) are the authors' own reports about Google; present as such.
- The KFP caching page says outputs are reused with "the same inputs and parameters"; the pages read do not say whether a change to a component's code invalidates the cache. Do not claim either way; the example's key includes a code version by design.
- KFP docs are a living site; describe them at commit 4eeb2ddf (2026-09-02). Do not cite a KFP release number.
- Do not say continuous training is always better (GCP ties frequency to change rate and cost; ml-lifecycle's toy showed this).
- The toy's costs, thresholds and drift are invented; do not generalise the 39% saving.
- Google Cloud's levels are one vendor's framing (as in ml-lifecycle).
- TFX §5.3's "most bugs cause dramatic changes" carries the authors' own selection-bias caveat; keep it.
