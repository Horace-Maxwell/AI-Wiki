# model-rollback — fact sheet (batch 018)

## Scope

**This article answers:** what a model rollback is (returning production to a previous known-good model version), why it is the standard first mitigation for a bad release, what must be versioned and restored together (model weights, feature transforms and preprocessing, decision thresholds, feature schema, and the configuration that ties them), how rollback differs from roll-forward (shipping a fix), why rollback is not a time machine for stateful systems (decisions and predictions already written, caches, embeddings written into indexes, downstream consumers and feedback loops), how to trigger rollback automatically, and why rollback must be practised. A synthetic fraud-scoring service shows a model-only rollback failing, an atomic bundle rollback working, an automated trigger, the rows written by the bad version, an embedding index that a rolled-back encoder cannot search, and the cost of rolling forward instead.

**Neighbouring topics (catalogue IDs):**
- Published, link: `model-registry` (versions, aliases, promotion gate; its toy already rolls an alias back after a live alarm — do not repeat that; this article builds on it), `deployment-strategies` (rolling, blue/green, staged rollouts), `canary-shadow` (detecting a bad version early), `model-serving`, `ml-lifecycle`, `training-pipelines`, `feature-stores` (training–serving consistency), `data-pipelines` (schemas, skew), `data-versioning`, `experiment-tracking`, `vector-databases`.
- Batch-018 siblings or later, inline code only: `ml-monitoring` (what signals and alerts), `concept-drift`, `data-drift`, `ml-incident-response`, `ml-ci-cd`, `ml-testing`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sre-book-introduction-scoped-018` (new) | Benjamin Treynor Sloss (ed. Betsy Beyer), "Introduction", chapter 1 of Google's *Site Reliability Engineering* (O'Reilly, 2016), web edition at sre.google/sre-book/introduction/ (footer © 2017, CC BY-NC-ND 4.0). HTML fetched 2026-12-04, converted to text, whole chapter read: sysadmin approach, Google's approach, tenets (durable focus on engineering, maximum change velocity without violating the SLO and error budgets, monitoring, emergency response incl. playbooks ~3× MTTR, change management, demand forecasting, provisioning, efficiency), end of the beginning. Cited by section heading. |
| `sre-workbook-config-design-scoped-018` (new) | Štěpán Davidovič with Niall Richard Murphy, Christophe Kalt, Betsy Beyer, "Configuration Design and Best Practices", chapter 14 of *The Site Reliability Workbook* (O'Reilly), web edition sre.google/workbook/configuration-design/ (footer © 2018, CC BY-NC-ND 4.0). HTML fetched and read in full (list items lost in my text conversion were not recovered): introduction, philosophy (user-centric configuration, mandatory vs optional questions, dynamic defaults, power users), mechanics (separate configuration and resulting data, tooling, ownership and change tracking, safe configuration change application), conclusion, footnotes 1–8. |
| `sre-workbook-incident-response-scoped-018` (new) | Jennifer Mace, Jelena Oertel, Stephen Thorne, Arup Chakrabarti, with Jian Ma and Jessie Yang, "Incident Response", chapter 9 of *The Site Reliability Workbook*, web edition sre.google/workbook/incident-response/ (footer © 2018). Read: introduction, Incident Management at Google (ICS, 3Cs, main roles), Case Study 1 (Google Home; version 1.88 rollout paused at 25% and later reaching 100%), Case Study 2 (GKE CreateCluster: timeline, review, generic mitigations such as rollback and drain, "mitigate first"). Not read: case studies 3–4, Putting Best Practices into Practice beyond the drill paragraph. |
| `sre-workbook-canarying-scoped-018` (reuse, unchanged row) | Re-fetched 2026-12-04 and re-read for this topic: release engineering intro (difficulty of rolling back without automation), Balancing Release Velocity and Reliability (majority of incidents triggered by binary or config pushes; smaller release artifacts are cheaper to roll back), A Roll Forward Deployment Versus a Simple Canary Deployment (no rollback option forces patch-and-redeploy during the outage; canary bad → pause and roll back), Minimizing Risk to SLOs (5% × 20% = 1%; detection and rollback times), Before/After Evaluation Is Risky (how quickly can we revert), Dependencies and Isolation, Blue/Green Deployment (rollback is reversing the router change), Traffic Teeing (shared cache). |
| `breck-ml-test-score-2017-scoped-017` (reuse, unchanged row) | Google-hosted PDF re-downloaded 2026-12-04; re-read Infra 6 (model–server mismatch: older server cannot load model needing Op0.2; test loading in production binaries), Infra 7 (quick, safe rollback; practise in normal times), §V opening (rolling back the learned model rather than code is unique to ML), Monitor 3 (training–serving skew). |
| `sculley-hidden-debt-2015-scoped-017` (reuse, unchanged row) | NeurIPS PDF re-downloaded 2026-12-04; re-read §2 (entanglement and CACE; correction cascades; undeclared consumers), §3 unstable data dependencies (versioned copy of a signal; staleness cost), §4 direct and hidden feedback loops, §6 configuration debt (principles: diff two configurations, review and check in), §7 fixed thresholds in dynamic systems. |
| `shen-backward-compatible-2020-scoped-018` (new) | Y. Shen, Y. Xiong, W. Xia, S. Soatto, "Towards Backward-Compatible Representation Learning", CVPR 2020 (oral, per arXiv comments), arXiv:2003.11942v3 (6 Jan 2021), pdftotext. Read: abstract, Fig. 1 caption, §1 (gallery, indexing, backfilling/re-indexing, footnote on photo apps), related work (§1.1), §2.1 problem formulation, §2.2 compatibility criterion (Eqs. 1–2), §2.3 naive l2 baseline and backfilled paragon, §2.4 BCT influence loss (Eq. 8), §4 discussion (accuracy gap). Not read: §2.5 onward details, §3 experiments and tables. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): SRE book ch. 8 Release Engineering beyond its single rollback sentence (existing row `sre-book-release-engineering-scoped-018` exists but is not cited here); SRE book ch. 14 Managing Incidents and ch. 13 Emergency Response were skimmed for "roll back" mentions only and are not cited; MLflow docs (the `model-registry` article covers aliases); Kubernetes rollout docs; any vendor rollback documentation; Bansal et al. 2019 on backward compatibility for human–AI teams (named in Shen's references only).

## Key claims

1. Google SRE reports that roughly 70% of outages are due to changes in a live system; its change-management best practices are progressive rollouts, quickly and accurately detecting problems, and rolling back changes safely when problems arise, all automated. [SRE Intro "Change Management"]
2. Reliability depends on mean time to repair; humans add latency, and recorded playbooks gave roughly a 3× MTTR improvement over improvising. [SRE Intro "Emergency Response"]
3. The SRE Workbook says that in Google's experience a majority of incidents are triggered by binary or configuration pushes. [Workbook ch. 16 "Balancing Release Velocity and Reliability"]
4. Smaller, self-contained release artifacts are cheaper and easier to roll back; automation removes the difficulty of rolling back. [Workbook ch. 16 intro and "Balancing…"]
5. Without the option to roll back to a known-good configuration, the best option is to find the defect, patch it and deploy a new version during the outage, which almost certainly prolongs user impact (the workbook's "roll forward" deployment). [Workbook ch. 16 "A Roll Forward Deployment Versus a Simple Canary Deployment"]
6. Impact on the error budget is proportional to the traffic exposed to the defect and to time: 20% errors on a 5% canary gives a 1% overall error rate. [Workbook ch. 16 "Minimizing Risk to SLOs and the Error Budget"]
7. In blue/green deployment rollback is a trivial reversal of the router change, at the cost of twice the resources. [Workbook ch. 16 "Blue/Green Deployment"]
8. Shared state undermines isolation: canary and control may share data stores and caches; a shared cache can inflate hit rates, and a canary's response can change a client's next request to the control. [Workbook ch. 16 "Dependencies and Isolation", "Traffic Teeing"]
9. A safe configuration change can be deployed gradually, can be rolled back, and rolls back automatically (or at least stops) if it leads to loss of operator control. [Workbook ch. 14 "Safe Configuration Change Application"]
10. Rolling back the offending configuration usually mitigates an outage faster than a temporary patch, in which there is inherently lower confidence. [Workbook ch. 14]
11. To roll forward and roll back, configuration must be hermetic; configuration that references data outside its versioned environment (e.g. a network filesystem) can be very hard to roll back. [Workbook ch. 14]
12. These principles apply equally to upgrading binaries and pushing new data sets. [Workbook ch. 14]
13. Versioning configuration and logging both edits and their application lets responders find the full set of changes, roll back confidently, and notify affected parties; tighter coupling between configuration and the software avoids configuring features that do not exist in the running version. [Workbook ch. 14 "Ownership and change tracking"]
14. Generic mitigations, such as rolling back a recent release or draining a region, can be applied before the root cause is known; they are blunt and can cause other disruption. In the GKE case, rolling back all images to a known good state after the cause was localised would have mitigated the incident by about 10 a.m. rather than about noon; tools for rollback should be built before incidents. [Workbook ch. 9 Case Study 2 review]
15. First responders should prioritise mitigation; customers care that errors stop, not whether the cause is understood. [Workbook ch. 9 Case Study 2 review]
16. In the Google Home case, a release was paused at 25%, restarted after a mitigation, and caused a larger outage on reaching 100% on a weekend; mitigation without root cause allowed the issue to recur. [Workbook ch. 9 Case Study 1]
17. Breck et al.: models should be quickly and safely rollable to a previous serving version; rollback is a key part of incident response and an emergency procedure that operators should practise in normal times. [Breck Infra 7]
18. A response unique to ML is rolling back the learned model rather than the system code. [Breck §V opening]
19. Model artifacts and serving binaries can mismatch: a model trained with a newer library operation may not load in an older server; test that models load and serve production inputs. [Breck Infra 6] (Implication for rollback: the older model must still load in the current server.)
20. Training and serving feature computations must agree (training–serving skew test). [Breck Monitor 3]
21. Sculley et al.'s CACE principle: changing anything changes everything; inputs, hyper-parameters, thresholds and data selection are entangled. [Sculley §2]
22. Undeclared consumers silently use a model's outputs, for example from files or logs, creating hidden coupling; changes to the model affect them in unintended ways. [Sculley §2]
23. Unstable input signals (from other models or lookup tables) can be frozen as versioned copies, at the cost of staleness and maintaining several versions. [Sculley §3]
24. Models that influence their own future training data create direct and hidden feedback loops. [Sculley §4]
25. Configuration (features used, data selection, pre- and post-processing) can exceed code in size; it should be easy to diff two models' configurations, and configurations should be reviewed and checked in. [Sculley §6]
26. Manually set decision thresholds may become invalid when a model is updated on new data. [Sculley §7]
27. Embedding models: updating the embedding model in a retrieval system normally requires recomputing all gallery embeddings with the new model ("backfilling"/re-indexing), because new embeddings cannot be compared directly with old ones; for large galleries this cost can be prohibitive. [Shen abstract, Fig. 1, §1 and footnote]
28. Shen et al. define backward compatibility as new-model queries against old-model gallery features being at least as accurate as old against old, and propose an influence loss using the old classifier (BCT); a naive l2 penalty toward old embeddings does not achieve compatibility, and BCT models still trail an unconstrained new model with full backfill. [Shen §2.2–2.4, §4]

## Equations

Bundle (our formalisation, combining the workbook's hermetic configuration and Sculley's configuration list):
$$B_k=(\phi_k,\;\theta_k,\;\tau_k,\;S_k),\qquad \hat y=\mathbf 1\big[f_{\theta_k}(\phi_k(x))\ge\tau_k\big]$$
φ: feature transform (with fitted statistics), θ: model weights, τ: decision threshold, S: feature schema. Rollback restores all four together.

Harm while a bad version serves (our model; proportional exposure as in the workbook's 5% × 20% example):
$$H\approx r\cdot\Delta\cdot(t_{\text{detect}}+t_{\text{mitigate}})$$
r: relevant events per minute (here fraud cases), Δ: per-event loss rate of the bad version relative to the good one (here the recall gap), t: minutes.

Trigger band (our choice: 4 binomial standard deviations):
$$\lvert\hat\pi_b-\pi_0\rvert>4\sqrt{\frac{\pi_0(1-\pi_0)}{n_b}}$$
π̂_b: flag rate in bucket b of n_b requests; π0: expected flag rate (0.10).

## Worked example (example.py; synthetic, seed 1802, < 1 s)

World: amount (lognormal), z ~ N(0,1), device risk score from an upstream service; fraud probability logistic in log(amount), z, device. Review capacity: flag the top 10%.
- v1 bundle: standardized raw dollars + z; threshold 0.397; validation flag 0.100, recall 0.331, precision 0.598.
- v2 bundle: standardized log dollars + z + device; threshold 0.574; validation flag 0.100, recall 0.419, precision 0.756.
- Live: device service down for 40% of requests and returns a "safe" default of −3:
  - v2 bundle: flag 0.057, recall 0.241, precision 0.749.
  - model-only rollback (v1 weights on v2 features; the scorer silently drops the extra column; v2 threshold): flag 0.053, recall 0.218, precision 0.724.
  - model + transform rolled back, v2 threshold kept: flag 0.047, recall 0.193, precision 0.733.
  - atomic v1 bundle: flag 0.099, recall 0.344, precision 0.613.
  - schema check: v1 expects (amount_std, z), v2 transform gives (log_amount_std, z, device) → refuse to load.
- Trigger: band 0.100 ± 0.038 on 5-minute buckets of 1000 requests (200/min); outage starts at minute 30; alarm at minute 40; v1 restored at minute 45 (2 min alert-to-action + 3 min rollout); 15 minutes on bad v2.
- Written by v2 in those 15 minutes: 3000 decisions; 258 differ from what v1 would have decided; fraud flagged by v1 but passed by v2: 97; flagged by v2 but passed by v1: 47; net missed 50.
- Embeddings (16-d items, v2 encoder = random rotation; 150 of 2000 items arrived while v2 served): v2/v2 recall@1 0.915; v1 encoder against v2 index 0.000; v1 encoder with old v1 snapshot 0.855 (150 items missing); snapshot plus re-embedding the new items 0.906.
- Rollback vs roll-forward: recall gap 0.098 × 34.1 fraud cases/min = 3.3 missed per minute; rollback 15 minutes exposure → about 50 missed; roll-forward with an assumed 240-minute fix-retrain-validate cycle → 250 minutes → about 833.

Interpretation: v2 is better offline, but its dependence on the device service makes it worse than v1 during the outage. Reverting only the weights or only weights plus transform leaves a mismatched threshold or feature space, giving fewer flags and lower recall than even bad v2; a schema check would refuse the model-only combination instead of silently serving it. The atomic bundle restores v1 behaviour. Rollback stops new harm but leaves 258 changed decisions and 50 net missed fraud cases to repair, and an embedding rollback needs the old index plus re-embedding of items written during v2. The 240-minute roll-forward time and all costs are invented to show proportionality.

## Exercises (with answers)

1. (Understanding) Why is rolling back usually preferred to patching forward during an incident? Answer: it returns to a known-good state in minutes with high confidence; a patch is new, untested under pressure, and takes time (workbook ch. 14 and 16). Roll-forward is right when rollback is impossible or unsafe (e.g. the old version cannot read data the new one wrote, or the old version has a known security bug).
2. (Hand calculation) A bad model misses 0.10 of 30 fraud cases per minute relative to the good model. Detection takes 12 minutes. Rollback takes 4 minutes; a roll-forward fix takes 180 minutes. Expected missed fraud? Answer: 3 per minute; rollback 3 × 16 = 48; roll-forward 3 × 192 = 576.
3. (Boundary/counterexample) A team rolls back the registry alias to v1 but leaves the feature store serving v2's log-transformed feature and the v2 threshold. What happens and how would you prevent it? Answer: v1 receives features it was not trained on and is compared with a threshold calibrated for another model; in the toy, flags fall to 0.053 and recall to 0.218. Prevent by versioning model, transform, threshold and schema as one bundle, checking the schema at load, and testing rollback (Breck Infra 7).
4. (Evidence judgment) After a rollback, dashboards are green. Is the incident over? Answer: no. Decisions written by the bad version (toy: 258 rows differ, 50 net missed fraud cases) remain; caches may keep serving them until expiry; downstream consumers and future training data may have absorbed them (Sculley: undeclared consumers, feedback loops). Re-score affected rows, purge caches, notify consumers, and exclude bad-version outputs from training.
5. (Transfer) A search team ships a new embedding encoder and re-embeds the whole index in place. Plan a rollback. Answer: keep the old index snapshot and encoder as part of the v1 bundle; log items written during v2 and re-embed them with v1 on rollback; or train the new encoder to be backward-compatible (BCT) so that old and new vectors can be compared; never roll back the query encoder alone (toy: recall 0.000).

## Chinese terminology

| English | Chinese |
|---|---|
| rollback / roll back | 回滚 |
| roll forward | 前滚（向前修复） |
| known-good version | 已知良好的版本 |
| bundle / release bundle | 发布包（捆绑包） |
| feature transform / preprocessing | 特征变换 / 预处理 |
| decision threshold | 决策阈值 |
| feature schema | 特征模式（schema） |
| hermetic configuration | 封闭（自包含）配置 |
| generic mitigation | 通用缓解措施 |
| mean time to repair (MTTR) | 平均修复时间（MTTR） |
| error budget | 错误预算 |
| blue/green deployment | 蓝绿部署 |
| alias | 别名 |
| cache, TTL | 缓存、生存时间（TTL） |
| backfill / re-index | 回填 / 重建索引 |
| backward-compatible representation | 向后兼容的表示 |
| embedding, index | 嵌入、索引 |
| undeclared consumer | 未声明的使用方 |
| feedback loop | 反馈回路 |
| training–serving skew | 训练–服务偏差 |
| trigger | 触发条件 |
| playbook | 应急手册 |

## Pitfalls for the writer

- The 70% figure is Google SRE's statement about Google's outages; do not generalise.
- "Roll forward" in the workbook means deploying a fix (or a new version) without a rollback option; do not attribute a formal definition.
- The bundle notation, harm formula and trigger band are ours.
- The toy's roll-forward time (240 min), costs, outage and thresholds are invented; only proportionality matters.
- Shen et al. concern visual embeddings; the rotation in our toy is an extreme stand-in for incompatible embedding spaces.
- The `model-registry` article already demonstrates an alias rollback after a live alarm; here the new points are bundling, state and triggers.
- Breck Infra 6 is about a new model not loading in an old server; for rollback we only infer the mirror case (old model must still load in a new server) — say "by the same logic".
