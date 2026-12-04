# experiment-tracking — fact sheet (batch 017)

## Scope

**This article answers:** what experiment tracking records for each training run (parameters, code version, data version, environment, random seed, metrics over steps, output artifacts) and how runs are grouped into experiments, searched and compared; how a tracker such as MLflow Tracking organises this (runs, experiments, logged models, datasets with digests, system tags such as the Git commit, backend store versus artifact store); why ML results are hard to reproduce (Pineau et al.'s list of causes; reproducible vs replicable vs robust vs generalisable; Bouthillier et al.'s methods, results and inferential reproducibility); why seed variance means one run per configuration is weak evidence (Henderson et al.: two groups of five seeds of the same TRPO configuration gave statistically different curves; Bouthillier et al.: model rankings change across seeds); and what a tracking record must contain so that a result can be rerun exactly, and what it cannot fix (statistics, selective reporting).

**Neighbouring topics (catalogue IDs):**
- `random-seeds` (published, link): generator state, private streams, replay limits. Here seeds are one field of a run record.
- `git-reproducibility` (published, link): the code part of the record; ignored data files.
- `hyperparameter-search` (published, link): the searches that generate many runs; `multiple-testing`, `confidence-intervals`, `bootstrap`, `statistical-power`, `hypothesis-testing` (published, link) for comparing runs; `rl-evaluation` (published, link) for seed variance in RL evaluation; `model-evaluation` (published, link).
- Batch 017, unpublished (inline code): `data-versioning` (sibling in this pair: version ids for datasets), `ml-lifecycle`, `data-pipelines`, `feature-stores`, `model-registry` (later; owns model versions and stages; MLflow's registry is only mentioned), `training-pipelines` (later).
- `reproducibility` (catalogue, unpublished; inline code): the general research-practice topic; here only the tracking angle.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `mlflow-tracking-docs-3-15-2-scoped-017` | MLflow documentation source in the mlflow/mlflow repository at tag v3.15.2 (commit ca15da96555ef1ef80a61393bf8559ffe5c2e8df, committed 2026-08-25; release published 2026-08-26). Read in full: `docs/docs/classic-ml/tracking/index.mdx` (452 lines: runs, models, experiments, logging calls, autolog, search, tracking datasets, UI, backend store, artifact store, tracking server, common setups, FAQ). Read `docs/docs/classic-ml/tracking/tracking-api/index.mdx` lines 1–410 (approaches, logging function tables, logged models, step rules, experiment organisation, parent/child runs) and lines 538–551 (system tags table). Read `docs/docs/classic-ml/dataset/index.mdx` lines 1–240 (Dataset and DatasetSource, digest, quick start, metadata example), 300–325 (UI) and 740–781 (digest computation, best practices). Not read: autolog page, quickstart, self-hosting pages, API reference, GenAI docs; the rendered website was not checked; no MLflow code was run. |
| `pineau-reproducibility-jmlr-2021-scoped-017` | J. Pineau, P. Vincent-Lamarre, K. Sinha, V. Larivière, A. Beygelzimer, F. d'Alché-Buc, E. Fox, H. Larochelle, "Improving Reproducibility in Machine Learning Research (A Report from the NeurIPS 2019 Reproducibility Program)", JMLR 22(164):1–20, 2021 (submitted 3/20, published 5/21). PDF from jmlr.org, pdftotext. Read pp. 1–14: abstract, §1, §2 (incl. §2.1 definitions), §3 code policy incl. reviewer survey and Table 1, §4 challenge incl. Table 2, §5 checklist (text only), §6 discussion. Figures 1–8 are images and were not read (only captions); in particular the checklist itself (Fig. 8) was not read item by item. References only for Bouthillier/Henderson entries. |
| `henderson-deep-rl-matters-2018-scoped-017` | P. Henderson, R. Islam, P. Bachman, J. Pineau, D. Precup, D. Meger, "Deep Reinforcement Learning that Matters", AAAI 2018; arXiv 1709.06560v3 (30 Jan 2019). pdftotext. Read: abstract and introduction (pp. 1–2, incl. experimental setup: five trials per evaluation with preset seeds, mean and standard error), "Random Seeds and Trials" (p. 3 opening, p. 5 Figure 5 caption and results), "Codebases" (p. 5), "Reporting Evaluation Metrics" significance paragraph and the ACKTR/DDPG example (pp. 6–7), Discussion and Conclusion (p. 7). Not read: hyperparameter/architecture/reward-scale sections in detail, Environments section, Table 3 values, the supplement; figures read through captions and text only. |
| `bouthillier-unreproducible-2019-scoped-017` | X. Bouthillier, C. Laurent, P. Vincent, "Unreproducible Research is Reproducible", Proceedings of ICML 2019, PMLR 97:725–734. PDF from proceedings.mlr.press, pdftotext. Read PDF pp. 1–5: abstract, §1, §2 problem scenario incl. Fig. 1 caption, §3 terminology, §4 methodology (biased/unbiased scenarios, 10 models, seed replicates with 10 seeds controlling initialisation and data order, dataset replicates, ASHA), §5.1–§5.2 results text, §6.1. Not read: §6.2 onward, §7, figure values (histograms), appendix. |

Not read (do not cite): Gundersen & Kjensmo 2018, Raff 2019 (numbers about it are only as reported by Pineau et al.), Weights & Biases or other tracker docs, Sacred, the NeurIPS checklist as a document, Lucic et al. 2018, Melis et al. 2018, Goodman et al. 2016 (definitions only as adapted by Bouthillier et al.).

## Key claims

1. MLflow Tracking is an API and UI for logging parameters, code versions, metrics and output files from ML code and visualising them later. [mlflow tracking/index.mdx lines 16–17]
2. MLflow organises tracking around runs (executions of some code, e.g. one `python train.py`); each run records metadata (metrics, parameters, start and end times) and artifacts (output files such as model weights or images). [mlflow tracking/index.mdx lines 42–47]
3. An MLflow experiment groups runs and models for a task; runs can also be organised with tags and with parent/child (nested) runs, e.g. one child run per fold or per hyperparameter combination. [mlflow tracking/index.mdx lines 53–57, 417–423; tracking-api lines 373–411]
4. Logging calls include `log_param(s)`, `log_metric(s)` (optionally with a step and a timestamp; steps are 64-bit integers that may have gaps), `log_input` for dataset information, `set_tag(s)`, and `log_artifact(s)`; autologging can capture parameters, metrics and models for supported libraries without explicit calls. [mlflow tracking-api lines 104–139, 325–350; tracking/index.mdx lines 75–88]
5. MLflow sets system tags automatically, including the source file name and type, the user, and `mlflow.source.git.commit` (the Git commit hash) when the code is run from a Git repository; the branch tag is set for MLflow Projects only. [mlflow tracking-api lines 538–551]
6. Runs can be searched and compared programmatically (e.g. ordering by a metric) and in the UI (run listing, comparison across experiments, search by parameter or metric value, metric plots, downloading artifacts). [mlflow tracking/index.mdx lines 133–148, 253–260]
7. MLflow separates a backend store for run metadata (run id, times, parameters, metrics; file-based or database-based) from an artifact store for large files such as model weights (local `mlruns` by default, or cloud storage); by default everything goes to a local `mlruns` directory. [mlflow tracking/index.mdx lines 90–94, 295–311]
8. MLflow's `Dataset` object records a name, a digest (an automatically computed hash), a source with lineage to where the data came from, and optionally a schema and profile; for standard datasets the digest is based on content and structure, while a `MetaDataset` digest uses metadata only and stores no data. [mlflow dataset/index.mdx lines 29–39, 95–126, 755–759]
9. In MLflow 3, logged models have their own IDs and metrics can be linked to a specific model checkpoint and dataset. [mlflow tracking/index.mdx lines 150–203]
10. Pineau et al. list reasons ML results fail to reproduce: no access to the same data, under-specified model or training procedure, unavailable or buggy code, under-specified metrics, improper statistics, selective reporting with adaptive overfitting, and over-claiming. [pineau §1, p. 2]
11. Pineau et al. adopt this terminology: reproducible = same data and same analytical tools; replicable = different data; robust = same data, different analysis (e.g. reimplementation); generalisable = different data and different tools; their report focuses on reproducibility in the first sense. [pineau §2.1, p. 4]
12. Pineau et al. cite studies in which new methods were not better than earlier ones after more thorough hyperparameter search or with different random initialisations (Lucic et al.; Melis et al.; Bouthillier et al.; Henderson et al.), and note that statistical analysis is seldom conducted in ML research. [pineau §2, pp. 3–4]
13. As reported by Pineau et al., Raff (2019) replicated 63.5% of results from 255 manuscripts, 85% when original authors helped versus 4% when they did not respond (with a possible selection bias). [pineau §2, p. 3]
14. NeurIPS 2019 introduced a reproducibility program with three parts: a code submission policy, a reproducibility challenge and a reproducibility checklist; code at camera-ready rose from under 50% (NeurIPS 2018) to 74.4% (NeurIPS 2019). [pineau §1, p. 3; Table 1, p. 9]
15. In the NeurIPS 2019 checklist answers, 87% of papers affirmed a clear definition of the measure or statistics used, while 36% judged error bars not applicable to their results. [pineau §5, p. 11]
16. Pineau et al. state that they do not yet have conclusive evidence that these processes improve paper quality, and that they deliberately avoided prescribing infrastructure or tooling; they mention software containers such as Docker as a possible direction. [pineau §6, pp. 12–13]
17. Henderson et al. find that reproducing deep RL results is seldom straightforward; extrinsic factors (hyperparameters, codebases) and intrinsic factors (random seeds, environment properties) both contribute. [henderson abstract and intro, p. 1; conclusion, p. 7]
18. Henderson et al. ran 10 trials of TRPO on HalfCheetah-v1 with one hyperparameter configuration, varying only the seed, split them into two groups of five and found the averaged curves statistically different (2-sample t-test t = −9.0916, p = 0.0016). [henderson Fig. 5 caption and Results, p. 5]
19. Henderson et al. note that reported results sometimes select the top-N trials or average fewer than 5 trials, which this experiment shows can mislead. [henderson p. 5]
20. Henderson et al. found that implementation differences between codebases, often not reflected in publications, can have dramatic effects on performance. [henderson Codebases, p. 5]
21. Henderson et al. recommend many trials with different seeds, proper significance testing, and above all reporting all hyperparameters, implementation details, experimental setup and evaluation methods. [henderson Discussion and Conclusion, p. 7]
22. Bouthillier et al., adapting Goodman et al., define methods reproducibility (reusing the original code gives the same results), results reproducibility (a reimplementation gives statistically similar values) and inferential reproducibility (the same conclusion from a different experimental setup). [bouthillier §3, p. 3]
23. Bouthillier et al. argue that seeding a generator gives methods reproducibility but fixing the seed can limit a conclusion to that seed; measured accuracy depends on initialisation, data order and the particular data sample. [bouthillier §2, p. 2; §3, p. 3]
24. Bouthillier et al. trained 10 image-classification architectures with 10 seeds each (seeds controlling initialisation and data order) on six datasets, in a biased and an unbiased hyperparameter scenario; conclusions about which model is best from a single seed were often falsified by another seed, especially on simpler datasets. [bouthillier §4.2, p. 4; §5.1, p. 5]
25. Bouthillier et al.: code sharing addresses methods reproducibility and at best results reproducibility; results reproducibility needs some characterisation of the distribution of the measured metric, such as confidence intervals. [bouthillier §3, p. 3]

## Equations

Symbols: $m$ a metric (validation accuracy); $\theta$ the configuration (hyperparameters); $s$ the random seed; $c$ the code version; $d$ the data version; $e$ the environment (library versions, hardware); $m_1,\dots,m_n$ metrics of $n$ runs of one configuration with different seeds; $\hat\sigma$ the sample standard deviation.

$$m=F(\theta,s,c,d,e)$$

$$\bar m=\frac{1}{n}\sum_{i=1}^{n}m_i,\qquad \mathrm{SE}(\bar m)=\frac{\hat\sigma}{\sqrt n}$$

$$\bar m_B-\bar m_A\ \pm\ 1.96\sqrt{\frac{\hat\sigma_A^2}{n_A}+\frac{\hat\sigma_B^2}{n_B}}$$

Readings: a metric is a function of everything that went into the run, so a record that omits any argument cannot pin the number down; the mean over seeds estimates the configuration's expected metric and its standard error shrinks like one over the square root of the number of seeds; the approximate 95% interval for a difference between two configurations is the difference ± 1.96 times the combined standard error (a normal approximation; with 20 seeds per arm a t quantile would be slightly larger).

## Worked example (example.py, numpy + hashlib + inspect + json, < 1 s)

Synthetic two-moons-like 2D binary task: 200 training points (seed 1709), 4,000 validation points (seed 2019), Gaussian noise 0.25. Model: one-hidden-layer tanh network with a sigmoid output, minibatch SGD (batch 20, 30 epochs, learning rate 0.5). The run seed controls the weight initialisation and the minibatch order only; data are fixed. Config A: 8 hidden units; config B: 16 hidden units. A tiny in-memory tracker logs params, seed, data hash (SHA-256 of the training arrays, first 12 hex), code hash (SHA-256 of the `train` function source, first 12 hex) and the metric; run ids are hashes of the record.

Printed numbers to quote:
- 40 runs logged; data hash 287a7d92df75, code hash 62f7c66d74f9.
- Part 1: seed 0: A 0.8715, B 0.9107, difference +0.0392. Over seeds 0–19 the single-seed difference ranges from −0.0257 to +0.0463. B ahead by more than 0.01 in 11 of 20 seeds, A ahead by more than 0.01 in 5.
- Part 2: A mean 0.8990, sd 0.0197, se 0.0044, min 0.8615, max 0.9293. B mean 0.9094, sd 0.0181, se 0.0040, min 0.8732, max 0.9317. B − A = +0.0104, approximate 95% interval [−0.0014, +0.0221]. Best of 5 seeds for B: 0.9317 versus mean of A 0.8990.
- Part 3: A seeds 0–4 mean 0.8851, seeds 5–9 mean 0.9065, gap −0.0214; largest gap between disjoint five-seed groups of A: 0.0214.
- Part 4: best run 6836c088 (hidden 16, lr 0.5, epochs 30, batch 20, seed 3), val_acc 0.9317. Rerun with logged params, seed, data and code: 0.9317, identical True. Same params with an unlogged new seed 12345: 0.9155. Training labels edited (3 of 200 flipped): data hash 90a37eb7a977 differs from logged 287a7d92df75 (True); rerun on edited data 0.9277.

Readings: the seed-0 comparison suggests B is 3.9 points better; 20 seeds estimate about 1.0 point with an interval that includes 0. The same configuration gives five-seed group means 2.1 points apart, which is twice the estimated difference between A and B (a toy echo of Henderson et al.'s experiment, not a replication). "Best of 5" for B overstates it by 3.3 points against A's mean. A complete record (params, seed, code hash, data hash) reruns the best run bit for bit; without the seed one gets a different number (0.9155), and a silent 3-label edit is caught by the data hash before rerunning. Reproducing a run exactly is methods reproducibility; it does not make the B-over-A conclusion reliable.

## Exercises (with answers)

1. (Understanding) List the fields a run record needs so that the metric can be recomputed exactly, and say which one each failure in Part 4 is about. — Parameters, seed, code version, data version, environment, plus the metrics and artifacts produced. Part 4: the unlogged seed gives 0.9155 instead of 0.9317 (seed missing); the 3 flipped labels change the data hash (data version mismatch) and give 0.9277.
2. (Hand calculation) Config A over 20 seeds: mean 0.8990, sd 0.0197; config B: mean 0.9094, sd 0.0181. Compute the standard errors, the difference and an approximate 95% interval. — SE_A = 0.0197/√20 = 0.0044; SE_B = 0.0181/√20 = 0.0040; combined √(0.0044² + 0.0040²) ≈ 0.0059 from the rounded values (0.0060 unrounded); difference 0.0104; 1.96 × 0.0060 ≈ 0.0117, so the interval is about [−0.0013, +0.0221] by hand and [−0.0014, +0.0221] in the program, which uses unrounded values. Zero is inside, so these 20 seeds per arm do not establish that B is better.
3. (Boundary/counterexample) A team logs everything, fixes seed 0 for all runs, and reruns each result bit-identically. Are their comparisons now reliable? — No. They have methods reproducibility (Bouthillier et al.), not results or inferential reproducibility. With one seed per configuration, differences of the size of seed variance (here up to 4.6 points between single runs) can decide the ranking; they need several seeds per configuration and an interval or test.
4. (Transfer/method choice) A hyperparameter search runs 200 configurations with one seed each and reports the best. What should the tracker store, and what should be done before claiming the winner? — Store every run (not just the best), with its params, seed, data and code versions, as child runs of one parent search run. Before claiming, rerun the top few configurations with several new seeds and compare means with intervals; account for selecting the maximum of many noisy runs (see `multiple-testing`), and evaluate the final choice once on a held-out test set (see `hyperparameter-search`).
5. (Evidence judgment) A paper reports "+1.2% accuracy over the baseline" from one run each, with code released. What would you ask for? — The number of seeds and their spread (error bars, intervals), whether the baseline got the same tuning budget, the data version and split, the environment, and whether runs were selected. Code release alone addresses methods reproducibility; Pineau et al. note that 36% of NeurIPS 2019 submissions judged error bars not applicable.

## Chinese terminology

| English | 中文 |
|---|---|
| experiment tracking (catalogue title) | 实验跟踪 |
| run / experiment | 运行 / 实验 |
| parameter / hyperparameter | 参数 / 超参数 |
| metric | 指标 |
| artifact | 产物（artifact） |
| tag / system tag | 标签 / 系统标签 |
| parent run / child run (nested runs) | 父运行 / 子运行（嵌套运行） |
| backend store / artifact store | 后端存储 / 产物存储 |
| tracking server | 跟踪服务器 |
| autologging | 自动记录 |
| digest | 摘要（digest） |
| random seed | 随机种子 |
| seed variance | 种子方差 |
| code version / data version / environment | 代码版本 / 数据版本 / 运行环境 |
| reproducible / replicable / robust / generalisable | 可复现 / 可重复 / 稳健 / 可推广 |
| methods / results / inferential reproducibility | 方法可复现性 / 结果可复现性 / 推断可复现性 |
| standard error | 标准误 |
| confidence interval | 置信区间 |
| selective reporting | 选择性报告 |
| significance test | 显著性检验 |
| checklist | 清单（checklist） |

## Pitfalls for the writer

- Pineau et al.'s terminology (reproducible/replicable/robust/generalisable) and Bouthillier et al.'s (methods/results/inferential) are different schemes; present both as their own, do not merge them.
- Henderson's experiment is TRPO on HalfCheetah with 10 seeds split 5/5; the t and p values are over the entire training distribution (per the caption). Do not generalise the size of the effect to all of deep learning.
- Raff (2019) numbers are as reported by Pineau et al.; Raff was not read.
- The checklist figure was not read; quote only the checklist items that appear in Pineau's text.
- MLflow docs are a living source; pin to v3.15.2. The Git branch tag is only for MLflow Projects; the commit tag is set when run from a Git repository.
- The 1.96 interval is a normal approximation; say so.
- Our example's A/B configurations and seeds are synthetic; the seed effects are a toy illustration, not a measurement of real models. We did not cherry-pick seed 0; Part 1 also reports the range over all 20 seeds.
- Do not claim that MLflow logs the data bytes with `log_input`; it logs dataset metadata and a digest (MetaDataset logs no data).
