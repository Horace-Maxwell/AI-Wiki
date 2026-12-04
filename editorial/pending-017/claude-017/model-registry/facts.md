# model-registry — fact sheet (batch 017)

## Scope

**This article answers:** what a model registry is (a central store of trained model versions with metadata); what each registry entry should record (version number, lineage to the run, code and data that produced it, tags, descriptions); how models move toward production (the older fixed stages None/Staging/Production/Archived, and the newer mutable aliases such as `champion` plus status tags and per-environment registered models, as documented by MLflow at tag v3.15.2); what a promotion gate checks before a version may serve (comparison with the current model on the same holdout, slices, a quality floor), with Breck et al.'s ML Test Score and Google Cloud's level 1–2 description as the backing; why fast rollback is part of the design (Breck Infra 7); and how model cards (Mitchell et al. 2019) describe a version for its users. A toy in-memory registry shows lineage fingerprints, a gate that rejects two candidates, a leaky version that passes the gate but fails live, and a rollback by moving an alias.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-lifecycle` (stages and MLOps levels), `data-pipelines` (schema checks, training–serving skew, lineage of data), `feature-stores`, `git-reproducibility`, `model-evaluation`, `train-test-splits`, `random-seeds`.
- Unpublished, inline code: `experiment-tracking` (recording runs, parameters, metrics; the registry stores chosen models from those runs), `data-versioning` (dataset snapshots the lineage points to), `training-pipelines` (the automated workflow that produces and pushes candidate versions; sibling in this pair), `model-cards` (separate catalogue topic: the full documentation framework; here only as registry metadata), `model-rollback` (separate topic: incident procedures; here only the registry mechanics), `canary-shadow`, `deployment-strategies`, `ml-monitoring`, `ml-ci-cd`, `model-serving`, `data-leakage`, `slice-evaluation`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `mlflow-model-registry-docs-3-15-2-scoped-017` (new) | MLflow documentation source in mlflow/mlflow at tag v3.15.2 (commit ca15da96555ef1ef80a61393bf8559ffe5c2e8df, committed 2026-08-25; release published 2026-08-26). Read in full: `docs/docs/classic-ml/model-registry/index.mdx` (222 lines: definition, why, concepts table, OSS vs Databricks Unity Catalog) and `docs/docs/classic-ml/model-registry/workflow.mdx` (995 lines: UI workflow, API workflow, registering, Unity Catalog registries, aliases and tags, fetching by version/alias, serving, promoting across environments, descriptions, renaming, searching, deleting, registering outside MLflow, deprecated stages, migrating from stages). Not read: `tutorial.mdx`, API reference, self-hosting/auth pages, rendered website. MLflow was not run. |
| `mitchell-model-cards-2019-scoped-017` (new) | M. Mitchell, S. Wu, A. Zaldivar, P. Barnes, L. Vasserman, B. Hutchinson, E. Spitzer, I. D. Raji, T. Gebru, "Model Cards for Model Reporting", FAT* '19 (ACM, DOI 10.1145/3287560.3287596); arXiv 1810.03993v2 (14 Jan 2019), 9-page PDF, pdftotext. Read pp. 1–9 body: abstract, §1–§3, §4 (Fig. 1 summary of sections; §4.1–4.9), §5.1–5.2, Fig. 2 and Fig. 3 card text (the quantitative-analysis charts are images and were not read), §6. References only spot-checked. |
| `breck-ml-test-score-2017-scoped-017` (reused, row identical to src/data/sources.ts) | Google-hosted PDF (10 pp., created 15 Dec 2017), pdftotext. For this topic re-read: p. 1 abstract and §I (training as compilation: a trained model needs debuggability, rollbacks and monitoring; 28 tests); §III Model 1 (model specs reviewed and checked in, to know the exact code that produced a model), Model 4–6 incl. slice example 1%/50% and release-test thresholds; §IV Infra 1 (reproducible training), Infra 3, Infra 4 (automated bless/veto before serving; loose thresholds vs validation set for slow degradation, tighter thresholds vs previous version for sudden drops), Infra 6 (canary; model/serving mismatch Op0.1/Op0.2), Infra 7 (quick, safe rollback; practise it in normal times); §V opening (roll back the learned model, not code). Not re-read for this topic: §II data tests, §VI–VIII. |
| `google-cloud-mlops-ct-scoped-017` (reused, row identical) | Google Cloud Architecture Center page, "Last reviewed 2024-08-28 UTC", fetched 2026-12-03 and read in full as HTML text. Used here: level 0 hand-off (model checked into a repo or uploaded to a models registry), level 1 model validation (compare with current model, segments, infrastructure compatibility; online validation by canary or A/B), metadata management (pointer to previous trained model for rollback), level 2 components (model registry) and stage "automated triggering" output pushed to the model registry; CD list (manual production deployment after several successful pre-production runs). Figures not viewed. |

Not read (do not cite): MLflow tutorial page and API reference; Databricks/Unity Catalog documentation; ModelDB (cited in TFX paper as [21], only seen in a reference list); Datasheets for Datasets (data-versioning's source, not read by me); Sculley 2015 (not re-read for this topic).

## Key claims

1. MLflow defines its Model Registry as a centralized model store, a set of APIs and a UI to manage the full lifecycle of a model; it provides lineage (which experiment and run produced the model), versioning, aliasing, metadata tagging and annotations. [mlflow index.mdx l. 16–19]
2. A registered model has a unique name and contains versions, aliases, tags and other metadata; the first registered model is version 1, and each new model registered under the same name increments the version number. [index.mdx concepts table l. 55–66; workflow.mdx l. 117–118, 129–130]
3. Each registered version is linked to the run, logged model or notebook that produced it; the docs claim this lets you trace how a model was trained, with what data and parameters. [index.mdx l. 29]
4. A model version can be referenced by URI `models:/<name>/<version>`. [index.mdx l. 68–71; workflow l. 374–386]
5. An alias is a mutable, named reference to one version (e.g. `champion` → version 1, URI `models:/MyModel@champion`); reassigning the alias changes which version production workloads load. [index.mdx l. 74–82]
6. Alias assignments can change independently of production code: if `champion` is reassigned, the next load picks up the new version, decoupling deployment from inference code. [workflow.mdx l. 404–406]
7. Tags are key–value pairs on registered models and versions, e.g. `validation_status: pending` then `approved`/`passed`. [index.mdx l. 85–91; workflow l. 904–908, 990–995]
8. Fixed model stages (None, Staging, Production, Archived) are deprecated since MLflow 2.9.0 and "will be removed in a future major release"; stages were judged inflexible, and could not carry access controls. [workflow.mdx l. 833–899]
9. Replacements: version tags for status, aliases for named references (more than one alias can point at a version, unlike stages, easing A/B tests and rollout), and separate registered models per environment (e.g. `dev.ml_team.revenue_forecasting`, `prod.ml_team...`) with permissions via MLflow Authentication. [workflow.mdx l. 900–942]
10. For simple cases a version can be copied between environment models with `copy_model_version()`; for mature setups MLflow recommends promoting code (training, inference, infrastructure as code) through environments via CI/CD and retraining in each, rather than moving model files. [workflow.mdx l. 433–452, 944–957]
11. Deleting registered models or versions is irrevocable. [workflow.mdx l. 560–562]
12. Running your own MLflow server, the registry needs a database-backed backend store. [workflow.mdx l. 13–16]
13. Inconsistency to note: the index page still says OSS users can "transition models between stages such as Staging and Production" while the workflow page marks stages as deprecated. [index.mdx l. 111–112 vs workflow l. 835–836]
14. Breck et al. frame training as compilation from code and data; the trained model then needs production practices like a binary: debuggability, rollbacks, monitoring. [Breck §I, p. 1]
15. Model 1: every model specification is code-reviewed and checked in, because responders must know the exact code that produced a given model. [Breck §III Model 1, p. 2–3]
16. Infra 4: after training and before serving, an automated system must bless or veto the model; test both slow degradation over many versions (loose thresholds vs a validation set) and sudden drops (tighter thresholds vs the previous version). [Breck §IV Infra 4, p. 5]
17. Model 6: quality should be sufficient on important slices; a global gain of 1% can hide a 50% drop for one country; release tests can use absolute and incremental slice thresholds. [Breck Model 6, p. 3]
18. Infra 7: models can be quickly and safely rolled back to a previous serving version; rollback is key to incident response and should be practised in normal times. A response unique to ML is rolling back the learned model rather than the code. [Breck Infra 7, p. 5; §V opening, p. 6]
19. Infra 6: offline testing cannot guarantee live performance; canarying catches mismatches between model artifacts and serving binaries (e.g. an op implementation the old server lacks). [Breck Infra 6, p. 5]
20. Google Cloud's level 1 model validation compares a newly trained model with the current model before promotion, checks consistency across data segments and tests infrastructure compatibility; online validation (canary or A/B) follows. [GCP "Data and model validation"]
21. The metadata store keeps a pointer to the previous trained model so the team can roll back or re-evaluate it. [GCP "Metadata management"]
22. Level 2 lists a model registry among its components; the "automated triggering" stage outputs a trained model pushed to the model registry; production deployment may stay manual after several successful pre-production runs. In level 0 the hand-off may consist of uploading the model to a models registry. [GCP level 0 characteristics; level 2 components, stages, CD]
23. Mitchell et al. propose model cards: short (one to two page) documents accompanying trained models with benchmarked evaluation across conditions and groups, intended use, evaluation procedure and other information. [Mitchell abstract; §1, p. 1]
24. Suggested sections: model details (developer, date, version, type, training details, paper, citation, license, contact), intended use (primary uses, users, out-of-scope uses), factors, metrics (measures, decision thresholds, variation approaches), evaluation data, training data, quantitative analyses (unitary and intersectional), ethical considerations, caveats and recommendations. [Mitchell Fig. 1, §4]
25. The model version field should say which version it is and how it differs from previous versions, to track the latest version, attach known bugs to the right version and compare models. [Mitchell §4.1]
26. Quantitative analyses should be disaggregated by chosen factors, with confidence intervals where possible. [Mitchell §4.7; §4.4.3]
27. Their toxicity example shows two versions (v1 and v5) of one classifier and stresses updating the card with each new model release. [Mitchell §5.2, Fig. 3]
28. Limits: a card's usefulness depends on the integrity of its creator; cards are unlikely soon to be standardized enough to prevent misleading reports, so they are one transparency tool among many (e.g. third-party audits). [Mitchell §6]

## Equations

Symbols: holdout of n examples split into slices g with n_g examples; ŷ_m(x) the prediction of model m; c the candidate, p the current champion; ε minimum overall gain; τ allowed slice drop; δ live alarm drop; a an accuracy; θ floor.

$$\mathrm{acc}_g(m)=\frac{1}{n_g}\sum_{i:\,g_i=g}\mathbf{1}\big[\hat y_m(x_i)=y_i\big],\qquad \mathrm{acc}(m)=\sum_{g}\frac{n_g}{n}\,\mathrm{acc}_g(m)$$

$$\text{promote } c\iff \mathrm{acc}(c)\ge \mathrm{acc}(p)+\epsilon\ \ \text{and}\ \ \min_{g}\big(\mathrm{acc}_g(c)-\mathrm{acc}_g(p)\big)\ge-\tau$$

$$\text{roll back if}\quad \mathrm{acc}_{\text{live}}(p)<\mathrm{acc}_{\text{holdout}}(p)-\delta$$

$$\operatorname{se}=\sqrt{\frac{a(1-a)}{n}}$$

The gate and rollback rules are the example's own design choices, in the spirit of Breck Infra 4/Model 6 and GCP model validation; they are not formulas from the sources. se is the usual binomial standard error.

## Worked example (example.py, numpy + stdlib, ~0.1 s)

Synthetic world: three numeric inputs x0, x1, x2 and a slice flag (slice B is 20% of traffic). In slice A the label follows 3(x0 + x1 + x2); in slice B it follows 3(x0 − x1 + 0.5) (x2 irrelevant). A "refund" column copies the label 90% of the time but is only known after the outcome. One fixed holdout of 4000 rows (3188 A, 812 B) is shared by every comparison. Registry stores each version with lineage (data snapshot id, code commit, feature set, row count) and an 8-hex fingerprint = SHA-256 of that lineage JSON. Gate: first version must reach floor 0.70; later versions must beat the champion by ε = 0.01 overall and drop no slice by more than τ = 0.02. Alias `champion` points to the serving version; an alias history logs each move. Live check: alarm if live accuracy < holdout accuracy − 0.05, then move `champion` back to the version it replaced.

Printed numbers to quote:
- v1: 300 rows, basic features, holdout 0.727/0.769/0.560 (all/A/B) → PROMOTE (floor 0.70).
- v2: 4000 rows, basic → 0.734/0.773/0.583 → reject (overall gain +0.007 < 0.010).
- v3: slice features → 0.810/0.792/0.879 → PROMOTE (gain +0.083, worst slice +0.023).
- v4: slice+x2 trained on snapshot where a join bug kept only ~5% of slice B (3251 rows) → 0.858/0.902/0.687 → reject (a slice drops 0.192 > 0.02). Overall it was +0.048 better than v3 (0.858 − 0.810), so an overall-only gate would have promoted it.
- v5: full features → 0.897/0.902/0.877 → PROMOTE (gain +0.087, worst slice −0.002).
- v6: full+refund → 0.951/0.953/0.945 → PROMOTE (gain +0.054, worst slice +0.051).
- Live: week 1 champion v6 live 0.788 vs holdout 0.951 → ALARM; rollback to v5. Week 2 v5 live 0.885; week 3 v5 live 0.891 (holdout 0.897).
- Alias history: none→v1, v1→v3, v3→v5, v5→v6, v6→v5 (rollback: live 0.788 < 0.951 − 0.05).
- Tags: v1 passed, v2 rejected, v3 passed, v4 rejected, v5 passed, v6 rolled_back.
- Model card for v5: data snap-05, code c9d4, features full, 4000 rows; holdout all 0.897, A 0.902, B 0.877 (n = 3188 / 812).
- Fingerprints: v1 12ffcb87, v2 132af28a, v3 fc86e3d0, v4 325c3094, v5 0730d16a, v6 61a43f3f (SHA-256 of lineage JSON; quote at most one as an illustration).

Readings: the registry turns "which model is serving and why" into a lookup. The slice rule caught v4, whose average looked better. The holdout gate cannot catch v6, because the leak sits in both training and holdout data built by the same pipeline; only live monitoring caught it, and rollback took one alias move with no retraining. Hand check of overall accuracy: (3188 × 0.902 + 812 × 0.687)/4000 ≈ 0.858.

## Exercises (with answers)

1. **Understanding.** Why does serving code load `models:/name@champion` rather than `models:/name/5`? — An alias is a mutable pointer. Promotion and rollback become registry operations (reassign the alias); serving code and its deployment do not change (MLflow workflow l. 404–406). The alias history plus tags record who moved what and why. Pinning a number would need a code or config change for every promotion and rollback.
2. **Hand calculation.** Using the printed holdout numbers, (i) verify v4's overall accuracy from its slice accuracies and slice sizes; (ii) say which rule rejects v4 and what an overall-only gate would have done. — (i) (3188 × 0.902 + 812 × 0.687)/4000 = (2875.6 + 557.8)/4000 = 0.858. (ii) Overall gain 0.858 − 0.810 = 0.048 ≥ 0.01 passes; slice B change 0.687 − 0.879 = −0.192 < −0.02 fails, so the slice rule rejects it. An overall-only gate would have promoted it, hiding a large drop for a fifth of traffic (Breck Model 6's 1%/50% example).
3. **Boundary / counterexample.** v6 passed every gate rule yet failed in week 1. Why, and which practices would catch it earlier? — The refund column copies the label but is known only after the outcome; the training and holdout tables were built by the same pipeline, so both contain it. The gate compares like with like, so it cannot see the problem. Catch it with feature availability/training–serving checks, a canary on live traffic before full rollout (Breck Infra 6; GCP online validation), and monitoring plus fast rollback (Infra 7).
4. **Transfer / method choice.** A team uses MLflow stages Staging/Production and wants environment permissions. What does the v3.15.2 documentation suggest? — Stages are deprecated (since 2.9.0). Use one registered model per environment (dev/staging/prod prefixes) with access control via MLflow Authentication; mark status with tags such as `validation_status`; point serving at an alias such as `champion` (the docs map Production → champion); promote with `copy_model_version()` for simple cases, or promote code through CI/CD and retrain per environment for mature setups.
5. **Evidence judgment.** The gate uses ε = 0.01 overall on 4000 holdout rows and τ = 0.02 on slice B with 812 rows. Are these thresholds above noise? — Overall at a ≈ 0.85: se = √(0.85 × 0.15/4000) ≈ 0.0056, so ε is under 2 se of one estimate (both models are scored on the same rows, so the difference is less noisy than two independent estimates, but still not negligible). Slice B at a ≈ 0.88: se = √(0.88 × 0.12/812) ≈ 0.0114; τ = 0.02 is under 2 se, so small slices make the slice rule trigger on noise sometimes. Mitchell et al. ask for confidence intervals on disaggregated metrics; Breck Infra 4 suggests loose thresholds for slow drift and tighter ones vs the previous version.

## Chinese terminology

| English | 中文 |
|---|---|
| model registry | 模型注册表（catalogue title 模型注册管理） |
| registered model | 已注册模型 |
| model version | 模型版本 |
| alias (champion) | 别名（如 champion） |
| tag | 标签 |
| lineage | 血缘（记录产物从哪里来） |
| fingerprint | 指纹 |
| stage (Staging / Production / Archived) | 阶段（Staging / Production / Archived） |
| promotion | 晋升（把版本推进到生产） |
| promotion gate | 晋升关卡 |
| holdout set | 留出集 |
| slice | 切片 |
| rollback | 回滚 |
| canary | 金丝雀发布 |
| model card | 模型卡 |
| intended use / out-of-scope use | 预期用途 / 范围外用途 |
| disaggregated evaluation | 分组评估 |
| training–serving skew | 训练–服务偏差 |
| label leakage | 标签泄漏 |
| backend store | 后端存储 |
| access control | 访问控制 |

## Pitfalls for the writer

- MLflow is one registry implementation; describe its concepts as documented at v3.15.2, not as a standard. Its index page still mentions stage transitions while the workflow page deprecates stages: say stages are deprecated per the workflow page.
- The MLflow claim that lineage lets you trace "with what data" is the docs' own wording; the registry links to the run, and data lineage depends on what the run recorded.
- Do not say MLflow enforces a promotion gate; gates are team-built (the docs suggest tags like `validation_status`).
- Mitchell et al.: cards are proposed, not a standard; do not invent adoption claims. The paper's charts were not read; do not quote their values.
- The gate, thresholds, leak scenario and rollback rule are toy design choices.
- `model-cards` and `model-rollback` are separate catalogue topics; keep this article to registry mechanics and point to them in inline code.
- Breck "28 tests" etc. come from Google's experience (as in ml-lifecycle).
