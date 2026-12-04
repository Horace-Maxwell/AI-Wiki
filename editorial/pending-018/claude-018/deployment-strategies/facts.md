# deployment-strategies — fact sheet (batch 018)

## Scope

**This article answers:** what the main ways are to put a new model (or service) version into production, and how they trade risk, cost and speed: recreate ("big bang"), rolling update, blue-green, canary and staged rollouts, shadow traffic (teeing), A/B tests and interleaving, and feature flags; what is special about ML models (silent quality failures, serving/model mismatches, staleness, delayed labels); how to pick among them.

**Neighbouring topics (catalogue IDs):**
- Published, linkable: `model-serving` (already introduces canaries, shadow traffic, TF-Serving version transitions and rollback; do not repeat its fan-out/queue material or its 5%/1%/shadow rollout simulation), `model-registry` (which version should serve), `training-pipelines`, `ml-lifecycle`, `inference-latency`, `randomized-experiments` (A/B tests as RCTs, A/A tests), `statistical-power`, `multiple-testing`, `hypothesis-testing`, `multi-armed-bandits`, `learning-to-rank` (interleaving context), `feature-stores`.
- Unpublished (inline code only): `canary-shadow` (the statistics of canary analysis and shadow mode in depth: this article only names canary analysis and shadowing as items on the menu), `model-rollback`, `ml-monitoring`, `data-drift`, `concept-drift`, `ml-testing`, `ml-ci-cd`, `ml-observability`, `slice-evaluation`.
- Not covered: service meshes and specific progressive-delivery products, database schema migrations in depth, mobile app store staged rollouts beyond one sentence.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sre-book-release-engineering-scoped-018` (new) | D. McNutt, "Release Engineering", ch. 8 of *Site Reliability Engineering* (Google, O'Reilly; web edition page footer © 2017, CC BY-NC-ND 4.0), https://sre.google/sre-book/release-engineering/. Fetched the HTML and read the whole chapter text: intro, The Role of a Release Engineer, Philosophy (self-service, high velocity, hermetic builds, enforcement of policies), Continuous Build and Deployment (building, branching, testing, packaging, Rapid, deployment), Configuration Management, Conclusions. Bibliography entries not followed. |
| `sre-book-reliable-launches-scoped-018` (new) | R. Singh and S. Kirsch with V. Rau, "Reliable Product Launches at Scale", ch. 27 of the same book, https://sre.google/sre-book/reliable-product-launches/. Read: chapter opening (NORAD Tracks Santa, definition of a launch, up to 70 launches per week), Launch Coordination Engineering, Rollout Planning, Selected Techniques for Reliable Launches (Gradual and Staged Rollouts; Feature Flag Frameworks; Dealing with Abusive Client Behavior; Overload Behavior and Load Tests). Not read: The Role of the Launch Coordination Engineer, Setting Up a Launch Process, the launch checklist sections before Rollout Planning, Development of LCE beyond its first paragraphs, Conclusion. |
| `sre-workbook-canarying-scoped-018` (new) | A. Warner and Š. Davidovič (with A. Hidalgo, B. Beyer, K. Smith, M. Duftler), "Canarying Releases", ch. 16 of *The Site Reliability Workbook* (Google, O'Reilly; page footer © 2018), https://sre.google/workbook/canarying-releases/. Read the whole chapter text incl. footnotes 1–8 (figures only through captions). Shared with `canary-shadow`. |
| `k8s-deployment-docs-2b91a64-scoped-018` (new) | Kubernetes website repository at commit 2b91a642323ed049b339f6852f176d83fa771fd1 (committed 2026-08-16, "Add tutorial for deploying a canary release"): `content/en/docs/concepts/workloads/controllers/deployment.md` (1,378 lines) and `content/en/docs/tutorials/stateless-application/canary-deployment.md` (418 lines). Deployment page read: overview, Use Case, Updating a Deployment (incl. 25% defaults and the 3-replica walkthrough), terminating-Pod note, Rollover, Rolling Back (incl. the stuck-rollout note and `kubectl rollout undo`), Proportional scaling, start of Pausing, Deployment status (progressing, complete, failed), Operating on a failed deployment, Clean up Policy, Canary deployments, Strategy (Recreate, Rolling Update, Max Unavailable, Max Surge), Progress Deadline Seconds, Min Ready Seconds, Terminating Pods, Revision History Limit, Paused. Not read in detail: Creating a Deployment, Label selector updates, Pod Template/Replicas/Selector spec sections, YAML examples. Canary tutorial read in full except the YAML bodies and the cleanup section. |
| `kohavi-controlled-experiments-2009-scoped-017` (existing row, reused unchanged) | For this topic read: §3 pp. 149–150; §3.1 pp. 150–151; §3.2 pp. 151–152 and §§3.2.1–3.2.2 p. 153; §3.5.1–3.5.3 pp. 156–157; §3.6 pp. 157–158; §4.3 pp. 162–163; §5 intro and §5.1–5.1.2 pp. 163–166; §6.2.1–6.2.5 pp. 174–175. Not read: §2 examples, §4.1–4.2, §5.2–5.3, §6.1, §6.3. |
| `breck-ml-test-score-2017-scoped-017` (existing row, reused unchanged) | For this topic read: abstract and §I (p. 1); Model 2 and Model 4 (p. 3); Infra 6 with Fig. 2 and Infra 7 (p. 5); Monitor 6 and Monitor 7 (p. 7). |
| `radlinski-interleaving-2008-scoped-018` (new) | F. Radlinski, M. Kurup, T. Joachims, "How Does Clickthrough Data Reflect Retrieval Quality?", CIKM '08 (Napa Valley, 26–30 Oct 2008), author PDF on cs.cornell.edu, 6 pp., read as pdftotext: abstract, §1, §2 start, §5 (5.1 Balanced Interleaving with Algorithm 1, 5.2 Team-Draft Interleaving with Algorithm 2, 5.3 setup, 5.4 results incl. Tables 3–4 text), §6 start, §7 summary. Not read: §3–4 (absolute metrics study) in detail, references. |

Not read: Humble and Farley's *Continuous Delivery* (only cited by the workbook), PlanOut/Gertrude papers, Kohavi et al.'s later book, Chapelle et al. 2012 interleaving study, Argo Rollouts/Flagger or service-mesh docs, the Kubernetes API reference.

## Key claims

1. Release engineering covers building and delivering software; reliable services need releases that are reproducible and automated. [sre-rel §intro]
2. Google's release engineers and SREs jointly develop strategies for canarying changes, pushing releases without interrupting services, and rolling back features that show problems. [sre-rel §The Role of a Release Engineer]
3. Frequent releases mean fewer changes between versions, which makes testing and troubleshooting easier; some teams deploy every build that passes all tests ("Push on Green"). [sre-rel §High Velocity]
4. A typical Rapid release creates a branch, builds and tests, then makes artefacts available for system tests and canary deployments, which start a few production jobs after system tests. [sre-rel §Rapid]
5. Sisyphus can update all jobs at once or roll out over successive clusters over several hours; the deployment process is fitted to the risk profile: hourly automatic pushes in pre-production, starting in one cluster and expanding exponentially for large user-facing services, and spreading over several days across regions for sensitive infrastructure. [sre-rel §Deployment]
6. Packages carry labels such as dev, canary or production; applying a label to a new package moves it from the old one. Binary and configuration can be packaged separately so a flag change can ship without a new binary. [sre-rel §Packaging, §Configuration Management]
7. In Google's experience a majority of incidents are triggered by binary or configuration pushes. [workbook §Balancing Release Velocity and Reliability]
8. Feature-flag or experiment frameworks separate feature launches from binary releases: features in one binary can be enabled one at a time and selectively disabled. [workbook §Separating Components That Change at Different Rates]
9. Canarying is a partial and time-limited deployment of a change and its evaluation, used to decide whether to proceed; the part receiving the change is the canary, the rest the control; canarying is effectively an A/B testing process. [workbook §intro]
10. Test environments are not identical to production and tests do not cover all scenarios, so some defects reach production; if a release deploys instantly everywhere, defects do too. [workbook §What Is Canarying?]
11. Error-budget impact is directly proportional to the traffic exposed: a candidate failing 20% of requests served to a 5% canary gives a 1% overall error rate; the workbook assumes detection and rollback take about the same time with and without a canary. [workbook §Minimizing Risk to SLOs and the Error Budget]
12. Canary duration must fit release velocity (daily releases cannot have week-long canaries); run only one canary at a time to avoid contaminated signals; size, traffic volume, time of day (performance defects show under heavy load) and the metrics chosen all matter. [workbook §Choosing a Canary Population and Duration]
13. Before/after evaluation (replace everything, compare time periods) is risky because time is one of the biggest sources of change in metrics, e.g. weekday versus weekend. [workbook §Before/After Evaluation Is Risky]
14. A gradual canary uses several stages: a small first stage watched with the clearest signals (crashes, failed requests), then larger stages. [workbook §Use a Gradual Canary]
15. Blue/green keeps two instances, one serving and one ready; cutover needs no downtime and rollback is a reversal of the router change, but it uses twice the resources and, used alone, is effectively a before/after canary; splitting traffic between blue and green turns it into an A/B canary. [workbook §Blue/Green Deployment]
16. Traffic teeing copies traffic to the production system and a test deployment; production answers users and the copy's responses are discarded or compared; it is more complex to set up and can mislead in stateful systems, e.g. a shared cache inflates the hit rate. Artificial load gives code coverage but poor state coverage. [workbook §Traffic Teeing, §Artificial Load Generation]
17. Almost all Google service updates proceed gradually: a few machines in one datacenter, then all machines in that datacenter, then globally; the first stages are called canaries; tools observe new servers and automatically roll back if they fail the validation period. Android app versions can be rolled out to a growing percentage of installs. [sre-launch §Gradual and Staged Rollouts]
18. Google's feature-flag frameworks roll out many changes in parallel, ramp to a limited group (usually 1 to 10 percent), route by user, session, object or location, revert each change independently, and measure user impact; stateless services can scope a flag by a cookie hash range, stateful services by user or entity IDs. [sre-launch §Feature Flag Frameworks]
19. Shipping dormant client-side code that the server can switch on later makes aborting a launch easy: switch the feature off instead of shipping a new app version. [sre-launch §Dealing with Abusive Client Behavior]
20. A Kubernetes Deployment replaces old Pods with new ones using strategy Recreate (all existing Pods killed before new ones are created) or RollingUpdate (the default). [k8s §Strategy]
21. For RollingUpdate, maxUnavailable (default 25%, rounded down) and maxSurge (default 25%, rounded up) bound how far below and above the desired count Pods may go; both cannot be 0. With 4 replicas this gives between 3 and 5 Pods. [k8s §Updating a Deployment, §Max Unavailable, §Max Surge]
22. A rollout is triggered only when the Pod template changes; each one creates a new ReplicaSet and revision; `kubectl rollout undo` returns to the previous (or a given) revision; 10 old ReplicaSets are kept by default (`revisionHistoryLimit`), and setting it to 0 removes the ability to roll back. [k8s §Updating, §Rolling Back, §Revision History Limit]
23. The controller stops scaling up a bad rollout because of maxUnavailable; `progressDeadlineSeconds` (default 600) marks a stuck rollout as failed with reason ProgressDeadlineExceeded; `minReadySeconds` (default 0) sets how long a new Pod must be ready before it counts as available. [k8s §Rolling Back note, §Failed Deployment, §Progress Deadline Seconds, §Min Ready Seconds]
24. Kubernetes' canary pattern uses separate Deployments for stable and canary sharing a Service label; with 3 stable and 1 canary Pod about 25% of traffic reaches the canary, and 2 canary Pods give 40%; a Gateway API HTTPRoute can split traffic by weight (e.g. 90/10) independent of replica counts, or by header. [k8s-tutorial §Understanding, §Adjusting, §HTTPRoute]
25. In an A/B test users are randomly exposed to Control or Treatment and an Overall Evaluation Criterion (OEC) is compared; randomization establishes causality. [kohavi §3 pp. 149–150]
26. Minimum sample size per variant for 95% confidence and 80% power is about 16σ²/Δ²; because Δ is squared, a bug that drops the OEC by 20% is detected in 1/400th of the time planned for a 1% effect. [kohavi §3.2 p. 152, §3.2.2 p. 153]
27. Treatment ramp-up: start small (e.g. 0.1% → 0.5% → 2.5% → 10% → 50%), checking for egregious problems at each step; experimentation systems can auto-abort an underperforming treatment by setting its share to zero. [kohavi §3.5.1 p. 156, §6.2.2 pp. 174–175]
28. Running time relative to a 50/50 split is about 1/(4p(1−p)) for treatment share p; at 99%/1% the test runs about 25 times longer. [kohavi §6.2.4 p. 175]
29. Randomization must be unbiased, consistent per user across visits, and independent across experiments; hash-and-partition of user and experiment IDs meets this if the hash is good (in their tests only MD5 showed no correlations; SHA256 came close); monotonic ramp-up keeps earlier treatment users in treatment. [kohavi §5.1, §5.1.2 pp. 163–166]
30. Limitations of A/B tests include no explanation of "why", short- versus long-term effects, primacy and newness effects (run some tests for weeks), features must be implemented, and launch events that all users must see; run in multiples of a week because of day-of-week effects. [kohavi §3.6 pp. 157–158, §6.2.5 p. 175]
31. Interleaving: for two rankers, merge their result lists into one list shown to each user and credit clicks to the ranker that contributed each clicked result; Team-Draft Interleaving alternates picks like team captains, with a coin flip on ties. In an arXiv search-engine study, none of eight absolute usage metrics reliably reflected known quality differences at their sample sizes, while both interleaving methods inferred preferences in the correct direction in all comparisons (20 of 24 significant at 95%). [radlinski §1, §5.2, §5.4, §7]
32. ML-specific readiness tests include: models are tested via a canary before serving (e.g. a model trained with new library code may not load in an older serving binary; turn up new models gradually with a small traffic fraction) and can be quickly and safely rolled back, with rollback practised. [breck Infra 6, Fig. 2, Infra 7, p. 5]
33. Offline proxy metrics should be checked against online impact metrics, e.g. with small A/B experiments using an intentionally degraded model; the impact of staleness can be measured with a small A/B experiment using older models. [breck Model 2, Model 4, p. 3]

## Equations

$$\frac{T(p)}{T(1/2)}=\frac{1}{4p(1-p)}$$
T(p): running time to reach a given power when the treatment (canary) receives a share p of traffic; T(1/2): running time at a 50/50 split. Kohavi §6.2.4. Reading: the smaller the share, the longer the test; 1% takes about 25 times as long.

$$e_{\text{all}}=f\,e_{\text{new}}+(1-f)\,e_{\text{old}}$$
Overall error rate when a share f of traffic goes to a new version with error rate e_new and the rest to the old one with e_old. The workbook's example (f = 0.05, e_new = 0.20, e_old ≈ 0) gives 1%. Weighted average; our notation.

$$n-\lfloor u\,n\rfloor\le\text{available pods},\qquad\text{total pods}\le n+\lceil s\,n\rceil$$
n: desired replicas; u: maxUnavailable fraction; s: maxSurge fraction. Kubernetes rounding rules. n = 4, u = s = 0.25: 3 and 5. n = 10: 8 and 13.

## Worked example (`example.py`)

Synthetic, 10-second ticks, 1000 requests/min, 10 replicas, new replicas need 2 minutes, observation 60 minutes, 400 runs per strategy. Faulty v2 fails 3% of requests, v1 fails 1%. Alarm when v2's observed failures exceed the 1% baseline by z > 4 (one-sample, checked every tick, at least 50 v2 requests). Strategies as modelled: recreate (2 min downtime, then 100% v2; rollback = another 2 min downtime); rolling (2 replicas per 2 min, surge 2); blue-green (10 extra replicas, switch at 2 min, rollback one tick); canary (1% → 5% → 25%, 10 min each, then 100%; rollback one tick; extra replicas = ceil(10 × weight), peak 3); shadow (10 extra replicas see a copy of all traffic, users get v1).

Output:
- recreate: caught 100%, detection 2.5 min, excess failures 10.6, dropped 4001, rollback 2.00 min, extra 0
- rolling: 100%, 3.8 min, 18.4, 0, 2.89 min, 2 (20%)
- blue-green: 100%, 2.5 min, 13.9, 0, 0.17 min, 10 (100%)
- canary: 100%, 15.5 min, 7.6, 0, 0.17 min, 3 (30%)
- shadow: 100%, 2.5 min, 0.0, 0, 0.00, 10 (100%)
- Good release (v2 = v1): rolled back by mistake: recreate 0.0%, rolling 0.2%, blue-green 0.5%, canary 1.2%, shadow 0.8%
- A/B running-time multiplier: 50% ×1.00, 20% ×1.56, 10% ×2.78, 5% ×5.26, 1% ×25.25
- Rolling bounds: 4 replicas 3–5, 10 replicas 8–13, 40 replicas 30–50.

Reading: with a loud failure signal every strategy catches the bug within minutes, so the differences are in collateral: recreate drops about 4,000 requests to downtime; rolling has the slowest rollback and the most excess failures; blue-green and shadow need double capacity; canary cuts excess failures roughly in half compared with blue-green but takes about 15 minutes to decide because the 1% stage has little traffic; shadow exposes nobody. The repeated z > 4 checks cause a few false rollbacks of a good release, more for the strategies with more looks at a mixed signal (canary-shadow covers why).

Limits: failures are directly observable (errors), one-sample comparison against a known baseline (a real canary compares with a concurrent control), stationary traffic, no state or caches, no quality metric needing labels, rollout costs counted in replicas only.

## Exercises (with answers)

1. **Understanding.** Why does blue-green deployment, used on its own, give a weaker test than a canary even though it has instant rollback? — Because all traffic switches at once, the only comparison is before versus after, and time is one of the biggest sources of metric change (weekday versus weekend, daily cycles). A canary runs old and new side by side on concurrent traffic. Blue-green can become a canary if traffic is split gradually between the two environments.
2. **Hand calculation.** A Deployment has 10 replicas with maxSurge 30% and maxUnavailable 30%. What are the bounds? A 5% canary of a version that fails 20% of requests runs beside an old version with 0.1% errors; what overall error rate do users see? — Surge ceil(3) = 3, unavailable floor(3) = 3: at least 7 available, at most 13 Pods. Overall 0.05·0.20 + 0.95·0.001 = 0.01 + 0.00095 = 1.095%, about 1.1%.
3. **Hand calculation (A/B).** Your A/B test would take 1 week at 50/50. How long at 10/90? — 1/(4·0.1·0.9) = 2.78, so about 2.8 weeks.
4. **Boundary.** A new ranking model returns no errors and its latency is unchanged, yet it ranks worse. Which strategies catch this, and how? — Error/latency canary analysis does not, nor does shadowing that only checks errors. You need a quality signal: an A/B test on an outcome metric (OEC), interleaving for rankers, or prediction comparison against delayed labels. Breck's Model 2 test (offline vs online metrics) and slice checks matter here.
5. **Transfer / method choice.** A model is 120 GB, GPUs fit one copy, the team ships weekly, and the main risk is that the new model will not load in the serving binary. Pick a strategy. — A short canary on one or a few replicas (a resource-preserving swap per replica) catches load failures immediately (Breck Infra 6); then a staged or rolling rollout; blue-green or full shadow would need twice the GPUs. Keep old revisions for rollback (do not set history to zero).

## Chinese terminology

| English | 中文 |
|---|---|
| deployment strategy | 部署策略 |
| release / rollout | 发布 / 上线（逐步放量） |
| recreate / big-bang deployment | 重建式部署 / 一次性切换 |
| rolling update | 滚动更新 |
| blue-green deployment | 蓝绿部署 |
| canary release, canary analysis | 金丝雀发布，金丝雀分析 |
| control (population) | 对照组 |
| staged / gradual rollout | 分阶段发布 / 渐进式发布 |
| shadow traffic, traffic teeing | 影子流量，流量分流复制（teeing） |
| A/B test | A/B 测试 |
| Overall Evaluation Criterion (OEC) | 总体评价指标（OEC） |
| interleaving, team-draft interleaving | 交错比较，组队选秀式交错 |
| feature flag | 功能开关 |
| ramp-up | 逐步放量 |
| rollback / roll forward | 回滚 / 向前修复 |
| error budget | 错误预算 |
| SLO / SLI | 服务等级目标 / 服务等级指标 |
| replica, Pod, ReplicaSet | 副本，Pod，ReplicaSet |
| maxSurge / maxUnavailable | 最大超额（maxSurge）/ 最大不可用（maxUnavailable） |
| downtime | 停机时间 |
| blast radius / exposure | 影响范围 / 暴露量 |
| false alarm | 误报 |
| staleness | 模型陈旧 |

## Pitfalls for the writer

- "Majority of incidents triggered by pushes" is Google's experience per the workbook, not an industry statistic.
- The workbook's error-budget model assumes uniform load, 100% failure as worst case and equal detection/rollback times; say it is a simple model.
- TF-Serving's "canary" is teeing (closer to shadow); model-serving already says this, so mention only briefly.
- Kohavi's 16σ²/Δ² is for 95% confidence and 80% power with equal groups; 1/(4p(1−p)) is an approximation "assuming all factors are fixed".
- Radlinski's result is one domain (arXiv search) and their sample sizes; do not generalise to "interleaving is always 100x more sensitive".
- Kubernetes facts are for the docs at commit 2b91a64 (2026-08-16); the canary tutorial was added in that commit.
- The simulation is synthetic; its numbers depend on invented rates and delays. Its z > 4 rule ignores repeated-looks correction (topic of `canary-shadow`).
- Do not claim shadowing is free: it doubles inference for mirrored traffic and cannot measure user reactions.
