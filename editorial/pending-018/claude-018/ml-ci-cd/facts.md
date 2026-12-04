# ml-ci-cd — fact sheet (batch 018)

## Scope

**This article answers:** what continuous integration (CI), continuous delivery (CD) and continuous training (CT) mean for machine-learning systems; what can trigger a pipeline (code change, new data, schedule, drift or performance alert, manual); which test stages and gates run for each trigger; how a model is promoted through test, staging (pre-production) and production environments with approvals; why environments and dependencies must be pinned; how Google Cloud's MLOps maturity levels 0–2 differ in speed and risk; and what Kreuzberger et al. found MLOps to consist of (principles, components, roles, workflow).

**Neighbouring topics (catalogue IDs):**
- Published, linkable: `training-pipelines` (the pipeline itself, CT and its triggers, caching; it already introduces levels 0–2 and defers level 2 CI/CD to this article), `ml-lifecycle` (summarises levels 0–2 and the ML Test Score), `model-registry` (version status, staging/production), `deployment-strategies`, `canary-shadow`, `ml-containers` (images, pinning base images), `data-versioning`, `experiment-tracking`, `git-reproducibility`, `feature-stores`, `data-pipelines`, `model-serving`, `random-seeds`.
- Unpublished (inline code only): `ml-testing` (being written in the same batch; content of the test stages), `ml-monitoring`, `data-drift`, `concept-drift`, `model-rollback`, `ml-observability`, `reproducibility`.
- Not covered: specific vendor pipeline products beyond naming, infrastructure-as-code, GitOps in depth, supply-chain security in depth.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `google-cloud-mlops-ct-scoped-017` (existing row, reused unchanged) | Refetched 2026-12-04; page still marked "Last reviewed 2024-08-28 UTC". Read the whole HTML text: intro, DevOps versus MLOps, data science steps for ML, level 0 (characteristics, challenges), level 1 (characteristics, additional components: data and model validation, feature store, metadata management, ML pipeline triggers, challenges), level 2 (components, characteristics with the six stages, continuous integration, continuous delivery, summary), contributors. Figures not viewed. |
| `kreuzberger-mlops-2022-scoped-018` (new) | D. Kreuzberger, N. Kühl, S. Hirschl, "Machine Learning Operations (MLOps): Overview, Definition, and Architecture", arXiv:2205.02302v3 (14 May 2022), 13-page PDF, pdftotext. Journal version IEEE Access 11: 31866–31879, 2023 (checked via Crossref, DOI 10.1109/ACCESS.2023.3262138; journal PDF not opened). Read §§1–8 in full (pp. 1–9): abstract, introduction, foundations of DevOps, methodology (3.1–3.3), results (4.1 principles P1–P9, 4.2 components C1–C9, 4.3 roles R1–R7), §5 architecture and workflow (A–D, steps 1–28, Fig. 4 labels as extracted text), §6 conceptualization and definition, §7 open challenges, §8 conclusion. Not read: references, appendix tables of tools and interviewees. |
| `github-actions-docs-b27e2fc-scoped-018` (new) | github/docs repository at commit b27e2fc8f6ac4dc61f9d8f28108ede6622dc174c (committed 2026-08-31, "Repo sync"). Read in full: `content/actions/get-started/continuous-integration.md`, `content/actions/concepts/workflows-and-actions/deployment-environments.md`, `content/actions/reference/workflows-and-actions/deployments-and-environments.md`, and the reusables they include (`about-environments`, `schedule-delay`, `branch-requirement`, `actions-scheduled-workflow-example`). Read in part: `content/actions/reference/workflows-and-actions/events-that-trigger-workflows.md` (About events; push incl. branch, tag and path subsections; repository_dispatch; schedule; workflow_dispatch up to inputs) and `workflow-syntax.md` (on.paths with reusables paths1 and paths5, on.schedule, jobs.<job_id>.needs reusable, jobs.<job_id>.environment reusable, jobs.<job_id>.steps[*].uses up to the public-action example). Not read: other events, the rest of workflow syntax, how-to pages, rendered docs.github.com pages. Liquid conditionals (e.g. schedule time zones behind a feature flag) were not resolved, so only unconditional text is used. |
| `breck-ml-test-score-2017-scoped-017` (existing row, reused unchanged) | For this topic: Infra 1 (p. 4), Infra 3, Infra 4, Infra 6 with Fig. 2 (p. 5), §VII.C (p. 8). |

Not read: Humble and Farley's Continuous Delivery, GitLab CI docs, Google's practitioners' guide to MLOps, Sato et al. "Continuous Delivery for Machine Learning" (CD4ML), DORA metrics reports.

## Key claims

1. Google Cloud's guide covers implementing and automating CI, CD and CT for ML systems, primarily predictive AI. It defines MLOps as an ML engineering culture and practice that unifies ML system development and operation, with automation and monitoring at all steps. [gcp intro]
2. ML systems differ from other software in team skills, experimental development, testing (beyond unit and integration tests: data validation, trained-model quality evaluation, model validation), deployment (a multi-step pipeline that retrains and deploys) and production (models decay as data profiles evolve; track summary statistics and monitor online performance, roll back if needed). [gcp DevOps versus MLOps]
3. In ML, CI also tests and validates data, data schemas and models; CD delivers a system (a training pipeline) that automatically deploys another service (the prediction service); CT, unique to ML, automatically retrains and serves models. [gcp DevOps versus MLOps]
4. The level of automation of the ML steps defines maturity; the guide describes three levels, from no automation to automating both the ML pipeline and CI/CD. [gcp Data science steps]
5. Level 0: every step manual and notebook-driven; data scientists hand a model artifact to engineers (risking training–serving skew); a new model version ships only a couple of times per year; no CI, no CD; deployment means only the prediction service; no active performance monitoring. [gcp level 0 characteristics]
6. Level 1 aims at CT by automating the pipeline, which gives continuous delivery of the prediction service; it adds automated data and model validation, pipeline triggers and metadata management; the same pipeline runs in development, pre-production and production; components are modular and ideally containerised so the runtime is decoupled from code, reproducible across environments and isolated per component with its own libraries; what is deployed is the whole training pipeline. [gcp level 1 characteristics]
7. Data validation runs before training and decides whether to retrain or stop: schema skews (unexpected, missing or wrongly valued features) should stop the pipeline for investigation; data value skews (significant statistical changes) should trigger retraining. [gcp Data and model validation]
8. Model validation after training: compute metrics on a test set, compare with the current production or baseline model and promote only if better, check consistency across data segments, and test deployability (infrastructure compatibility, prediction-service API); online validation then follows in a canary or A/B setup. [gcp Data and model validation]
9. Each pipeline run records versions, timings, executor, parameters, artifact pointers (allowing a restart from the last good step), a pointer to the previous model for rollback, and evaluation metrics. [gcp Metadata management]
10. Pipeline triggers: on demand, on a schedule, on availability of new training data, on model performance degradation, on significant changes in data distributions. [gcp ML pipeline triggers]
11. At level 1, pipeline code is tested and deployed manually, which suits new models from new data but not new ML ideas; many pipelines need CI/CD. [gcp level 1 challenges]
12. Level 2 adds source control, test and build services, deployment services, model registry, feature store, ML metadata store and an orchestrator; its stages are development and experimentation, pipeline CI, pipeline CD, automated triggering, model CD and monitoring; data analysis and model analysis stay manual. [gcp level 2]
13. Level 2 CI builds and tests on each commit: unit tests of feature engineering and model methods, a test that training converges (loss falls, a few records can be overfitted), no NaN values, each component produces its expected artifacts, and component integration. [gcp Continuous integration]
14. Level 2 CD checks compatibility with target infrastructure (packages, memory, compute, accelerators), calls the prediction API with expected inputs, load-tests queries per second and latency, validates data, verifies predictive targets, then deploys automatically to a test environment on a push to the development branch, semi-automatically to pre-production on a reviewed merge to main, and manually to production after several successful pre-production runs. [gcp Continuous delivery]
15. Teams need not move all processes up a level at once; practices can be adopted gradually. [gcp level 2 summary]
16. Kreuzberger et al. derive their view from a literature review (search May 2021; 1,864 retrieved, 194 screened, 27 selected), a review of tools, and eight expert interviews (June–August 2021). [kreuzberger §3, §3.1, §3.3]
17. DevOps emerged around 2008/2009; it automates with CI, continuous delivery and continuous deployment for fast, frequent, reliable releases, plus continuous testing and monitoring. [kreuzberger §2]
18. They identify nine MLOps principles: CI/CD automation, workflow orchestration, reproducibility, versioning of data, model and code, collaboration, continuous ML training and evaluation, ML metadata tracking, continuous monitoring, and feedback loops. CI/CD automation carries out build, test, delivery and deploy steps and gives developers fast feedback. Reproducibility means re-running an ML experiment and obtaining exactly the same results. Continuous training is periodic retraining on new feature data and always includes an evaluation run. [kreuzberger §4.1]
19. Among nine technical components, the CI/CD component (examples: Jenkins, GitHub Actions) builds, tests, delivers and deploys; the model registry stores models with metadata; ML metadata stores track lineage. [kreuzberger §4.2 C1, C6, C7]
20. In their workflow, a commit of model code or pipeline code makes the CI/CD component trigger build, test and delivery: the build creates artifacts with the model and pipeline tasks, the test validates model and pipeline code, delivery pushes versioned artifacts such as images to an artifact store. [kreuzberger §5 (C)]
21. Each automated pipeline task runs in an isolated environment such as a container pulled from the artifact store; the metadata store records parameters, metrics, job IDs, data and code lineage, model version and status (staging or production-ready). [kreuzberger §5 (D)]
22. When a model's status switches from staging to production, the CI/CD component triggers a continuous deployment pipeline that builds and tests the model and serving code and deploys it. [kreuzberger §5 step 24]
23. Monitoring forwards threshold breaches (e.g. low accuracy) through a feedback loop; drift detection can make the scheduler retrigger the pipeline; retraining can also be triggered by new feature data or a periodic schedule. [kreuzberger §5 steps 26–28]
24. Operational challenges include the need for robust automation, governance and versioning of the many artifacts that repeated retraining produces, and hard root-cause analysis because many parties and components are involved. [kreuzberger §7]
25. GitHub's docs describe CI as frequently committing code to a shared repository; committing more often detects errors sooner and reduces the amount of code to debug; each commit can be built and tested with linters, security checks, coverage and functional tests; results appear in the pull request. [gha continuous-integration.md]
26. GitHub Actions workflows can run on repository events such as a push, on a schedule, or on an external event through the repository dispatch webhook; `workflow_dispatch` allows manual runs. [gha continuous-integration.md; events §repository_dispatch, §workflow_dispatch]
27. Scheduled workflows use POSIX cron, run on the latest commit of the default branch, can run at most every 5 minutes, may be delayed under high load (start of every hour) with some queued jobs dropped, and in public repositories are disabled after 60 days without repository activity. [gha events §schedule; reusables]
28. Path filters run a workflow only when matching files change; if branch and path filters are both set, both must match; a push of more than 1,000 commits always runs the workflow. [gha workflow-syntax paths reusables]
29. `needs` makes a job wait for others to succeed; if a needed job fails or is skipped, dependent jobs are skipped unless a condition such as `always()` is used. [gha workflow-syntax needs reusable]
30. Environments (e.g. production, staging, development) can carry protection rules that must pass before a job referencing them is sent to a runner: required reviewers (up to six users or teams, one approval suffices, self-review can be prevented), a wait timer of 1 to 43,200 minutes, and branch or tag restrictions; environment secrets become available only after approval. [gha deployment-environments.md; deployments-and-environments.md]
31. GitHub strongly recommends pinning the version of each action used; the commit SHA of a released version is safest for stability and security. [gha workflow-syntax §steps[*].uses]
32. Breck et al.: the full pipeline needs an integration test run continuously and with new releases; a model must be blessed or vetoed automatically before serving; models trained by newer code may fail to load in older serving binaries, which canaries and load tests catch; canaries catch such problems late, so earlier unit or integration tests are preferable. [breck Infra 3, 4, 6 p. 5; §VII.C p. 8]

## Equations

$$P_{\text{escape}}=\prod_{k=1}^{K}\left(1-c_k\right)$$
c_k: chance stage k stops a defect that reaches it; K stages. Assumes stages catch independently (our simplification). Reading: a defect reaches production only if every gate misses it.

$$\mathbb{E}[\text{escapes per year}]=N\,p_{\text{bad}}\,P_{\text{escape}}$$
N: changes per year; p_bad: share that is defective. Reading: more changes or weaker gates mean more bad releases.

$$\mathbb{E}[\text{wait}]=\frac{T}{2}+d$$
T: interval between scheduled releases; d: fixed delay after the release point (manual work, pre-production runs). Reading: with releases every T days, a change waits on average half a cycle, then the fixed delay.

## Worked example (`example.py`)

Synthetic, numpy 1.26 + stdlib, invented constants: 3 code changes/week (10% defective), weekly data batches (15% broken), 500 simulated years per level. Catch probabilities: manual check 0.5, unit tests 0.5, smoke test 0.3, model validation 0.5, staging tests 0.4, canary 0.5 (code); manual check 0.5, data validation 0.8, model validation 0.5, canary 0.3 (data). Level 0: manual check + canary, releases every 182 days + 14 days, retrains only at releases. Level 1: code gets unit tests, model validation, canary, monthly (28-day) pipeline releases + 7 days; data batches retrain automatically with data validation, model validation, canary, live 1 day later. Level 2: code gets unit, smoke, model validation, staging, canary, live 3 days after merge; data as level 1.

Output to quote:
- routing: push src/features/encode.py → unit tests, training smoke test, build image, pipeline to staging; push docs/README.md → nothing (filtered out); push serving/api.py → unit tests, build image, API test in staging, load test; new data / schedule / drift alert → data validation, train, model validation, register, canary.
- table: level 0: code→prod 104.9 days, data age 124.5 days, bad code 3.90/yr, bad data 0.08/yr, 1.8 retrain releases/yr. Level 1: 21.0 days, 5.1 days, 1.93, 0.56, 44.8. Level 2: 3.0 days, 5.1 days, 0.85, 0.54, 44.7.
- analytic: escape code 0.2500 → 3.90/yr (L0), 0.1250 → 1.95/yr (L1), 0.0525 → 0.82/yr (L2); data 0.350 → 0.10/yr (L0, 2 runs), 0.070 → 0.55/yr (L1, L2).
- level 2 stops: unit tests 36.0%, data validation 28.4%, model validation 15.2%, smoke test 10.8%, staging tests 4.9%, canary 4.7%.
- level 0 batch: 1 − (1 − 0.025)^78 = 0.86.

Reading: CI/CD cuts code lead time from about 105 days to 3 and code defects in production from 3.9 to about 0.85 per year; CT cuts data age from about 125 days to 5; but retraining weekly means 52 chances for a broken batch, so bad data releases rise from 0.08 to about 0.55 per year even with stronger gates; the late gates (staging, canary) stop few defects because early gates stopped most.

Limits: independence of stages; fixed catch rates; no rollback, no detection after release, no cost of running tests; defects are binary; constants invented.

## Exercises (with answers)

1. **Understanding.** Why does Google's guide say CD in ML delivers a pipeline rather than a model? — At level 1 and above the pipeline retrains on new data by itself, so what engineers release is the training pipeline; the pipeline then delivers models to the prediction service. Releasing only a model file would freeze it until the next manual handoff.
2. **Hand calculation.** Gates with catch rates 0.5, 0.3 and 0.5. What share of defects escapes, and how many escapes per year from 156 changes with 10% defective? — 0.5 × 0.7 × 0.5 = 0.175; 156 × 0.1 × 0.175 = 2.73 per year.
3. **Hand calculation.** Pipelines are released every 28 days and each release takes 7 more days. Mean lead time for a change? — 28/2 + 7 = 21 days, matching the level 1 row (21.0).
4. **Boundary.** Level 2 has better gates than level 0 but more bad data releases per year (0.54 vs 0.08). Is level 0 safer? — Not overall: level 0 retrains twice a year, so it has few chances to ship broken data but serves data about 125 days old and ships 3.9 code defects a year in large batches (86% of releases carry an escaped defect). Frequent retraining multiplies exposure, so data validation must be strong; staleness has its own cost.
5. **Transfer / method choice.** A fraud model's labels arrive 30 days late; features come from a feature store; the team pushes code daily. Which triggers and gates? — Code pushes: CI with unit tests, schema checks, smoke training, build pinned images. Retraining: on a schedule or on new labelled data (not on each day's unlabelled data), gated by data validation and model validation against the current model and slices. Drift alerts on input distributions can trigger an investigation or retraining, since accuracy is not observable for 30 days. Promotion: staging with API and load tests, then a required reviewer and a canary.

## Chinese terminology

| English | 中文 |
|---|---|
| continuous integration (CI) | 持续集成（CI） |
| continuous delivery / deployment (CD) | 持续交付 / 持续部署（CD） |
| continuous training (CT) | 持续训练（CT） |
| MLOps | MLOps（机器学习运维） |
| maturity level | 成熟度等级 |
| trigger | 触发条件 / 触发 |
| pipeline | 流水线 |
| stage, gate | 阶段，关卡（门禁） |
| promotion | 晋级（推广到下一环境） |
| test / staging (pre-production) / production environment | 测试环境 / 预生产环境 / 生产环境 |
| required reviewer, approval | 必需审批人，审批 |
| path filter | 路径过滤 |
| schedule (cron) | 定时（cron） |
| artifact, artifact store | 制品，制品仓库 |
| container image | 容器镜像 |
| pinning (versions) | 锁定版本 |
| lineage | 血缘（来源追踪） |
| metadata store | 元数据存储 |
| model registry | 模型注册表 |
| data validation, model validation | 数据校验，模型校验 |
| schema skew, data value skew | 模式偏差，数值偏差 |
| canary | 金丝雀发布 |
| lead time | 交付周期（从改动到上线的时间） |
| escape (defect) | 漏过（缺陷逃逸） |
| feedback loop | 反馈回路 |

## Pitfalls for the writer

- The Google page is a living page; describe only the version last reviewed 2024-08-28. "A couple of times per year" is the page's description of level 0, not a measured statistic.
- GitHub details are for docs at commit b27e2fc (2026-08-31); plan restrictions (e.g. required reviewers on some plans only for public repositories) exist; mention that features vary by plan without detail.
- Kreuzberger's study rests on 27 articles and 8 interviews; its definition is one proposal, not a standard.
- The simulation's numbers come from invented constants; only the direction of effects and the arithmetic of the formulas carry over.
- Independence of gates is our assumption; real gates are correlated (a defect that slips past unit tests may also slip past smoke tests).
- Do not reuse aliases owned by training-pipelines ("training pipeline", "pipeline caching") or ml-lifecycle ("ML Test Score").
