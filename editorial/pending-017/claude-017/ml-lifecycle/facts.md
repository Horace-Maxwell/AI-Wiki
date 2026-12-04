# ml-lifecycle — fact sheet (batch 017)

## Scope

**This article answers:** what the stages of a machine learning system are, from problem framing through data, training, evaluation and validation, deployment, monitoring and retraining, and why the loop never really ends; why ML systems accumulate maintenance costs that ordinary software does not (Sculley et al. 2015, "hidden technical debt"); how a production-readiness rubric turns this into concrete tests (Breck et al. 2017, the ML Test Score); how the older CRISP-DM process model described the same cycle for data mining (Wirth & Hipp, only as read); and how Google Cloud's public architecture document describes MLOps maturity levels 0–2 and retraining triggers. A toy simulation shows a deployed model decaying under drift and the cost trade-off between retraining too often and too rarely.

**Neighbouring topics (catalogue IDs):**
- Batch 017 MLOps group, unpublished (inline code with one-line pointers): `data-pipelines` (moving and transforming data into training and serving), `feature-stores` (one definition of each feature for training and serving), `data-versioning` (snapshotting datasets so runs can be reproduced), `experiment-tracking` (recording runs, parameters and metrics), `model-registry` (versioned trained models with their status), `training-pipelines` (automated, repeatable training runs).
- Later systems topics, unpublished (inline code): `ml-monitoring`, `data-drift`, `concept-drift`, `deployment-strategies`, `canary-shadow`, `model-rollback`, `ml-testing`, `ml-ci-cd`, `model-serving`, `cross-validation`, `data-leakage`, `slice-evaluation`.
- Published and linkable: `model-evaluation`, `train-test-splits`, `hyperparameter-search`, `git-reproducibility`, `notebook-practice`, `domain-adaptation`, `online-learning`, `overfitting`, `randomized-experiments`, `contextual-bandits`, `logistic-regression`, `uncertainty-calibration` is a sibling 017 draft (inline code until published).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `sculley-hidden-debt-2015-scoped-017` | D. Sculley, G. Holt, D. Golovin, E. Davydov, T. Phillips, D. Ebner, V. Chaudhary, M. Young, J.-F. Crespo, D. Dennison, "Hidden Technical Debt in Machine Learning Systems", NeurIPS 2015 (NIPS 28) proceedings PDF from papers.nips.cc, 9 pp., pdftotext. Read all of pp. 1–8: abstract, §1–§9 (boundary erosion: entanglement/CACE, correction cascades, undeclared consumers; data dependencies; feedback loops; anti-patterns incl. Fig. 1, glue code, pipeline jungles, dead experimental codepaths, abstraction debt, smells; configuration debt; changes in the external world: fixed thresholds, monitoring and testing; other debt areas; conclusions). Not read: acknowledgments and references beyond spot checks. |
| `breck-ml-test-score-2017-scoped-017` | E. Breck, S. Cai, E. Nielsen, M. Salib, D. Sculley, "The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction", Google-hosted PDF (10 pp., PDF created 15 Dec 2017); its footnote says it was published in Proceedings of IEEE Big Data 2017 (ref. [7]). pdftotext. Read pp. 1–8: abstract, §I (incl. survey of several dozen teams), §II Data 1–7 and Table I, §III Model 1–7 and Table II, §IV Infra 1–7 and Table III, §V Monitor 1–7 and Table IV, §VI scoring and Table V, §VII.A–D interview findings (36 teams, Fig. 4 caption). Not read: §VII.E onward, §VIII, references. Fig. 4 bar values not read. |
| `google-cloud-mlops-ct-scoped-017` | Google Cloud Architecture Center, "MLOps: Continuous delivery and automation pipelines in machine learning" (authors listed: Jarek Kazmierczak, Khalid Salama, Valentín Huerta; contributor Sunil Kumar Jang Bahadur). Page states "Last reviewed 2024-08-28 UTC"; fetched 2026-12-03 and read in full as HTML text: intro, DevOps vs MLOps, data science steps, level 0 (characteristics, challenges), level 1 (characteristics, data and model validation, feature store, metadata, pipeline triggers, challenges), level 2 (components, stages, CI, CD). The figures were not viewed (captions only). It is a living page: content may change after the reviewed date. |
| `wirth-hipp-crisp-dm-2000-scoped-017` | R. Wirth, J. Hipp, "CRISP-DM: Towards a Standard Process Model for Data Mining", 11-page PDF hosted on a University of Bologna course page (the PDF itself prints no venue or year; it is commonly cited as a 2000 conference paper, which was not verified). pdftotext. Read pp. 1–6: abstract, §1, §2, §3.1 (four-level hierarchy), §3.2 (six phases, Figs. 2–3, cyclic outer circle, phase descriptions). Not read: §4 case study onward. The CRISP-DM 1.0 step-by-step guide was not read. |

Not read (cited only as reported): Cunningham 1992 (technical-debt metaphor, as reported by Sculley), Zinkevich's "Rules of ML", Hendrycks & Dietterich, TFX papers, the "High Interest Credit Card" workshop paper (referenced by the Google page).

## Key claims

1. Sculley et al. argue that developing and deploying ML systems is relatively fast and cheap but maintaining them over time is difficult and expensive, and they use Ward Cunningham's 1992 technical-debt metaphor (as they report it) to describe this. [Sculley §1, p. 1]
2. ML systems have all the maintenance problems of ordinary code plus ML-specific ones; this debt exists at the system level rather than the code level, so code-level remedies such as refactoring are not enough. [Sculley §1, p. 1]
3. Entanglement and the CACE principle ("Changing Anything Changes Everything"): changing the distribution of one input feature, adding or removing a feature, or changing hyperparameters, sampling or thresholds can change how the model uses all other features. [Sculley §2, p. 2]
4. Correction cascades (a model for problem A′ learned on top of model ma) and undeclared consumers (other systems silently using a model's output) create hidden couplings that make even improvements expensive or harmful. [Sculley §2, p. 2]
5. Data dependencies cost more than code dependencies because there are few static-analysis tools for them; unstable inputs (signals produced by other models or other teams) and underutilized inputs (legacy, bundled, ε-features, correlated features) add risk; mitigations include versioned copies of signals and regular leave-one-feature-out evaluations. [Sculley §3, pp. 3–4]
6. Live systems often influence their own future training data (direct feedback loops) or interact with other systems through the world (hidden feedback loops). [Sculley §4, p. 4]
7. Only a small fraction of a real-world ML system is ML code; Fig. 1 shows the surrounding infrastructure (configuration, data collection, feature extraction, data verification, serving, monitoring and more) as much larger. A mature system might be at most 5% ML code and at least 95% glue code. [Sculley §5, Fig. 1, p. 4; p. 5]
8. Other anti-patterns: pipeline jungles in data preparation, dead experimental codepaths (the paper cites Knight Capital's loss of $465 million in 45 minutes, "apparently" caused by obsolete experimental code), abstraction debt, and smells such as plain-old-data types, multiple languages and prototypes used as production. [Sculley §5, p. 5–6]
9. Configuration can exceed code in line count; good configuration should be easy to diff, hard to get wrong, automatically checkable, and code-reviewed and checked in. [Sculley §6, p. 6]
10. The external world is rarely stable: manually set decision thresholds go stale when models update, and unit and end-to-end tests are not enough; live monitoring with automated response is needed. [Sculley §7, p. 7]
11. Starting points for monitoring: prediction bias (the distribution of predicted labels should match observed labels; a useful diagnostic though a null model passes it), action limits, and upstream producers that meet service-level objectives. [Sculley §7, p. 7]
12. Further debt areas: data testing debt, reproducibility debt, process-management debt with many models, and cultural debt; teams should reward deleting features and reducing complexity as much as accuracy gains. [Sculley §8, pp. 7–8]
13. Technical debt has no strict metric; useful questions include how easily a new approach can be tested at full scale and what the transitive closure of all data dependencies is. Research gains that add massive complexity for a tiny accuracy benefit are "rarely wise practice". [Sculley §9, p. 8]
14. Breck et al. present 28 actionable tests and monitoring needs in four sections of seven (data, model development, ML infrastructure, monitoring), based on Google production systems; generic software practices such as unit-test coverage are assumed and not included. [Breck abstract and §I, p. 1; Tables I–IV, pp. 2–6]
15. In a survey of several dozen Google teams, none of the tests was implemented by more than 80% of teams, while most tests had a nonzero score for at least half the teams. [Breck §I, p. 1]
16. They frame training as compilation whose source is both code and data: training data needs testing like code, and a trained model needs production practices like a binary (debuggability, rollbacks, monitoring). [Breck §I, p. 1]
17. Example tests: feature expectations captured in a schema (Data 1); offline proxy metrics correlate with online impact (Model 2); the impact of model staleness is known, e.g. via small A/B tests with older models (Model 4); a simpler model is not better (Model 5); quality is sufficient on important data slices (Model 6); training is reproducible (Infra 1); quality is validated before serving (Infra 4); canary before serving (Infra 6); models can be rolled back quickly and safely (Infra 7). [Breck §II–IV, pp. 2–6]
18. Monitoring tests: dependency changes notify the team; data invariants hold for inputs; training and serving features compute the same values (training/serving skew); models are not too stale; models are numerically stable; computing performance has not regressed; prediction quality on served data has not regressed. [Breck §V, Table IV, pp. 6–7]
19. Validation data is always older than live serving data, so pre-launch quality is only an estimate; alert thresholds need tuning to balance false positives and false negatives, and both dramatic and slow-leak regressions should be caught. [Breck §V Monitor 2 and Monitor 7, pp. 6–7]
20. Scoring: half a point per test done manually with results documented and distributed, a full point if run automatically and repeatedly; sum per section; the final ML Test Score is the minimum of the four section scores. [Breck §VI.A, p. 7]
21. Interpretation (Table V): 0 = more of a research project; (0, 1] = not totally untested but possibly serious holes; (1, 2] = first pass at productionization; (2, 3] = reasonably tested; (3, 5] = strong automated testing and monitoring, appropriate for mission-critical systems; > 5 = exceptional. [Breck Table V, p. 8]
22. In structured interviews with 36 Google teams, training/serving skew (Monitor 3) was described as perhaps the most important and least implemented test; integration testing (Infra 3) had much lower adoption than most. [Breck §VII, pp. 8–9]
23. Google Cloud's page defines MLOps as an ML engineering culture and practice aiming to unify ML system development (Dev) and operation (Ops), advocating automation and monitoring at all steps. [GCP intro]
24. It lists ML steps after defining the business use case and success criteria: data extraction, data analysis, data preparation, model training, model evaluation, model validation, model serving and model monitoring; the level of automation of these steps defines maturity. [GCP "Data science steps for ML"]
25. Compared with DevOps, CI also tests data, schemas and models; CD delivers a training pipeline that deploys another service; continuous training (CT) is new and unique to ML. [GCP "DevOps versus MLOps"]
26. Level 0 (manual): script- and notebook-driven steps, hand-off between data scientists and engineers (which can lead to training–serving skew), a new model version only a couple of times per year, no CI or CD, and no active performance monitoring. [GCP "MLOps level 0"]
27. Level 1 (ML pipeline automation): continuous training of the model in production on fresh data, the same pipeline in experimentation and production, automated data validation (schema skews stop the pipeline; value skews trigger retraining) and model validation (compare with the current model, check segments, check serving compatibility), optional feature store and metadata store. [GCP "MLOps level 1"]
28. Retraining triggers listed: on demand, on a schedule, on availability of new training data, on model performance degradation, and on significant changes in data distributions; retraining frequency also depends on how fast data patterns change and how expensive retraining is. [GCP "ML pipeline triggers"]
29. Level 2 (CI/CD pipeline automation) adds source control, test and build services, deployment services, a model registry, a feature store, an ML metadata store and a pipeline orchestrator; data analysis and model analysis remain manual. Teams need not move all processes from one level to the next at once. [GCP "MLOps level 2"]
30. CRISP-DM organizes a data mining project into six phases — business understanding, data understanding, data preparation, modeling, evaluation, deployment — whose order is not strict; the outer circle shows that data mining is not finished once a solution is deployed. [Wirth & Hipp §3.2, Fig. 2, p. 4]
31. CRISP-DM is a four-level hierarchy (phases, generic tasks, specialized tasks, process instances); backtracking between tasks is expected; the deployment phase includes a task to plan monitoring and maintenance. [Wirth & Hipp §3.1, p. 3; Fig. 3, p. 6]

## Equations

Symbols: weeks t = 1…W; N labelled predictions per week; acc_t(π) the accuracy in week t under policy π; R(π) number of retrains; C cost of one retrain in error units; c_j ∈ {0, ½, 1} the points for test j; a the true accuracy.

$$\mathrm{cost}(\pi)=\sum_{t=1}^{W}N\big(1-\mathrm{acc}_t(\pi)\big)+C\,R(\pi)$$

$$s_{\text{area}}=\sum_{j=1}^{7}c_j,\quad c_j\in\big\{0,\tfrac12,1\big\},\qquad \text{score}=\min\big(s_{\text{data}},s_{\text{model}},s_{\text{infra}},s_{\text{monitor}}\big)$$

$$d_t=\frac{\lvert\bar x_{1,t}-\bar x_{1,\text{ref}}\rvert}{s_{1,\text{ref}}}$$

$$\text{retrain after week }t\quad\text{if}\quad \mathrm{acc}_t<\mathrm{acc}_{\text{ref}}-\delta$$

$$\operatorname{se}=\sqrt{\frac{a(1-a)}{N}}$$

The cost formula and the drift statistic are the example's own toy definitions, not from the sources. The score formula restates Breck §VI.A. se is the binomial standard error of a weekly accuracy estimate (standard statistics, used here to explain alarm noise).

## Worked example (example.py, numpy only, about 0.15 s)

Toy world (synthetic): 2-D inputs; each week the input mean moves by 0.03 along x₁ (covariate drift) and the true decision boundary rotates by 0.02 rad (concept drift); labels are noisy (logistic with slope 3). A logistic-regression model is trained on 2000 labelled examples from week −1; each week it serves 1000 predictions whose labels arrive at the end of the week. Retraining uses the last two weeks of labelled data. Policies: never; every 13, 4 or 1 weeks; or retrain when the week's accuracy falls more than δ = 1, 3 or 5 points below a reference accuracy measured on 1000 held-out examples right after each training. A retrain after the last week is not counted. All policies see the same weekly traffic (fixed seed; held-out checks use a separate random stream).

Printed numbers to quote:
- Never retrained: week 0 accuracy 0.851 (input shift 0.08 sd); week 12: 0.813 (0.39); week 25: 0.785 (0.83); week 38: 0.730 (1.20); week 51: 0.637 (1.55).
- never: retrains 0, mean accuracy 0.768, worst week 0.637, errors 12048.
- every 13 weeks: 3, 0.832, 0.791, 8761.
- every 4 weeks: 12, 0.839, 0.807, 8390.
- every week: 51, 0.841, 0.807, 8267.
- alarm at −1 pt: 11, 0.836, 0.800, 8526; alarm weeks [4, 18, 24, 25, 26, 29, 31, 33, 34, 48, 49].
- alarm at −3 pt: 3, 0.827, 0.771, 9021; alarm weeks [12, 24, 46].
- alarm at −5 pt: 2, 0.816, 0.725, 9577; alarm weeks [18, 46].
- Total cost, C = 50: never 12048, every 13 weeks 8911, every 4 weeks 8990, every week 10817, −1 pt 9076, −3 pt 9171, −5 pt 9677 → cheapest every 13 weeks.
- C = 300: 12048, 9661, 11990, 23567, 11826, 9921, 10177 → cheapest every 13 weeks.
- C = 1500: 12048, 13261, 26390, 84767, 25026, 13521, 12577 → cheapest never.

Readings: without retraining, accuracy falls from 0.851 to 0.637 over a year while the input-shift statistic grows to 1.55 sd. Retraining every week gives the best accuracy (0.841) but 51 retrains. Which policy is cheapest depends on C: a slow schedule wins at C = 50 and 300, never retraining wins at C = 1500. With weekly accuracy near 0.84 and N = 1000, se = √(0.84·0.16/1000) ≈ 0.0116, so a 1-point threshold sits inside the noise and fires 11 times, including weeks 24, 25 and 26 in a row; a 5-point threshold waits until the worst week is 0.725. In this toy the drift is steady, so a schedule matched to it does as well as a reactive alarm; an alarm reacts only after damage. These are toy numbers.

## Exercises (with answers)

1. **Understanding.** A team improves an upstream feature so it is better calibrated. Their downstream model's accuracy drops. How can a fix make things worse? — Answer: The downstream model had fitted itself to the old, mis-calibrated signal; an unannounced "improvement" to an unstable data dependency changes its inputs (Sculley §3's example). CACE: changing one input changes how all inputs are used. Mitigations: versioned copies of signals, dependency-change notifications (Breck Monitor 1).
2. **Hand calculation.** (i) A system's section scores are data 3.5, model 2.0, infra 4.0, monitoring 1.0. What is its ML Test Score and how is it read? (ii) Using the example's numbers, compute the total cost of retraining every 4 weeks when C = 300. — Answers: (i) min = 1.0, band (0, 1]: not totally untested, but there may be serious holes in reliability. Raising data or infra further does not raise the score; monitoring is the bottleneck. (ii) 8390 + 300 × 12 = 11990, matching the program.
3. **Boundary / counterexample.** Why does the −1 point alarm fire 11 times, three weeks in a row at weeks 24–26? — Answer: Weekly accuracy on 1000 examples has standard error about √(0.84 × 0.16 / 1000) ≈ 0.012, larger than the 0.01 threshold, and the reference is itself estimated from 1000 held-out points. Normal sampling noise trips the alarm. Breck §V: thresholds need tuning to balance false positives and false negatives.
4. **Transfer / method choice.** In a credit model, whether a loan defaults is known only after 12 months. Can you use the accuracy alarm? What would you monitor? — Answer: Not directly: labels arrive too late. Monitor inputs (schema and data invariants, distribution statistics such as the example's d_t, training/serving skew), prediction bias against early proxies, and model age (Breck Monitor 2–4; Sculley §7; the GCP page lists data-distribution changes as a trigger). Decide the schedule from an age-versus-quality curve measured on past data (Breck Model 4).
5. **Evidence judgment.** A new model has 1% better offline AUC on last quarter's test set. Is that enough to replace the production model? — Answer: No. Check that offline metrics track online impact (Breck Model 2), compare on important slices (Model 6; global gains can hide a 50% drop for one country), validate before serving and canary (Infra 4, Infra 6; GCP level 1 model validation and online A/B or canary), and keep rollback ready (Infra 7). Also weigh added complexity (Sculley §9).

## Chinese terminology

| English | 中文 |
|---|---|
| machine learning lifecycle | 机器学习系统生命周期 |
| problem framing | 问题定义 |
| technical debt / hidden technical debt | 技术债 / 隐性技术债 |
| entanglement; CACE principle | 纠缠；CACE 原则（改动任何一处都会改变一切） |
| correction cascade | 修正级联 |
| undeclared consumer | 未声明的使用方 |
| data dependency (unstable / underutilized) | 数据依赖（不稳定的 / 利用不足的） |
| feedback loop (direct / hidden) | 反馈回路（直接 / 隐性） |
| glue code | 胶水代码 |
| pipeline jungle | 流水线丛林 |
| dead experimental codepath | 废弃的实验代码路径 |
| configuration debt | 配置债 |
| prediction bias | 预测偏差 |
| action limit | 动作上限 |
| training–serving skew | 训练–服务偏差 |
| model staleness | 模型陈旧 |
| schema / data validation | 模式（schema）/ 数据校验 |
| canary | 金丝雀发布 |
| rollback | 回滚 |
| continuous integration / delivery / training (CI / CD / CT) | 持续集成 / 持续交付 / 持续训练 |
| MLOps maturity level | MLOps 成熟度级别 |
| ML pipeline / orchestrator | 机器学习流水线 / 编排器 |
| model registry | 模型注册表 |
| feature store | 特征存储 |
| metadata store | 元数据存储 |
| retraining trigger | 重新训练触发条件 |
| covariate shift / concept drift / data drift | 协变量偏移 / 概念漂移 / 数据漂移 |
| ML Test Score | ML 测试评分（ML Test Score） |
| CRISP-DM | CRISP-DM（跨行业数据挖掘标准流程） |

## Pitfalls for the writer

- Sculley's 5%/95% is phrased as "might end up being (at most) 5% ... (at least) 95% glue code" — a rough illustration, not a measurement. Do not state "ML code is 5% of every system".
- Knight Capital: the paper says "apparently" because of obsolete experimental codepaths; keep the hedge, and it is the paper's citation, not our claim.
- Breck's 28 tests and scoring come from Google's experience; the "80%" fact is a survey statement, not a benchmark.
- The Google Cloud page is a vendor architecture document, last reviewed 2024-08-28; present its levels as one public framing, not a standard.
- CRISP-DM: only the Wirth & Hipp overview was read; do not describe the full 1.0 guide's tasks in detail. Its venue/year were not verified from the PDF.
- The toy simulation's "cheapest policy" depends on C and the drift pattern; do not generalize. In this run a fixed schedule beat the alarm rules for C = 50 and 300.
- Do not say continuous training is always better; GCP says frequency depends on how fast patterns change and on cost.
- "MLOps level 0/1/2" are Google's labels; other maturity models exist (not read; do not name them).
